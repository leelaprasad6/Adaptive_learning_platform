"""
Database Models using SQLAlchemy
Complete schema for Adaptive Learning Platform
"""

from sqlalchemy import create_engine, Column, Integer, String, Float, Boolean, DateTime, Text, ForeignKey, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, sessionmaker
from datetime import datetime

Base = declarative_base()


class User(Base):
    """User account information"""
    __tablename__ = 'users'
    
    user_id = Column(String, primary_key=True)
    username = Column(String, unique=True, nullable=False)
    email = Column(String)
    password_hash = Column(String)  # Simple hash for demo
    created_at = Column(DateTime, default=datetime.utcnow)
    total_sessions = Column(Integer, default=0)
    total_questions_answered = Column(Integer, default=0)
    
    # Relationships
    sessions = relationship("QuizSession", back_populates="user", cascade="all, delete-orphan")
    knowledge = relationship("UserKnowledge", back_populates="user", cascade="all, delete-orphan")
    metrics = relationship("UserMetrics", back_populates="user", uselist=False, cascade="all, delete-orphan")
    profile = relationship("UserProfile", back_populates="user", uselist=False, cascade="all, delete-orphan")
    study_plans = relationship("StudyPlan", back_populates="user", cascade="all, delete-orphan")


class UserProfile(Base):
    """Extended user profile with learning characteristics"""
    __tablename__ = 'user_profiles'
    
    user_id = Column(String, ForeignKey('users.user_id'), primary_key=True)
    subject_aptitudes = Column(JSON)  # Dict of subject: aptitude
    learning_style = Column(JSON)  # VARK preferences
    cognitive_traits = Column(JSON)  # Working memory, attention, etc
    temporal_pattern = Column(JSON)  # Peak performance times
    motivation = Column(Float, default=0.7)
    self_regulation = Column(Float, default=0.6)
    
    user = relationship("User", back_populates="profile")


class QuizSession(Base):
    """Individual quiz session records"""
    __tablename__ = 'quiz_sessions'
    
    session_id = Column(String, primary_key=True)
    user_id = Column(String, ForeignKey('users.user_id'))
    subject = Column(String)
    started_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime)
    questions_answered = Column(Integer, default=0)
    correct_answers = Column(Integer, default=0)
    total_time_seconds = Column(Integer)
    final_engagement = Column(Float)
    learning_gain = Column(Float)
    algorithm_used = Column(String, default='PPO')
    
    user = relationship("User", back_populates="sessions")
    responses = relationship("QuestionResponse", back_populates="session", cascade="all, delete-orphan")


class QuestionResponse(Base):
    """Individual question responses within sessions"""
    __tablename__ = 'question_responses'
    
    response_id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String, ForeignKey('quiz_sessions.session_id'))
    question_id = Column(Integer)
    topic = Column(String)
    subject = Column(String)
    difficulty = Column(Float)
    is_correct = Column(Boolean)
    time_taken = Column(Integer)
    answered_at = Column(DateTime, default=datetime.utcnow)
    
    session = relationship("QuizSession", back_populates="responses")


class UserKnowledge(Base):
    """User's knowledge state for each topic"""
    __tablename__ = 'user_knowledge'
    
    user_id = Column(String, ForeignKey('users.user_id'), primary_key=True)
    topic = Column(String, primary_key=True)
    subject = Column(String)
    topic_idx = Column(Integer)
    mastery_level = Column(Float, default=0.3)
    last_updated = Column(DateTime, default=datetime.utcnow)
    questions_attempted = Column(Integer, default=0)
    questions_correct = Column(Integer, default=0)
    last_practice_date = Column(DateTime)
    
    user = relationship("User", back_populates="knowledge")


class UserMetrics(Base):
    """Aggregate user metrics and statistics"""
    __tablename__ = 'user_metrics'
    
    user_id = Column(String, ForeignKey('users.user_id'), primary_key=True)
    overall_mastery = Column(Float, default=0.3)
    avg_engagement = Column(Float, default=0.8)
    current_streak = Column(Integer, default=0)
    best_streak = Column(Integer, default=0)
    avg_accuracy = Column(Float, default=0.0)
    total_learning_gain = Column(Float, default=0.0)
    last_session_date = Column(DateTime)
    topic_mastery_vector = Column(JSON)  # List of 200 mastery values
    
    user = relationship("User", back_populates="metrics")


class Question(Base):
    """Question bank storage"""
    __tablename__ = 'questions'
    
    question_id = Column(Integer, primary_key=True)
    subject = Column(String, nullable=False)
    topic = Column(String, nullable=False)
    topic_idx = Column(Integer, nullable=False)
    difficulty = Column(Float, nullable=False)
    difficulty_level = Column(Integer, nullable=False)
    question_type = Column(String, nullable=False)
    question_text = Column(Text, nullable=False)
    options = Column(JSON)
    correct_answer = Column(Integer, nullable=False)
    explanation = Column(Text)
    estimated_time = Column(Integer, default=60)
    tags = Column(JSON)
    hint = Column(Text)


class ContentItem(Base):
    """Learning content library"""
    __tablename__ = 'content_library'
    
    content_id = Column(Integer, primary_key=True)
    subject = Column(String, nullable=False)
    topic = Column(String, nullable=False)
    topic_idx = Column(Integer)
    type = Column(String, nullable=False)  # article, video, exercise, tutorial, reference
    difficulty = Column(Float)
    difficulty_level = Column(Integer)
    title = Column(String, nullable=False)
    description = Column(Text)
    url = Column(String)
    content = Column(Text)
    duration_minutes = Column(Integer)
    tags = Column(JSON)
    rating = Column(Float)
    author = Column(String)
    created_date = Column(DateTime, default=datetime.utcnow)


class StudyPlan(Base):
    """AI-generated study plans for users"""
    __tablename__ = 'study_plans'
    
    plan_id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(String, ForeignKey('users.user_id'))
    generated_at = Column(DateTime, default=datetime.utcnow)
    target_date = Column(DateTime)
    weak_topics = Column(JSON)  # List of topics to focus on
    recommended_content = Column(JSON)  # Content IDs
    schedule = Column(JSON)  # Weekly schedule with daily goals
    status = Column(String, default='active')  # active, completed, paused
    progress = Column(Float, default=0.0)
    
    user = relationship("User", back_populates="study_plans")


# Database utility functions
def get_engine(database_url='sqlite:///database/adaptive_learning.db'):
    """Create database engine"""
    return create_engine(database_url, echo=False)


def get_session(engine=None):
    """Get database session"""
    if engine is None:
        engine = get_engine()
    Session = sessionmaker(bind=engine)
    return Session()


def create_all_tables(engine=None):
    """Create all tables in the database"""
    if engine is None:
        engine = get_engine()
    Base.metadata.create_all(engine)
    print("✅ All database tables created successfully")


def drop_all_tables(engine=None):
    """Drop all tables (use with caution!)"""
    if engine is None:
        engine = get_engine()
    Base.metadata.drop_all(engine)
    print("⚠️  All database tables dropped")


if __name__ == '__main__':
    # Test database creation
    print("Testing database models...")
    engine = get_engine()
    create_all_tables(engine)
    print("Database schema created successfully!")
