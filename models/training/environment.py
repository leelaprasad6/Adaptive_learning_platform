"""
Enhanced Adaptive Learning RL Environment
Handles 200 topics across 10 subjects with sophisticated reward shaping
Includes environment non-stationarity, difficulty adaptation, and forgetting curves
"""

import sys
import gymnasium as gym
import numpy as np
from gymnasium import spaces
from typing import Dict, Tuple, Optional, List
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent.parent))

from config.config import (
    TOTAL_TOPICS, MAX_QUESTIONS_PER_SESSION, STATE_DIM,
    REWARD_WEIGHTS, PENALTY_REPETITION, PENALTY_POOR_MATCH,
    PENALTY_DIFFICULTY_JUMP, OPTIMAL_DIFFICULTY_OFFSET,
    POOR_MATCH_THRESHOLD, DIFFICULTY_JUMP_THRESHOLD
)


class AdaptiveQuizEnv(gym.Env):
    """
    Enhanced Gymnasium Environment for Adaptive Learning System
    
    State Space ({STATE_DIM} dimensions):
        - overall_mastery: 1
        - topic_mastery: {TOTAL_TOPICS}
        - recent_accuracy: 1
        - avg_time_ratio: 1
        - current_streak_norm: 1
        - questions_ratio: 1
        - engagement: 1
        - fatigue: 1
        - last_5_difficulties: 5
        - last_5_topics (one-hot): 5 * {TOTAL_TOPICS}
        - asked_fraction: 1
        
    Action Space:
        - Discrete: Select question index from question bank
        
    Enhancements:
        - Environment non-stationarity (learning and forgetting over time)
        - Difficulty jump penalties (smooth progression)
        - Multi-dimensional reward shaping
        - Subject-aware recommendations
    """
    
    metadata = {'render_modes': ['human']}
    
    def __init__(self, question_bank: List[Dict], student_profile: Dict,
                 max_questions: int = MAX_QUESTIONS_PER_SESSION):
        super().__init__()
        
        self.question_bank = question_bank
        self.student_profile = student_profile
        self.max_questions = max_questions
        self.n_questions = len(question_bank)
        self.n_topics = TOTAL_TOPICS
        
        # Define action and observation space
        self.action_space = spaces.Discrete(self.n_questions)
        self.observation_space = spaces.Box(
            low=0.0, high=1.0, shape=(STATE_DIM,), dtype=np.float32
        )
        
        # Initialize state
        self.reset()
    
    def reset(self, seed=None, options=None):
        """Reset environment to initial state"""
        super().reset(seed=seed)
        
        # Initialize topic mastery from student profile
        self.topic_mastery = np.array(
            self.student_profile.get('topic_aptitudes', 
                                    [self.student_profile.get('start_level', 0.3)] * self.n_topics),
            dtype=np.float32
        )
        
        # Student state
        self.overall_mastery = float(np.mean(self.topic_mastery))
        self.recent_accuracy = 0.5
        self.avg_time = 60.0
        self.current_streak = 0
        self.best_streak = 0
        self.questions_answered = 0
        self.engagement = self.student_profile.get('engagement', 0.8)
        self.fatigue = 0.0
        
        # History tracking
        self.last_5_difficulties = [0.5] * 5
        self.last_5_topics = [0] * 5
        self.asked_questions = set()
        self.session_performance = []
        self.question_history = []
        
        # Episode tracking
        self.episode_reward = 0.0
        self.episode_learning_gain = 0.0
        
        # Time tracking (for forgetting curves)
        self.time_since_last_practice = np.zeros(self.n_topics, dtype=np.float32)
        
        return self._get_state(), {}
    
    def _get_state(self) -> np.ndarray:
        """Get current state representation"""
        state = []
        
        # Basic metrics (8 values)
        state.append(self.overall_mastery)  # 1
        state.extend(self.topic_mastery.tolist())  # TOTAL_TOPICS
        state.append(self.recent_accuracy)  # 1
        state.append(min(self.avg_time / 300.0, 1.0))  # 1
        state.append(min(self.current_streak / 10.0, 1.0))  # 1
        state.append(min(self.questions_answered / max(1, self.max_questions), 1.0))  # 1
        state.append(self.engagement)  # 1
        state.append(self.fatigue)  # 1
        
        # Recent difficulties (5 values)
        state.extend(self.last_5_difficulties)
        
        # Last 5 topics one-hot (5 * TOTAL_TOPICS values)
        for topic_idx in self.last_5_topics:
            one_hot = [0] * self.n_topics
            if 0 <= topic_idx < self.n_topics:
                one_hot[topic_idx] = 1
            state.extend(one_hot)
        
        # Asked fraction (1 value)
        asked_fraction = len(self.asked_questions) / max(1, self.n_questions)
        state.append(float(np.clip(asked_fraction, 0.0, 1.0)))
        
        return np.array(state, dtype=np.float32)
    
    def _calculate_learning_gain(self, question: Dict, is_correct: bool,
                                 time_taken: float) -> float:
        """
        Calculate learning gain with enhanced factors
        
        Factors:
        - Current mastery level
        - Difficulty matching
        - Learning speed from profile
        - Cognitive traits
        - Time of day (if available)
        - Engagement and fatigue
        """
        topic_idx = question['topic_idx']
        difficulty = question['difficulty']
        
        # Current mastery
        current_mastery = self.topic_mastery[topic_idx]
        
        # Base learning gain
        if is_correct:
            base_gain = (1 - current_mastery) * difficulty * 0.15  # Correct answer increment
        else:
            base_gain = (1 - current_mastery) * difficulty * 0.05  # Incorrect answer increment
        
        # Adjust by student learning speed
        learning_speed = self.student_profile.get('learning_speed', 0.7)
        gain = base_gain * learning_speed
        
        # Adjust by cognitive traits
        cognitive = self.student_profile.get('cognitive_traits', {})
        working_memory = cognitive.get('working_memory', 0.7)
        gain *= (0.7 + 0.3 * working_memory)  # 70-100% of base
        
        # Adjust by engagement and fatigue
        gain *= self.engagement * (1 - self.fatigue * 0.3)
        
        # Growth mindset amplifies learning from mistakes
        if not is_correct:
            growth_mindset = self.student_profile.get('growth_mindset', 0.6)
            gain *= (0.8 + 0.4 * growth_mindset)  # 80-120% for errors
        
        return float(gain)
    
    def _calculate_reward(self, question: Dict, is_correct: bool,
                         time_taken: float, learning_gain: float) -> float:
        """
        Calculate reward with multi-objective components
        
        Reward Components (weighted):
        1. Learning gain (35%)
        2. Correctness (15%)
        3. Difficulty matching (20%)
        4. Engagement maintenance (15%)
        5. Time efficiency (10%)
        6. Long-term retention (5%)
        
        Penalties:
        - Question repetition
        - Poor difficulty matching
        - Large difficulty jumps (for smooth progression)
        """
        topic_idx = question['topic_idx']
        difficulty = question['difficulty']
        current_mastery = self.topic_mastery[topic_idx]
        
        reward = 0.0
        
        # 1. Learning gain (35%)
        reward += learning_gain * REWARD_WEIGHTS['learning_gain']
        
        # 2. Correctness (15%)
        if is_correct:
            reward += REWARD_WEIGHTS['correctness']
        else:
            reward -= REWARD_WEIGHTS['correctness'] / 3  # Smaller penalty
        
        # 3. Difficulty matching (20%)
        # Optimal difficulty is slightly above current mastery (zone of proximal development)
        optimal_difficulty = min(current_mastery + 0.15, 0.95)
        difficulty_match = 1.0 - abs(difficulty - optimal_difficulty)
        reward += difficulty_match * REWARD_WEIGHTS['difficulty_match']
        
        # 4. Engagement maintenance (15%)
        reward += self.engagement * REWARD_WEIGHTS['engagement']
        
        # 5. Time efficiency (10%)
        expected_time = question.get('estimated_time', 60)
        processing_speed = self.student_profile.get('cognitive_traits', {}).get('processing_speed', 1.0)
        adjusted_expected = expected_time / processing_speed
        
        if time_taken <= adjusted_expected * 1.2:
            reward += REWARD_WEIGHTS['time_efficiency']
        elif time_taken > adjusted_expected * 2:
            reward -= REWARD_WEIGHTS['time_efficiency'] / 2
        
        # 6. Long-term retention (5%)
        if len(self.session_performance) >= 3:
            recent_accuracy = np.mean(self.session_performance[-3:])
            if recent_accuracy > 0.7:
                reward += REWARD_WEIGHTS['retention']
        
        # === PENALTIES ===
        
        # Repetition penalty
        q_id = question.get('id', question.get('question_id', -1))
        if q_id in self.asked_questions:
            reward -= PENALTY_REPETITION
        
        # Poor matching penalty
        if abs(difficulty - current_mastery) > 0.4:
            reward -= PENALTY_POOR_MATCH
        
        # Difficulty jump penalty (encourages smooth progression)
        if len(self.last_5_difficulties) > 0:
            last_difficulty = self.last_5_difficulties[-1]
            difficulty_jump = abs(difficulty - last_difficulty)
            if difficulty_jump > 0.3:  # Large jump
                reward -= PENALTY_DIFFICULTY_JUMP * difficulty_jump
        
        return float(reward)
    
    def _simulate_student_answer(self, question: Dict) -> Tuple[bool, float]:
        """
        Simulate student answering with realistic factors
        
        Factors affecting correctness:
        - Topic mastery
        - Difficulty vs mastery gap
        - Consistency (noise in performance)
        - Engagement and fatigue
        - Cognitive traits
        - Response patterns (impulsivity, perfectionism)
        """
        topic_idx = question['topic_idx']
        difficulty = question['difficulty']
        
        # Base probability from mastery
        mastery = self.topic_mastery[topic_idx]
        
        # Adjust by difficulty
        if difficulty > mastery:
            gap = difficulty - mastery
            prob_correct = mastery * (1 - gap * 0.7)
        else:
            surplus = mastery - difficulty
            prob_correct = mastery + surplus * 0.3
        
        # Adjust by consistency (noise)
        consistency = self.student_profile.get('consistency', 0.7)
        noise = np.random.normal(0, 1 - consistency)
        prob_correct = np.clip(prob_correct + noise * 0.15, 0.0, 1.0)
        
        # Adjust by engagement and fatigue
        prob_correct *= self.engagement * (1 - self.fatigue * 0.4)
        
        # Adjust by cognitive traits
        cognitive = self.student_profile.get('cognitive_traits', {})
        working_memory = cognitive.get('working_memory', 0.7)
        pattern_recognition = cognitive.get('pattern_recognition', 0.7)
        
        # Working memory helps with complex questions
        if difficulty > 0.6:
            prob_correct *= (0.8 + 0.2 * working_memory)
        
        # Pattern recognition helps with similar questions
        if len(self.question_history) > 0:
            similar_questions = [q for q in self.question_history[-5:] 
                               if q.get('topic_idx') == topic_idx]
            if similar_questions:
                prob_correct *= (1.0 + 0.1 * pattern_recognition)
        
        # Response patterns
        response = self.student_profile.get('response_patterns', {})
        impulsivity = response.get('impulsivity', 0.5)
        
        # High impulsivity reduces accuracy slightly but speeds up responses
        prob_correct *= (1.0 - impulsivity * 0.1)
        
        # Determine if correct
        is_correct = np.random.random() < prob_correct
        
        # === SIMULATE TIME TAKEN ===
        base_time = question.get('estimated_time', 60)
        time_factor = 1.0
        
        # Difficulty adjustment
        if difficulty > mastery:
            time_factor *= (1.0 + (difficulty - mastery))
        
        # Cognitive processing speed
        processing_speed = cognitive.get('processing_speed', 1.0)
        time_factor /= processing_speed
        
        # Engagement (lower engagement = more time)
        time_factor *= (2.0 - self.engagement)
        
        # Perfectionism increases time
        perfectionism = response.get('perfectionism', 0.5)
        time_factor *= (1.0 + perfectionism * 0.3)
        
        # Impulsivity decreases time
        time_factor *= (1.0 - impulsivity * 0.3)
        
        # Random variation
        time_taken = base_time * time_factor * np.random.uniform(0.7, 1.3)
        
        return bool(is_correct), float(time_taken)
    
    def _update_student_state(self, question: Dict, is_correct: bool,
                             time_taken: float, learning_gain: float):
        """
        Update student knowledge state with forgetting curves
        
        Updates:
        - Topic mastery (with learning and forgetting)
        - Overall mastery
        - Recent accuracy
        - Streak tracking
        - Engagement (based on difficulty matching)
        - Fatigue
        - History
        """
        topic_idx = question['topic_idx']
        difficulty = question['difficulty']
        
        # === APPLY FORGETTING TO ALL TOPICS (NON-STATIONARITY) ===
        decay_rate = self.student_profile.get('mastery_decay_rate', 0.005)
        forgetting_steepness = self.student_profile.get('forgetting_curve_steepness', 1.0)
        
        # Exponential decay based on time since practice
        for i in range(self.n_topics):
            if i != topic_idx:  # Don't decay the topic just practiced
                time_factor = self.time_since_last_practice[i]
                decay = decay_rate * (time_factor ** forgetting_steepness)
                self.topic_mastery[i] *= (1 - decay)
                self.topic_mastery[i] = max(0.05, self.topic_mastery[i])
                self.time_since_last_practice[i] += 1
        
        # Reset time for practiced topic
        self.time_since_last_practice[topic_idx] = 0
        
        # === UPDATE TOPIC MASTERY (LEARNING) ===
        self.topic_mastery[topic_idx] += learning_gain
        self.topic_mastery[topic_idx] = np.clip(self.topic_mastery[topic_idx], 0.0, 1.0)
        
        # === UPDATE OVERALL MASTERY ===
        self.overall_mastery = float(np.mean(self.topic_mastery))
        
        # === UPDATE RECENT ACCURACY ===
        self.session_performance.append(1 if is_correct else 0)
        if len(self.session_performance) >= 1:
            self.recent_accuracy = float(np.mean(self.session_performance[-10:]))
        
        # === UPDATE AVERAGE TIME ===
        if self.questions_answered > 0:
            self.avg_time = ((self.avg_time * self.questions_answered + time_taken) /
                           (self.questions_answered + 1))
        else:
            self.avg_time = float(time_taken)
        
        # === UPDATE STREAK ===
        if is_correct:
            self.current_streak += 1
            self.best_streak = max(self.best_streak, self.current_streak)
        else:
            self.current_streak = 0
        
        # === UPDATE HISTORY ===
        self.last_5_difficulties.pop(0)
        self.last_5_difficulties.append(difficulty)
        
        self.last_5_topics.pop(0)
        self.last_5_topics.append(topic_idx)
        
        self.question_history.append(question)
        
        # === UPDATE ENGAGEMENT ===
        difficulty_match = 1.0 - abs(difficulty - self.topic_mastery[topic_idx])
        if difficulty_match > 0.7:
            self.engagement = min(1.0, self.engagement + 0.02)
        else:
            self.engagement = max(0.3, self.engagement - 0.03)
        
        # Self-regulation helps maintain engagement
        self_regulation = self.student_profile.get('self_regulation', 0.6)
        self.engagement += (0.8 - self.engagement) * self_regulation * 0.05
        
        # === UPDATE FATIGUE ===
        fatigue_rate = self.student_profile.get('fatigue_rate', 0.02)
        self.fatigue = min(1.0, self.fatigue + fatigue_rate)
        
        # Recovery during session (small)
        recovery_rate = self.student_profile.get('recovery_rate', 0.01)
        if self.questions_answered % 5 == 0:  # Recovery every 5 questions
            self.fatigue = max(0.0, self.fatigue - recovery_rate)
        
        # === MARK QUESTION AS ASKED ===
        q_id = question.get('id', question.get('question_id', -1))
        self.asked_questions.add(q_id)
        self.questions_answered += 1
    
    def step(self, action: int) -> Tuple[np.ndarray, float, bool, bool, Dict]:
        """Execute one step in the environment"""
        
        # Get selected question
        question = self.question_bank[action]
        
        # Simulate student answer
        is_correct, time_taken = self._simulate_student_answer(question)
        
        # Calculate learning gain
        learning_gain = self._calculate_learning_gain(question, is_correct, time_taken)
        
        # Calculate reward
        reward = self._calculate_reward(question, is_correct, time_taken, learning_gain)
        
        # Update state
        self._update_student_state(question, is_correct, time_taken, learning_gain)
        
        # Check if episode is done
        terminated = self.questions_answered >= self.max_questions
        truncated = False
        
        # Track episode metrics
        self.episode_reward += reward
        self.episode_learning_gain += learning_gain
        
        # Get new state
        next_state = self._get_state()
        
        # Comprehensive info dictionary
        info = {
            'is_correct': is_correct,
            'time_taken': time_taken,
            'learning_gain': learning_gain,
            'engagement': self.engagement,
            'fatigue': self.fatigue,
            'overall_mastery': self.overall_mastery,
            'topic_mastery': float(self.topic_mastery[question['topic_idx']]),
            'current_streak': self.current_streak,
            'questions_answered': self.questions_answered,
            'episode_reward': self.episode_reward,
            'episode_learning_gain': self.episode_learning_gain,
            'difficulty': question['difficulty'],
            'topic_idx': question['topic_idx']
        }
        
        return next_state, float(reward), bool(terminated), bool(truncated), info
    
    def render(self):
        """Render environment state (for debugging)"""
        if self.questions_answered > 0:
            print(f"\n{'='*60}")
            print(f"  Quiz Session Progress")
            print(f"{'='*60}")
            print(f"Questions: {self.questions_answered}/{self.max_questions}")
            print(f"Overall Mastery: {self.overall_mastery:.3f}")
            print(f"Recent Accuracy: {self.recent_accuracy:.3f}")
            print(f"Current Streak: {self.current_streak} (Best: {self.best_streak})")
            print(f"Engagement: {self.engagement:.3f}")
            print(f"Fatigue: {self.fatigue:.3f}")
            print(f"Episode Reward: {self.episode_reward:.2f}")
            print(f"Learning Gain: {self.episode_learning_gain:.3f}")
            print(f"{'='*60}\n")
