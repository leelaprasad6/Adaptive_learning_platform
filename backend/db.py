"""
Database Helper for Flask Backend
Provides per-request database connections with proper cleanup
"""

import sqlite3
from flask import g
from pathlib import Path

DATABASE = 'database/adaptive_learning.db'


def get_db():
    """
    Get database connection for current request.
    Connection is cached in Flask's g object and reused for the request.
    Automatically closed at request end via close_db().
    """
    if 'db' not in g:
        # Create connection
        g.db = sqlite3.connect(
            DATABASE,
            timeout=30.0,
            check_same_thread=False,
            isolation_level=None  # Autocommit mode
        )
        
        # Enable WAL mode for better concurrency
        g.db.execute('PRAGMA journal_mode=WAL')
        g.db.execute('PRAGMA busy_timeout=30000')  # 30 seconds
        g.db.execute('PRAGMA foreign_keys=ON')
        
        # Row factory to get dict-like results
        g.db.row_factory = sqlite3.Row
    
    return g.db


def close_db(e=None):
    """
    Close database connection at end of request.
    Called automatically by Flask's teardown_appcontext.
    """
    db = g.pop('db', None)
    
    if db is not None:
        try:
            db.close()
        except Exception:
            pass  # Ignore errors during close


def init_db(app):
    """
    Initialize database with schema if it doesn't exist.
    Call this once at app startup.
    """
    db_path = Path(DATABASE)
    
    # Create database directory if needed
    db_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Create tables if they don't exist
    conn = sqlite3.connect(DATABASE, timeout=30)
    conn.execute('PRAGMA journal_mode=WAL')
    conn.execute('PRAGMA foreign_keys=ON')
    
    cursor = conn.cursor()
    
    # Users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            user_id TEXT PRIMARY KEY,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            total_sessions INTEGER DEFAULT 0,
            total_questions_answered INTEGER DEFAULT 0
        )
    ''')
    
    # User profiles table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS user_profiles (
            user_id TEXT PRIMARY KEY,
            subject_aptitudes TEXT,
            learning_style TEXT,
            difficulty_preference REAL DEFAULT 0.5,
            FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
        )
    ''')
    
    # User metrics table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS user_metrics (
            user_id TEXT PRIMARY KEY,
            overall_mastery REAL DEFAULT 0.3,
            avg_engagement REAL DEFAULT 0.8,
            current_streak INTEGER DEFAULT 0,
            best_streak INTEGER DEFAULT 0,
            avg_accuracy REAL DEFAULT 0.0,
            total_learning_gain REAL DEFAULT 0.0,
            FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
        )
    ''')
    
    # Quiz sessions table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS quiz_sessions (
            session_id TEXT PRIMARY KEY,
            user_id TEXT NOT NULL,
            subject TEXT,
            started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            completed_at TIMESTAMP,
            questions_answered INTEGER DEFAULT 0,
            correct_answers INTEGER DEFAULT 0,
            total_reward REAL DEFAULT 0.0,
            avg_difficulty REAL DEFAULT 0.5,
            FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
        )
    ''')
    
    # User question history
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS user_question_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL,
            session_id TEXT,
            question_id INTEGER,
            topic_idx INTEGER,
            difficulty REAL,
            is_correct INTEGER,
            time_taken REAL,
            answered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
            FOREIGN KEY (session_id) REFERENCES quiz_sessions(session_id) ON DELETE CASCADE
        )
    ''')
    
    conn.commit()
    conn.close()
    
    print(f"✅ Database initialized at {DATABASE}")