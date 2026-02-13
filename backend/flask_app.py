"""
PRODUCTION FLASK BACKEND - FULLY INTEGRATED
- Uses SQLAlchemy models
- Loads trained PPO model
- RL-based question selection
- Proper authentication
- Matches Streamlit routes
"""

import os
import sys
import json
import hashlib
from datetime import datetime
from pathlib import Path
import uuid

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from flask import Flask, request, jsonify, session
from flask_cors import CORS
import numpy as np


from stable_baselines3 import PPO

# Import SQLAlchemy models
from database.models import (
    get_engine, get_session,
    User, UserProfile, Question, QuizSession, 
    QuestionResponse, UserMetrics, UserKnowledge,  
    StudyPlan
)
from config.config import SUBJECTS, TOTAL_TOPICS, STATE_DIM
from recommendation_engine import ContentRecommendationEngine

# ============================================================================
# APP INITIALIZATION
# ============================================================================

app = Flask(__name__)
app.secret_key = os.urandom(24)

# CORS
CORS(app, supports_credentials=True,
     origins=["http://localhost:8501", "http://127.0.0.1:8501"])

# Global variables
ENGINE = get_engine()
RL_MODEL = None
QUESTION_CACHE = []

# ============================================================================
# STARTUP: LOAD MODEL AND QUESTIONS
# ============================================================================

def load_rl_model():
    """Load trained PPO model"""
    global RL_MODEL
    
    model_path = 'models/trained_models/ppo/seed_0/final.zip'
    
    if not Path(model_path).exists():
        print(f"⚠️  Model not found: {model_path}")
        print("   Training required: python models/training/train_all.py")
        return False
    
    try:
        RL_MODEL = PPO.load(model_path)
        print(f"✅ Loaded PPO model from {model_path}")
        return True
    except Exception as e:
        print(f"❌ Failed to load model: {e}")
        return False


def cache_questions():
    """Cache questions from database"""
    global QUESTION_CACHE
    
    db = get_session(ENGINE)
    try:
        questions = db.query(Question).all()
        QUESTION_CACHE = [
            {
                'id': q.question_id,
                'question_text': q.question_text,
                'options': json.loads(q.options) if isinstance(q.options, str) else q.options,
                'correct_answer': q.correct_answer,
                'topic_idx': q.topic_idx,
                'topic': q.topic,
                'subject': q.subject,
                'difficulty': q.difficulty,
                'explanation': q.explanation or "Well done!"
            }
            for q in questions
        ]
        print(f"✅ Cached {len(QUESTION_CACHE)} questions from database")
        return True
    except Exception as e:
        print(f"❌ Failed to cache questions: {e}")
        return False
    finally:
        db.close()


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def hash_password(password):
    """Hash password with SHA256"""
    return hashlib.sha256(password.encode()).hexdigest()


def get_user_state(user_id, db):
    """Construct state vector for RL model"""

    metrics = db.query(UserMetrics).filter_by(user_id=user_id).first()

    if not metrics:
        return np.zeros(STATE_DIM, dtype=np.float32)

    # 1️⃣ Topic mastery vector (this replaces topic_proficiencies)
    topic_mastery = metrics.topic_mastery_vector or [0.3] * TOTAL_TOPICS

    if isinstance(topic_mastery, str):
        topic_mastery = json.loads(topic_mastery)

    # Ensure correct size
    if len(topic_mastery) < TOTAL_TOPICS:
        topic_mastery += [0.3] * (TOTAL_TOPICS - len(topic_mastery))

    # 2️⃣ Recent question responses via sessions
    recent_responses = (
        db.query(QuestionResponse)
        .join(QuizSession, QuestionResponse.session_id == QuizSession.session_id)
        .filter(QuizSession.user_id == user_id)
        .order_by(QuestionResponse.answered_at.desc())
        .limit(5)
        .all()
    )

    recent_correct = [1 if r.is_correct else 0 for r in recent_responses]
    recent_correct += [0] * (5 - len(recent_correct))

    recent_difficulty = [r.difficulty for r in recent_responses]
    recent_difficulty += [0.5] * (5 - len(recent_difficulty))

    # 3️⃣ Construct state
    state = np.array([
        metrics.overall_mastery,
        *topic_mastery,
        0.5,  # difficulty preference placeholder
        float(metrics.current_streak),
        metrics.avg_engagement,
        metrics.avg_accuracy,
        30.0,  # avg_time placeholder
        *recent_correct,
        *recent_difficulty,
        0.0  # session progress
    ], dtype=np.float32)

    # Adjust dimension
    if len(state) < STATE_DIM:
        state = np.pad(state, (0, STATE_DIM - len(state)))
    elif len(state) > STATE_DIM:
        state = state[:STATE_DIM]

    return state


def select_question_rl(user_id, db):
    """Select question using RL model"""
    if not RL_MODEL or not QUESTION_CACHE:
        # Fallback: random selection
        import random
        return random.choice(QUESTION_CACHE)
    
    try:
        # Get user state
        state = get_user_state(user_id, db)
        
        # Predict action (question index)
        action, _ = RL_MODEL.predict(state, deterministic=True)
        
        # Map action to question
        if isinstance(action, (list, np.ndarray)):
            action = int(action[0])
        else:
            action = int(action)
        
        # Ensure valid index
        action = action % len(QUESTION_CACHE)
        
        return QUESTION_CACHE[action]
        
    except Exception as e:
        print(f"⚠️  RL selection failed: {e}, using random")
        import random
        return random.choice(QUESTION_CACHE)


# ============================================================================
# AUTHENTICATION ENDPOINTS
# ============================================================================

@app.route('/api/auth/register', methods=['POST'])
def register():
    """Register new user"""
    data = request.json or {}
    username = data.get('username', '').strip()
    email = data.get('email', '').strip()
    password = data.get('password', '')
    
    if not username or len(username) < 3:
        return jsonify({'error': 'Username must be at least 3 characters'}), 400
    
    if not password or len(password) < 6:
        return jsonify({'error': 'Password must be at least 6 characters'}), 400
    
    db = get_session(ENGINE)
    try:
        # Check if exists
        existing = db.query(User).filter_by(username=username).first()
        if existing:
            return jsonify({'error': f'Username "{username}" already taken'}), 400
        
        # Create user
        user = User(
            user_id=str(uuid.uuid4()),
            username=username,
            email=email if email else None,
            password_hash=hash_password(password)
        )
        db.add(user)
        db.flush()  # Get user_id
        
        # Create profile
        profile = UserProfile(
            user_id=user.user_id,
            subject_aptitudes={},
            learning_style={},
            cognitive_traits={},
            temporal_pattern={},
            motivation=0.7,
            self_regulation=0.6
        )

        db.add(profile)
        
        # Create metrics
        metrics = UserMetrics(
            user_id=user.user_id,
            overall_mastery=0.3,
            avg_engagement=0.8,
            current_streak=0,
            best_streak=0,
            avg_accuracy=0.0,
            topic_mastery_vector=[0.3] * TOTAL_TOPICS
        )
        db.add(metrics)
        
        db.commit()
        
        # Set session
        session['user_id'] = user.user_id
        session['username'] = username
        
        return jsonify({
            'success': True,
            'user_id': user.user_id,
            'username': username
        })
        
    except Exception as e:
        db.rollback()
        print(f"Registration error: {e}")
        return jsonify({'error': str(e)}), 500
    finally:
        db.close()


@app.route('/api/auth/login', methods=['POST'])
def login():
    """Login user"""
    data = request.json or {}
    username = data.get('username', '').strip()
    password = data.get('password', '')
    
    if not username or not password:
        return jsonify({'error': 'Username and password required'}), 400
    
    db = get_session(ENGINE)
    try:
        user = db.query(User).filter_by(username=username).first()
        
        if not user or user.password_hash != hash_password(password):
            return jsonify({'error': 'Invalid credentials'}), 401
        
        session['user_id'] = user.user_id
        session['username'] = user.username
        
        return jsonify({
            'success': True,
            'user_id': user.user_id,
            'username': user.username
        })
        
    finally:
        db.close()


@app.route('/api/auth/logout', methods=['POST'])
def logout():
    """Logout"""
    session.clear()
    return jsonify({'success': True})


@app.route('/api/auth/status', methods=['GET'])
def auth_status():
    """Check auth status"""
    user_id = session.get('user_id')
    username = session.get('username')
    
    if user_id and username:
        return jsonify({
            'authenticated': True,
            'user_id': user_id,
            'username': username
        })
    return jsonify({'authenticated': False})


# ============================================================================
# QUIZ ENDPOINTS
# ============================================================================

@app.route('/api/session/start', methods=['POST'])
def start_session():
    """Start quiz session"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'Not authenticated'}), 401
    
    db = get_session(ENGINE)
    try:
        quiz_session = QuizSession(
            session_id=str(uuid.uuid4()),   # 🔥 REQUIRED
            user_id=user_id,
            subject="General"
        )
        db.add(quiz_session)
        db.commit()
        
        session['quiz_session_id'] = quiz_session.session_id
        
        return jsonify({
            'success': True,
            'session_id': quiz_session.session_id
        })
        
    except Exception as e:
        db.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        db.close()


@app.route('/api/question/next', methods=['POST'])
def get_next_question():
    """Get next question using RL model"""
    user_id = session.get('user_id')
    session_id = session.get('quiz_session_id')
    
    if not user_id:
        return jsonify({'error': 'Not authenticated'}), 401
    
    if not session_id:
        return jsonify({'error': 'No active session'}), 400
    
    if not QUESTION_CACHE:
        return jsonify({'error': 'Questions not loaded'}), 500
    
    db = get_session(ENGINE)
    try:
        # Select question using RL
        question = select_question_rl(user_id, db)
        
        # Store in session
        session['current_question_id'] = question['id']
        
        # Map difficulty to 1-5 scale
        difficulty_level = max(1, min(5, int(question['difficulty'] * 5)))
        
        return jsonify({
            'success': True,
            'question': {
                'id': question['id'],
                'question_text': question['question_text'],
                'options': question['options'],
                'difficulty': question['difficulty'],
                'difficulty_level': difficulty_level,
                'topic': question.get('topic', f"Topic {question['topic_idx']}")
            }
        })
        
    finally:
        db.close()

@app.route('/api/question/submit', methods=['POST'])
def submit_answer():
    user_id = session.get('user_id')
    session_id = session.get('quiz_session_id')

    if not user_id:
        return jsonify({'error': 'Not authenticated'}), 401

    if not session_id:
        return jsonify({'error': 'No active session'}), 400

    db = get_session(ENGINE)

    try:
        data = request.get_json()
        selected_answer = data.get('answer')
        time_taken = data.get('time_taken', 30)

        # Get current question ID from session
        question_id = session.get('current_question_id')
        if not question_id:
            return jsonify({'error': 'No active question'}), 400

        # Find question in cache
        question = next((q for q in QUESTION_CACHE if q['id'] == question_id), None)
        if not question:
            return jsonify({'error': 'Question not found'}), 400

        correct_answer = question['correct_answer']
        is_correct = (selected_answer == correct_answer)

        # Save response
        history = QuestionResponse(
            session_id=session_id,
            question_id=question_id,
            topic=question.get('topic', f"Topic {question['topic_idx']}"),
            subject=question['subject'],
            difficulty=question['difficulty'],
            is_correct=is_correct,
            time_taken=time_taken
        )
        db.add(history)

        # Update metrics
        metrics = db.query(UserMetrics).filter_by(user_id=user_id).first()

        if metrics:
            if is_correct:
                metrics.current_streak += 1
                metrics.best_streak = max(metrics.best_streak, metrics.current_streak)
            else:
                metrics.current_streak = 0

            total_questions = db.query(QuestionResponse) \
                .join(QuizSession) \
                .filter(QuizSession.user_id == user_id) \
                .count()

            correct_questions = db.query(QuestionResponse) \
                .join(QuizSession) \
                .filter(
                    QuizSession.user_id == user_id,
                    QuestionResponse.is_correct == True
                ) \
                .count()

            metrics.avg_accuracy = (
                correct_questions / total_questions
                if total_questions > 0 else 0
            )
        
        # Update quiz session counters
        quiz_session = db.query(QuizSession).filter_by(session_id=session_id).first()
        if quiz_session:
            quiz_session.questions_answered += 1
            if is_correct:
                quiz_session.correct_answers += 1


        db.commit()

        return jsonify({
            'success': True,
            'is_correct': is_correct,
            'current_streak': metrics.current_streak if metrics else 0,
            'correct_answer': correct_answer,
            'explanation': question.get('explanation', '')
        })

    except Exception as e:
        db.rollback()
        return jsonify({'error': str(e)}), 500

    finally:
        db.close()


@app.route('/api/session/end', methods=['POST'])
def end_session():
    """
    End quiz session with recommendations
    Does NOT create study plan automatically
    """
    session_id = session.get('quiz_session_id')
    user_id = session.get('user_id')
    
    if not session_id or not user_id:
        return jsonify({'error': 'No active session'}), 400
    
    db = get_session(ENGINE)
    try:
        # Mark session as completed
        quiz_session = db.query(QuizSession).filter_by(session_id=session_id).first()
        
        if not quiz_session:
            return jsonify({'error': 'Session not found'}), 404
        
        quiz_session.completed_at = datetime.utcnow()
        
        # Basic summary
        accuracy = 0
        if quiz_session.questions_answered > 0:
            accuracy = quiz_session.correct_answers / quiz_session.questions_answered
        
        basic_summary = {
            'questions_answered': quiz_session.questions_answered,
            'correct_answers': quiz_session.correct_answers,
            'accuracy': f"{accuracy * 100:.1f}%"
        }
        
        # Get recommendations
        recommendations = None
        try:
            rec_engine = ContentRecommendationEngine(db)
            
            # Get session responses
            session_responses = db.query(QuestionResponse)\
                .filter_by(session_id=session_id)\
                .all()
            
            if session_responses:
                # Update knowledge
                rec_engine.update_user_knowledge(user_id, session_responses)
                
                # Sync UserKnowledge → UserMetrics.topic_mastery_vector
                knowledge_entries = db.query(UserKnowledge).filter_by(user_id=user_id).all()
                topic_vector = [0.3] * TOTAL_TOPICS
                for k in knowledge_entries:
                    if k.topic_idx is not None and 0 <= k.topic_idx < TOTAL_TOPICS:
                        topic_vector[k.topic_idx] = k.mastery_level

                # Update metrics
                metrics = db.query(UserMetrics).filter_by(user_id=user_id).first()
                if metrics:
                    metrics.topic_mastery_vector = json.dumps(topic_vector)
                    metrics.overall_mastery = np.mean(topic_vector)

                # Detect weak topics
                weak_topics = rec_engine.detect_weak_topics(user_id, limit=5)
                
                # Get content recommendations
                metrics = db.query(UserMetrics).filter_by(user_id=user_id).first()
                overall_mastery = metrics.overall_mastery if metrics else 0.5
                content_recs = rec_engine.recommend_content(weak_topics, overall_mastery)
                
                # Performance summary
                total_q = len(session_responses)
                correct_q = sum(1 for r in session_responses if r.is_correct)
                avg_diff = np.mean([r.difficulty for r in session_responses])
                
                recommendations = {
                    'performance': {
                        'questions_answered': total_q,
                        'correct_answers': correct_q,
                        'accuracy': round(correct_q / total_q, 3) if total_q > 0 else 0,
                        'avg_difficulty': round(avg_diff, 3),
                        'topics_practiced': len(set(r.topic for r in session_responses))
                    },
                    'weak_topics': weak_topics[:3],  # Top 3 for display
                    'content_suggestions': content_recs
                }
        
        except Exception as e:
            print(f"⚠️  Recommendation error: {e}")
            # Continue without recommendations - don't break the flow
        
        db.commit()
        
        # Clear session
        session.pop('quiz_session_id', None)
        session.pop('current_question_id', None)
        
        # Build response
        response_data = {
            'success': True,
            'summary': basic_summary
        }
        
        if recommendations:
            response_data['recommendations'] = recommendations
            
            # Suggest creating study plan if weak topics found
            if recommendations.get('weak_topics'):
                response_data['study_plan_available'] = True
                response_data['message'] = f"Found {len(recommendations['weak_topics'])} areas to improve"
        
        return jsonify(response_data)
        
    except Exception as e:
        db.rollback()
        print(f"Session end error: {e}")
        return jsonify({'error': str(e)}), 500
    finally:
        db.close()


@app.route('/api/recommendations/get', methods=['GET'])
def get_recommendations():
    """
    Get detailed content recommendations for current user
    
    Query params:
        - include_plan: bool (default: true) - Include study plan
        - limit: int (default: 5) - Max weak topics to return
    
    Returns:
        {
            'weak_topics': [...],
            'content_recommendations': {...},
            'study_plan': {...}
        }
    """
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'Not authenticated'}), 401
    
    include_plan = request.args.get('include_plan', 'true').lower() == 'true'
    limit = int(request.args.get('limit', 5))
    
    db = get_session(ENGINE)
    try:
        rec_engine = ContentRecommendationEngine(db)
        
        # Get weak topics
        weak_topics = rec_engine.detect_weak_topics(user_id, limit=limit)
        
        if not weak_topics:
            return jsonify({
                'success': True,
                'message': 'No weak topics detected - great work!',
                'weak_topics': [],
                'content_recommendations': {},
                'study_plan': None
            })
        
        # Get user mastery
        metrics = db.query(UserMetrics).filter_by(user_id=user_id).first()
        overall_mastery = metrics.overall_mastery if metrics else 0.5
        
        # Get content recommendations
        content_recs = rec_engine.recommend_content(weak_topics, overall_mastery)
        
        # Generate study plan if requested
        study_plan = None
        if include_plan:
            study_plan = rec_engine.generate_study_plan(user_id, weak_topics, content_recs)
        
        return jsonify({
            'success': True,
            'weak_topics': weak_topics,
            'content_recommendations': content_recs,
            'study_plan': study_plan
        })
        
    except Exception as e:
        print(f"Recommendations error: {e}")
        return jsonify({'error': str(e)}), 500
    finally:
        db.close()


@app.route('/api/study-plan/create', methods=['POST'])
def create_study_plan():
    """
    EXPLICIT study plan creation
    
    Body (optional):
    {
        "topics_per_day": 2,
        "duration_weeks": 2
    }
    """
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'Not authenticated'}), 401
    
    db = get_session(ENGINE)
    try:
        rec_engine = ContentRecommendationEngine(db)
        
        # Optional: Override defaults
        data = request.json or {}
        if 'topics_per_day' in data:
            rec_engine.topics_per_day = int(data['topics_per_day'])
        if 'duration_weeks' in data:
            rec_engine.study_plan_weeks = int(data['duration_weeks'])
        
        # Step 1: Detect weak topics
        weak_topics = rec_engine.detect_weak_topics(user_id, limit=5)
        
        if not weak_topics:
            return jsonify({
                'success': False,
                'message': 'No weak topics found - you\'re doing great!',
                'weak_topics': []
            })
        
        # Step 2: Get user mastery
        metrics = db.query(UserMetrics).filter_by(user_id=user_id).first()
        overall_mastery = metrics.overall_mastery if metrics else 0.5
        
        # Step 3: Recommend content
        content_recs = rec_engine.recommend_content(weak_topics, overall_mastery)
        
        # Step 4: Generate study plan
        study_plan = rec_engine.generate_study_plan(
            user_id,
            weak_topics,
            content_recs
        )
        
        return jsonify({
            'success': True,
            'study_plan': study_plan,
            'weak_topics': weak_topics,
            'message': f"Created {study_plan['plan_summary']['duration_days']}-day study plan"
        })
        
    except Exception as e:
        db.rollback()
        print(f"Study plan creation error: {e}")
        return jsonify({'error': str(e)}), 500
    finally:
        db.close()

@app.route('/api/study-plan/current', methods=['GET'])
def get_current_study_plan():
    """Get user's active study plan"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'Not authenticated'}), 401
    
    db = get_session(ENGINE)
    try:
        plan = db.query(StudyPlan)\
            .filter_by(user_id=user_id, status='active')\
            .order_by(StudyPlan.generated_at.desc())\
            .first()
        
        if not plan:
            return jsonify({
                'success': True,
                'has_plan': False,
                'message': 'No active study plan'
            })
        
        return jsonify({
            'success': True,
            'has_plan': True,
            'plan': {
                'plan_id': plan.plan_id,
                'generated_at': plan.generated_at.isoformat(),
                'target_date': plan.target_date.isoformat() if plan.target_date else None,
                'weak_topics': json.loads(plan.weak_topics) if plan.weak_topics else [],
                'schedule': json.loads(plan.schedule) if plan.schedule else [],
                'progress': plan.progress,
                'status': plan.status
            }
        })
    finally:
        db.close()

@app.route('/api/study-plan/progress', methods=['POST'])
def update_study_plan_progress():
    """
    Update study plan progress
    
    Body:
    {
        "plan_id": 123,
        "progress": 0.65
    }
    """
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'Not authenticated'}), 401
    
    data = request.json or {}
    plan_id = data.get('plan_id')
    progress = data.get('progress', 0.0)
    
    if not plan_id:
        return jsonify({'error': 'plan_id required'}), 400
    
    db = get_session(ENGINE)
    try:
        plan = db.query(StudyPlan)\
            .filter_by(plan_id=plan_id, user_id=user_id)\
            .first()
        
        if not plan:
            return jsonify({'error': 'Plan not found'}), 404
        
        # Update progress
        plan.progress = min(1.0, max(0.0, float(progress)))
        
        # Auto-complete if 100%
        if plan.progress >= 1.0:
            plan.status = 'completed'
        
        db.commit()
        
        return jsonify({
            'success': True,
            'plan_id': plan.plan_id,
            'progress': plan.progress,
            'status': plan.status
        })
        
    except Exception as e:
        db.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        db.close()

# @app.route('/api/recommendations/get', methods=['GET'])
# def get_recommendations():
#     """
#     Get recommendations anytime (not tied to session)
    
#     Query params:
#         - limit: int (default: 5)
#     """
#     user_id = session.get('user_id')
#     if not user_id:
#         return jsonify({'error': 'Not authenticated'}), 401
    
#     limit = int(request.args.get('limit', 5))
    
#     db = get_session(ENGINE)
#     try:
#         rec_engine = ContentRecommendationEngine(db)
        
#         weak_topics = rec_engine.detect_weak_topics(user_id, limit=limit)
        
#         if not weak_topics:
#             return jsonify({
#                 'success': True,
#                 'message': 'No weak topics detected!',
#                 'weak_topics': [],
#                 'content_recommendations': {}
#             })
        
#         metrics = db.query(UserMetrics).filter_by(user_id=user_id).first()
#         overall_mastery = metrics.overall_mastery if metrics else 0.5
        
#         content_recs = rec_engine.recommend_content(weak_topics, overall_mastery)
        
#         return jsonify({
#             'success': True,
#             'weak_topics': weak_topics,
#             'content_recommendations': content_recs
#         })
        
#     except Exception as e:
#         print(f"Recommendations error: {e}")
#         return jsonify({'error': str(e)}), 500
#     finally:
#         db.close()


# ============================================================================
# DASHBOARD ENDPOINTS
# ============================================================================

@app.route('/api/dashboard/overview', methods=['GET'])
def dashboard_overview():
    """Get dashboard data"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'Not authenticated'}), 401
    
    db = get_session(ENGINE)
    try:
        # Get metrics
        metrics = db.query(UserMetrics).filter_by(user_id=user_id).first()
        
        # Get recent sessions
        sessions = db.query(QuizSession)\
            .filter_by(user_id=user_id)\
            .order_by(QuizSession.started_at.desc())\
            .limit(10).all()
        
        session_list = [
            {
                'session_id': s.session_id,
                'started_at': s.started_at.isoformat() if s.started_at else None,
                'questions_answered': s.questions_answered,
                'correct_answers': s.correct_answers
            }
            for s in sessions
        ]
        
        return jsonify({
            'success': True,
            'metrics': {
                'overall_mastery': metrics.overall_mastery if metrics else 0.3,
                'avg_engagement': metrics.avg_engagement if metrics else 0.8,
                'current_streak': metrics.current_streak if metrics else 0,
                'best_streak': metrics.best_streak if metrics else 0,
                'avg_accuracy': metrics.avg_accuracy if metrics else 0.0
            },
            'recent_sessions': session_list
        })
        
    finally:
        db.close()


@app.route('/api/analytics/comprehensive', methods=['GET'])
def comprehensive_analytics():
    """Comprehensive analytics"""
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'Not authenticated'}), 401
    
    db = get_session(ENGINE)
    try:
        metrics = db.query(UserMetrics).filter_by(user_id=user_id).first()
        sessions = db.query(QuizSession).filter_by(user_id=user_id).all()
        
        total_questions = sum(s.questions_answered for s in sessions)
        total_correct = sum(s.correct_answers for s in sessions)
        
        return jsonify({
            'success': True,
            'overview': {
                'total_sessions': len(sessions),
                'total_questions': total_questions,
                'total_correct': total_correct,
                'overall_mastery': metrics.overall_mastery if metrics else 0.3,
                'current_streak': metrics.current_streak if metrics else 0
            }
        })
    finally:
        db.close()


# @app.route('/api/study-plan/current', methods=['GET'])
# def get_current_study_plan():
#     """Get user's active study plan"""
#     user_id = session.get('user_id')
#     if not user_id:
#         return jsonify({'error': 'Not authenticated'}), 401
    
#     db = get_session(ENGINE)
#     try:
#         # Get most recent active plan
#         plan = db.query(StudyPlan)\
#             .filter_by(user_id=user_id, status='active')\
#             .order_by(StudyPlan.generated_at.desc())\
#             .first()
        
#         if not plan:
#             return jsonify({
#                 'success': True,
#                 'has_plan': False,
#                 'message': 'No active study plan'
#             })
        
#         # Parse JSON fields
#         weak_topics = json.loads(plan.weak_topics) if plan.weak_topics else []
#         schedule = json.loads(plan.schedule) if plan.schedule else []
        
#         return jsonify({
#             'success': True,
#             'has_plan': True,
#             'plan': {
#                 'plan_id': plan.plan_id,
#                 'generated_at': plan.generated_at.isoformat(),
#                 'target_date': plan.target_date.isoformat() if plan.target_date else None,
#                 'weak_topics': weak_topics,
#                 'schedule': schedule,
#                 'progress': plan.progress,
#                 'status': plan.status
#             }
#         })
        
#     finally:
#         db.close()


# @app.route('/api/study-plan/progress', methods=['POST'])
# def update_study_plan_progress():
#     """
#     Update study plan progress
    
#     Body:
#         {
#             'plan_id': int,
#             'completed_topics': [str],  # Topics completed today
#             'progress': float  # 0.0 - 1.0
#         }
#     """
#     user_id = session.get('user_id')
#     if not user_id:
#         return jsonify({'error': 'Not authenticated'}), 401
    
#     data = request.json or {}
#     plan_id = data.get('plan_id')
#     progress = data.get('progress', 0.0)
    
#     if not plan_id:
#         return jsonify({'error': 'plan_id required'}), 400
    
#     db = get_session(ENGINE)
#     try:
#         plan = db.query(StudyPlan)\
#             .filter_by(plan_id=plan_id, user_id=user_id)\
#             .first()
        
#         if not plan:
#             return jsonify({'error': 'Plan not found'}), 404
        
#         # Update progress
#         plan.progress = min(1.0, max(0.0, progress))
        
#         # Mark as completed if 100%
#         if plan.progress >= 1.0:
#             plan.status = 'completed'
        
#         db.commit()
        
#         return jsonify({
#             'success': True,
#             'plan_id': plan.plan_id,
#             'progress': plan.progress,
#             'status': plan.status
#         })
        
#     except Exception as e:
#         db.rollback()
#         return jsonify({'error': str(e)}), 500
#     finally:
#         db.close()

@app.route('/api/analytics/topic-mastery', methods=['GET'])
def get_topic_mastery():
    """
    Get detailed topic mastery for current user
    
    Query params:
        - subject: str (optional) - Filter by subject
        - min_mastery: float (optional) - Filter topics with mastery >= this value
        - max_mastery: float (optional) - Filter topics with mastery <= this value
    
    Returns:
        List of topics with mastery details
    """
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'Not authenticated'}), 401
    
    subject_filter = request.args.get('subject')
    min_mastery = float(request.args.get('min_mastery', 0.0))
    max_mastery = float(request.args.get('max_mastery', 1.0))
    
    db = get_session(ENGINE)
    try:
        # Query UserKnowledge
        query = db.query(UserKnowledge).filter_by(user_id=user_id)
        
        if subject_filter:
            query = query.filter_by(subject=subject_filter)
        
        query = query.filter(
            UserKnowledge.mastery_level >= min_mastery,
            UserKnowledge.mastery_level <= max_mastery
        )
        
        knowledge_entries = query.all()
        
        # Recalculate for fresh data
        rec_engine = ContentRecommendationEngine(db)
        
        topic_details = []
        for entry in knowledge_entries:
            mastery_data = rec_engine.calculate_topic_mastery(
                user_id, 
                entry.topic, 
                entry.topic_idx
            )
            
            topic_details.append({
                'topic': entry.topic,
                'subject': entry.subject,
                'mastery_level': mastery_data['mastery_level'],
                'confidence': mastery_data['confidence'],
                'attempts': mastery_data['attempts'],
                'correct': mastery_data['correct'],
                'avg_difficulty': mastery_data['avg_difficulty'],
                'learning_velocity': mastery_data['learning_velocity'],
                'last_practice': mastery_data['last_practice'].isoformat() if mastery_data['last_practice'] else None
            })
        
        # Sort by mastery level
        topic_details.sort(key=lambda x: x['mastery_level'])
        
        return jsonify({
            'success': True,
            'total_topics': len(topic_details),
            'topics': topic_details
        })
        
    finally:
        db.close()


# ============================================================================
# HEALTH CHECK
# ============================================================================

@app.route('/api/health', methods=['GET'])
def health():
    """Health check"""
    return jsonify({
        'status': 'healthy',
        'model_loaded': RL_MODEL is not None,
        'questions_cached': len(QUESTION_CACHE),
        'timestamp': datetime.utcnow().isoformat()
    })


@app.route('/')
def index():
    """API info"""
    return jsonify({
        'name': 'Adaptive Quiz API - Production',
        'version': '3.0',
        'status': 'running',
        'rl_model': 'loaded' if RL_MODEL else 'not loaded',
        'questions': len(QUESTION_CACHE)
    })


# ============================================================================
# STARTUP
# ============================================================================

if __name__ == '__main__':
    print("\n" + "="*80)
    print("  🚀 PRODUCTION BACKEND - FULLY INTEGRATED")
    print("="*80)
    
    # Load RL model
    print("\n📦 Loading RL model...")
    model_loaded = load_rl_model()
    
    # Cache questions
    print("\n📚 Caching questions from database...")
    questions_loaded = cache_questions()
    
    if not questions_loaded:
        print("\n⚠️  WARNING: Questions not loaded!")
        print("   Run: python database/setup_db.py")
    
    if not model_loaded:
        print("\n⚠️  WARNING: RL model not loaded!")
        print("   Run: python models/training/train_all.py")
        print("   System will use random question selection")
    
    print(f"\n✅ Server starting on http://localhost:5000")
    print(f"📊 Questions: {len(QUESTION_CACHE)}")
    print(f"🤖 RL Model: {'Loaded' if RL_MODEL else 'Not loaded'}")
    print(f"🔐 CORS: localhost:8501")
    print("\n" + "="*80 + "\n")
    
    app.run(host='0.0.0.0', port=5000, debug=False)