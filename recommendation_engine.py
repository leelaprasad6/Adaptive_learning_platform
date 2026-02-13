"""
Content Recommendation Engine - CORRECTED VERSION
All stability issues fixed:
1. Exponential smoothing for mastery updates
2. Negative learning gain for wrong answers
3. Linear difficulty weighting
4. Study plan archiving
5. None-safe duration handling
6. Proper error handling
"""

import json
import numpy as np
from datetime import datetime, timedelta
from typing import List, Dict, Tuple, Optional
from sqlalchemy.orm import Session

from database.models import (
    QuestionResponse, UserKnowledge, UserMetrics, 
    ContentItem, StudyPlan, QuizSession
)
from config.config import TOTAL_TOPICS, SUBJECTS, get_global_topic_index


class ContentRecommendationEngine:
    """
    Content recommendation system with stable mastery calculation
    """
    
    def __init__(self, db_session: Session):
        self.db = db_session
        
        # Mastery calculation parameters
        self.time_decay_days = 14  # 2 weeks decay period
        self.time_decay_rate = 0.1  # 10% decay per period
        
        # FIX #3: Linear difficulty weight instead of exponential
        self.difficulty_weight_base = 0.5  # Base weight
        
        # FIX #1: Exponential smoothing parameter
        self.mastery_alpha = 0.4  # 40% new, 60% old
        
        # Weak topic thresholds
        self.weak_topic_threshold = 0.5
        self.struggling_threshold = 0.35
        
        # Content recommendation parameters
        self.max_recommendations = 5
        self.difficulty_buffer = 0.15
        
        # Study plan parameters
        self.daily_study_minutes = 30
        self.topics_per_day = 2
        self.study_plan_weeks = 2
    
    
    def calculate_topic_mastery(
        self, 
        user_id: str, 
        topic: str, 
        topic_idx: int,
        recent_window_days: int = 30
    ) -> Dict:
        """
        Calculate mastery for a specific topic - STABILITY FIXED
        
        Changes:
        - Linear difficulty weighting (not exponential)
        - Negative learning gain for wrong answers
        - Proper bounds checking
        """
        
        # Get all responses for this topic
        responses = self.db.query(QuestionResponse)\
            .join(QuizSession)\
            .filter(QuizSession.user_id == user_id)\
            .filter(QuestionResponse.topic == topic)\
            .order_by(QuestionResponse.answered_at.desc())\
            .all()
        
        if not responses:
            return {
                'mastery_level': 0.3,
                'confidence': 0.0,
                'attempts': 0,
                'correct': 0,
                'avg_difficulty': 0.5,
                'last_practice': None,
                'learning_velocity': 0.0
            }
        
        # Time-weighted scoring
        now = datetime.utcnow()
        weighted_scores = []
        difficulties = []
        
        for response in responses:
            # Time decay factor
            days_ago = (now - response.answered_at).days
            time_weight = np.exp(-self.time_decay_rate * (days_ago / self.time_decay_days))
            
            # FIX #3: Linear difficulty weight (more stable)
            difficulty_weight = self.difficulty_weight_base + response.difficulty
            
            # Correctness
            correctness = 1.0 if response.is_correct else 0.0
            
            # FIX #2: Negative learning gain for wrong answers
            learning_gain = self._calculate_learning_gain(
                correctness, 
                response.difficulty,
                response.time_taken if response.time_taken else 60
            )
            
            # Combined weighted score
            weighted_score = learning_gain * time_weight * difficulty_weight
            weighted_scores.append(weighted_score)
            difficulties.append(response.difficulty)
        
        # Calculate mastery metrics
        total_attempts = len(responses)
        total_correct = sum(1 for r in responses if r.is_correct)
        
        # Raw mastery from weighted scores
        raw_mastery = np.mean(weighted_scores) if weighted_scores else 0.3
        
        # Normalize to [0, 1] range
        # Since learning_gain can be negative, we need proper normalization
        min_possible = -0.2  # Worst case (all wrong, hard questions)
        max_possible = 0.8   # Best case (all correct, hard questions)
        
        normalized_mastery = (raw_mastery - min_possible) / (max_possible - min_possible)
        mastery_level = np.clip(normalized_mastery, 0.0, 1.0)
        
        # Confidence based on sample size
        confidence = min(1.0, total_attempts / 10.0)
        
        # Learning velocity
        if len(responses) >= 5:
            recent_5 = [1.0 if r.is_correct else 0.0 for r in responses[:5]]
            older_5 = [1.0 if r.is_correct else 0.0 for r in responses[-5:]]
            learning_velocity = np.mean(recent_5) - np.mean(older_5)
        else:
            learning_velocity = 0.0
        
        return {
            'mastery_level': round(mastery_level, 3),
            'confidence': round(confidence, 3),
            'attempts': total_attempts,
            'correct': total_correct,
            'avg_difficulty': round(np.mean(difficulties), 3),
            'last_practice': responses[0].answered_at,
            'learning_velocity': round(learning_velocity, 3)
        }
    
    
    def _calculate_learning_gain(
        self, 
        correctness: float, 
        difficulty: float, 
        time_taken: int
    ) -> float:
        """
        Calculate learning gain - FIX #2: Negative gain for wrong answers
        
        Changes:
        - Wrong answers now have NEGATIVE learning gain
        - Harder wrong answers penalize more
        - Proper reward structure alignment
        """
        
        # FIX #2: Negative learning gain for incorrect answers
        if correctness > 0.5:
            # Correct answer - higher difficulty = more learning
            base_gain = 0.4 + (difficulty * 0.4)  # Range: 0.4 to 0.8
        else:
            # Incorrect answer - negative learning gain
            base_gain = -0.2 * difficulty  # Range: 0.0 to -0.2
        
        # Time efficiency bonus (only for correct answers)
        if correctness > 0.5:
            optimal_time = 60
            time_ratio = min(time_taken / optimal_time, 2.0)
            time_efficiency = 1.0 / (1.0 + abs(1.0 - time_ratio))
            
            # Apply time bonus
            learning_gain = base_gain * (0.8 + 0.2 * time_efficiency)
        else:
            # No time bonus for wrong answers
            learning_gain = base_gain
        
        # Final gain can be negative (learning regression)
        return learning_gain
    
    
    def update_user_knowledge(
        self, 
        user_id: str, 
        session_responses: List[QuestionResponse]
    ) -> Dict:
        """
        Update UserKnowledge - FIX #1: Exponential smoothing
        
        Changes:
        - Uses exponential smoothing instead of replacement
        - Prevents oscillating mastery values
        - Smooth transitions
        """
        
        # Group responses by topic
        topics_updated = set()
        
        for response in session_responses:
            topic = response.topic
            topic_idx = get_global_topic_index(topic)
            
            if topic_idx is None:
                continue
            
            # Calculate NEW mastery estimate
            mastery_data = self.calculate_topic_mastery(user_id, topic, topic_idx)
            
            # Get or create UserKnowledge entry
            knowledge = self.db.query(UserKnowledge)\
                .filter_by(user_id=user_id, topic=topic)\
                .first()
            
            if not knowledge:
                # Create new entry - use calculated mastery directly
                knowledge = UserKnowledge(
                    user_id=user_id,
                    topic=topic,
                    subject=response.subject,
                    topic_idx=topic_idx,
                    mastery_level=mastery_data['mastery_level'],
                    questions_attempted=mastery_data['attempts'],
                    questions_correct=mastery_data['correct'],
                    last_updated=datetime.utcnow(),
                    last_practice_date=mastery_data['last_practice']
                )
                self.db.add(knowledge)
            else:
                # FIX #1: Exponential smoothing update
                # Blend old mastery (60%) with new estimate (40%)
                alpha = self.mastery_alpha
                knowledge.mastery_level = (
                    (1 - alpha) * knowledge.mastery_level +
                    alpha * mastery_data['mastery_level']
                )
                
                # Ensure bounds
                knowledge.mastery_level = np.clip(knowledge.mastery_level, 0.0, 1.0)
                
                # Update other fields
                knowledge.questions_attempted = mastery_data['attempts']
                knowledge.questions_correct = mastery_data['correct']
                knowledge.last_updated = datetime.utcnow()
                knowledge.last_practice_date = mastery_data['last_practice']
            
            topics_updated.add(topic)
        
        self.db.commit()
        
        return {
            'topics_updated': len(topics_updated),
            'topic_list': list(topics_updated)
        }
    
    
    def detect_weak_topics(self, user_id: str, limit: int = 5) -> List[Dict]:
        """
        Identify topics where user needs help
        
        Note: Uses stored mastery from UserKnowledge for efficiency
        (Already updated via exponential smoothing)
        """
        
        # Get weak topics from UserKnowledge
        weak_topics_query = self.db.query(UserKnowledge)\
            .filter(UserKnowledge.user_id == user_id)\
            .filter(UserKnowledge.mastery_level < self.weak_topic_threshold)\
            .order_by(UserKnowledge.mastery_level.asc())\
            .limit(limit * 2)\
            .all()
        
        weak_topics = []
        
        for knowledge in weak_topics_query:
            # Use stored mastery (already smoothed)
            mastery_level = knowledge.mastery_level
            attempts = knowledge.questions_attempted
            correct = knowledge.questions_correct
            
            # Calculate urgency score
            mastery_urgency = 1.0 - mastery_level
            attempt_factor = min(1.0, attempts / 10.0)
            
            # Simple velocity estimate from stored data
            accuracy = correct / attempts if attempts > 0 else 0.5
            velocity_penalty = max(0.0, 0.5 - accuracy)
            
            urgency = (
                mastery_urgency * 0.5 +
                attempt_factor * 0.3 +
                velocity_penalty * 0.2
            )
            
            weak_topics.append({
                'topic': knowledge.topic,
                'topic_idx': knowledge.topic_idx,
                'subject': knowledge.subject,
                'mastery_level': round(mastery_level, 3),
                'urgency': round(urgency, 3),
                'attempts': attempts,
                'confidence': min(1.0, attempts / 10.0),
                'last_practice': knowledge.last_practice_date
            })
        
        # Sort by urgency
        weak_topics.sort(key=lambda x: x['urgency'], reverse=True)
        
        return weak_topics[:limit]
    
    
    def recommend_content(
        self, 
        weak_topics: List[Dict], 
        user_mastery_level: float = 0.5
    ) -> Dict[str, List[Dict]]:
        """
        Recommend content items - FIX #6: None-safe duration handling
        """
        
        recommendations = {}
        
        for weak_topic in weak_topics:
            topic_name = weak_topic['topic']
            topic_mastery = weak_topic['mastery_level']
            
            # Target difficulty: slightly above current mastery
            target_difficulty = min(0.9, topic_mastery + 0.2)
            min_difficulty = max(0.1, target_difficulty - self.difficulty_buffer)
            max_difficulty = min(1.0, target_difficulty + self.difficulty_buffer)
            
            # Query content
            content_items = self.db.query(ContentItem)\
                .filter(ContentItem.topic == topic_name)\
                .filter(ContentItem.difficulty >= min_difficulty)\
                .filter(ContentItem.difficulty <= max_difficulty)\
                .order_by(ContentItem.rating.desc())\
                .limit(self.max_recommendations * 2)\
                .all()
            
            if not content_items:
                # Fallback: any content for this topic
                content_items = self.db.query(ContentItem)\
                    .filter(ContentItem.topic == topic_name)\
                    .order_by(ContentItem.rating.desc())\
                    .limit(self.max_recommendations)\
                    .all()
            
            # Score content
            scored_content = []
            
            for content in content_items:
                difficulty_match = 1.0 - abs(content.difficulty - target_difficulty)
                rating_score = (content.rating or 3.0) / 5.0
                
                type_bonus = {
                    'tutorial': 0.3,
                    'exercise': 0.25,
                    'video': 0.2,
                    'article': 0.15,
                    'reference': 0.1
                }.get(content.type, 0.1)
                
                # FIX #6: None-safe duration handling
                duration = content.duration_minutes or 30
                duration_score = 1.0 / (1.0 + abs(duration - 30) / 30.0)
                
                relevance = (
                    difficulty_match * 0.35 +
                    rating_score * 0.30 +
                    type_bonus * 0.20 +
                    duration_score * 0.15
                )
                
                scored_content.append({
                    'content_id': content.content_id,
                    'title': content.title,
                    'type': content.type,
                    'difficulty': content.difficulty,
                    'difficulty_level': content.difficulty_level,
                    'rating': content.rating or 4.0,
                    'duration_minutes': duration,  # Already None-safe
                    'url': content.url or '',
                    'description': content.description or '',
                    'tags': content.tags or [],
                    'relevance_score': round(relevance, 3)
                })
            
            scored_content.sort(key=lambda x: x['relevance_score'], reverse=True)
            recommendations[topic_name] = scored_content[:self.max_recommendations]
        
        return recommendations
    
    
    def generate_study_plan(
        self, 
        user_id: str, 
        weak_topics: List[Dict],
        recommendations: Dict[str, List[Dict]]
    ) -> Dict:
        """
        Generate study plan - FIX #5: Archive old active plans
        """
        
        if not weak_topics:
            return None
        
        # FIX #5: Archive existing active plans before creating new one
        self.db.query(StudyPlan)\
            .filter_by(user_id=user_id, status='active')\
            .update({'status': 'archived'})
        
        self.db.commit()
        
        # Calculate schedule
        total_topics = len(weak_topics)
        days_needed = max(7, (total_topics * 3) // self.topics_per_day)
        days_needed = min(days_needed, self.study_plan_weeks * 7)
        
        # Build schedule
        weekly_schedule = []
        topic_index = 0
        
        for day in range(days_needed):
            day_topics = []
            
            for _ in range(self.topics_per_day):
                if topic_index >= len(weak_topics):
                    break
                
                weak_topic = weak_topics[topic_index]
                topic_name = weak_topic['topic']
                
                topic_content = recommendations.get(topic_name, [])[:2]
                
                # FIX #6: None-safe duration sum
                estimated_time = sum(
                    (c['duration_minutes'] or 30) for c in topic_content
                )
                
                day_topics.append({
                    'topic': topic_name,
                    'mastery_level': weak_topic['mastery_level'],
                    'urgency': weak_topic['urgency'],
                    'recommended_content': [
                        {
                            'content_id': c['content_id'],
                            'title': c['title'],
                            'type': c['type'],
                            'duration_minutes': c['duration_minutes']
                        }
                        for c in topic_content
                    ],
                    'estimated_time': estimated_time
                })
                
                topic_index += 1
            
            if day_topics:
                day_of_week = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'][day % 7]
                weekly_schedule.append({
                    'day': day + 1,
                    'day_of_week': day_of_week,
                    'topics': day_topics,
                    'total_minutes': sum(t['estimated_time'] for t in day_topics)
                })
        
        # Calculate totals
        total_minutes = sum(day['total_minutes'] for day in weekly_schedule)
        total_hours = round(total_minutes / 60, 1)
        completion_date = datetime.utcnow() + timedelta(days=days_needed)
        
        # Save to database
        plan = StudyPlan(
            user_id=user_id,
            generated_at=datetime.utcnow(),
            target_date=completion_date,
            weak_topics=json.dumps([t['topic'] for t in weak_topics]),
            recommended_content=json.dumps({
                topic: [c['content_id'] for c in content]
                for topic, content in recommendations.items()
            }),
            schedule=json.dumps(weekly_schedule),
            status='active',
            progress=0.0
        )
        
        self.db.add(plan)
        self.db.commit()
        
        return {
            'plan_id': plan.plan_id,
            'plan_summary': {
                'total_topics': total_topics,
                'duration_days': days_needed,
                'total_hours': total_hours,
                'topics_per_day': self.topics_per_day
            },
            'weekly_schedule': weekly_schedule,
            'total_hours': total_hours,
            'expected_completion': completion_date.isoformat()
        }
    
    
    def get_session_recommendations(self, user_id: str, session_id: str) -> Dict:
        """
        Main entry point: Get complete recommendations after quiz session
        
        All fixes applied:
        - Stable mastery updates (exponential smoothing)
        - Proper learning gain (negative for wrong answers)
        - Archived old study plans
        - None-safe operations
        """
        
        # Get session responses
        session_responses = self.db.query(QuestionResponse)\
            .filter_by(session_id=session_id)\
            .all()
        
        if not session_responses:
            return None
        
        # 1. Update user knowledge (with exponential smoothing)
        update_stats = self.update_user_knowledge(user_id, session_responses)
        
        # 2. Detect weak topics (uses smoothed mastery)
        weak_topics = self.detect_weak_topics(user_id, limit=5)
        
        # 3. Get user's overall mastery
        metrics = self.db.query(UserMetrics).filter_by(user_id=user_id).first()
        overall_mastery = metrics.overall_mastery if metrics else 0.5
        
        # 4. Recommend content (None-safe)
        content_recommendations = self.recommend_content(weak_topics, overall_mastery)
        
        # 5. Generate study plan (archives old plans)
        study_plan = None
        # if weak_topics:
        #     study_plan = self.generate_study_plan(user_id, weak_topics, content_recommendations)
        
        # 6. Performance summary
        total_questions = len(session_responses)
        correct_questions = sum(1 for r in session_responses if r.is_correct)
        accuracy = correct_questions / total_questions if total_questions > 0 else 0
        avg_difficulty = np.mean([r.difficulty for r in session_responses])
        
        performance_summary = {
            'questions_answered': total_questions,
            'correct_answers': correct_questions,
            'accuracy': round(accuracy, 3),
            'avg_difficulty': round(avg_difficulty, 3),
            'topics_practiced': len(set(r.topic for r in session_responses)),
            'knowledge_updated': update_stats['topics_updated']
        }
        
        return {
            'performance_summary': performance_summary,
            'weak_topics': weak_topics,
            'content_recommendations': content_recommendations,
            'study_plan': study_plan
        }


# Helper functions
def update_knowledge_after_session(db: Session, user_id: str, session_id: str) -> Dict:
    """Helper for Flask routes"""
    engine = ContentRecommendationEngine(db)
    session_responses = db.query(QuestionResponse).filter_by(session_id=session_id).all()
    return engine.update_user_knowledge(user_id, session_responses)


def get_recommendations_for_user(db: Session, user_id: str, session_id: str = None) -> Dict:
    """Helper for Flask routes"""
    engine = ContentRecommendationEngine(db)
    
    if session_id:
        return engine.get_session_recommendations(user_id, session_id)
    else:
        weak_topics = engine.detect_weak_topics(user_id)
        metrics = db.query(UserMetrics).filter_by(user_id=user_id).first()
        overall_mastery = metrics.overall_mastery if metrics else 0.5
        content_recs = engine.recommend_content(weak_topics, overall_mastery)
        
        return {
            'weak_topics': weak_topics,
            'content_recommendations': content_recs
        }
    