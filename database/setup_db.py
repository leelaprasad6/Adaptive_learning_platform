"""
Database Setup and Initialization
Loads questions, content, and creates demo user
"""

import sys
import json
import hashlib
import uuid
from pathlib import Path
from datetime import datetime

sys.path.append(str(Path(__file__).parent.parent))

from database.models import (
    get_engine, get_session, create_all_tables,
    User, UserProfile, UserMetrics, Question, ContentItem
)
from config.config import SUBJECTS, get_all_topics


def hash_password(password: str) -> str:
    """Simple password hashing for demo"""
    return hashlib.sha256(password.encode()).hexdigest()


def setup_database():
    """Complete database setup"""
    
    print("\n" + "="*80)
    print("  DATABASE SETUP")
    print("="*80 + "\n")
    
    # Create engine and tables
    print("1️⃣  Creating database schema...")
    engine = get_engine()
    create_all_tables(engine)
    session = get_session(engine)
    
    # Load questions
    print("\n2️⃣  Loading question bank...")
    questions_file = Path('data/questions/question_bank.json')
    
    if questions_file.exists():
        with open(questions_file, 'r', encoding='utf-8') as f:
            questions_data = json.load(f)
        
        print(f"   Found {len(questions_data):,} questions")
        
        # Clear existing questions
        session.query(Question).delete()
        
        # Add questions in batches
        batch_size = 1000
        for i in range(0, len(questions_data), batch_size):
            batch = questions_data[i:i+batch_size]
            
            for q_data in batch:
                question = Question(
                    question_id=q_data['id'],
                    subject=q_data['subject'],
                    topic=q_data['topic'],
                    topic_idx=q_data['topic_idx'],
                    difficulty=q_data['difficulty'],
                    difficulty_level=q_data['difficulty_level'],
                    question_type=q_data['question_type'],
                    question_text=q_data['question_text'],
                    options=q_data['options'],
                    correct_answer=q_data['correct_answer'],
                    explanation=q_data['explanation'],
                    estimated_time=q_data['estimated_time'],
                    tags=q_data.get('tags', []),
                    hint=q_data.get('hint', '')
                )
                session.add(question)
            
            session.commit()
            print(f"   Loaded {min(i+batch_size, len(questions_data)):,}/{len(questions_data):,} questions...", end='\r')
        
        print(f"\n   ✅ Loaded {len(questions_data):,} questions")
    else:
        print(f"   ⚠️  Question bank not found at {questions_file}")
        print(f"   Run: python models/training/question_bank.py")
    
    # Load content library
    print("\n3️⃣  Loading content library...")
    content_file = Path('data/content_library/content_library.json')
    
    if content_file.exists():
        with open(content_file, 'r', encoding='utf-8') as f:
            content_data = json.load(f)
        
        print(f"   Found {len(content_data):,} content items")
        
        # Clear existing content
        session.query(ContentItem).delete()
        
        # Add content in batches
        for i in range(0, len(content_data), batch_size):
            batch = content_data[i:i+batch_size]
            
            for c_data in batch:
                content = ContentItem(
                    content_id=c_data['id'],
                    subject=c_data['subject'],
                    topic=c_data['topic'],
                    topic_idx=c_data.get('topic_idx'),
                    type=c_data['type'],
                    difficulty=c_data['difficulty'],
                    difficulty_level=c_data['difficulty_level'],
                    title=c_data['title'],
                    description=c_data['description'],
                    url=c_data.get('url', ''),
                    content=c_data.get('content', ''),
                    duration_minutes=c_data['duration_minutes'],
                    tags=c_data.get('tags', []),
                    rating=c_data.get('rating', 4.0),
                    author=c_data.get('author', 'System')
                )
                session.add(content)
            
            session.commit()
            print(f"   Loaded {min(i+batch_size, len(content_data)):,}/{len(content_data):,} items...", end='\r')
        
        print(f"\n   ✅ Loaded {len(content_data):,} content items")
    else:
        print(f"   ⚠️  Content library not found at {content_file}")
        print(f"   Run: python models/training/content_generator.py")
    

    
    session.close()
    
    # Print summary
    print("\n" + "="*80)
    print("  DATABASE SETUP COMPLETE")
    print("="*80)
    
    session = get_session(engine)
    
    stats = {
        'questions': session.query(Question).count(),
        'content_items': session.query(ContentItem).count()
    }
    
    print(f"\n📊 Database Statistics:")
    print(f"   Questions: {stats['questions']:,}")
    print(f"   Content Items: {stats['content_items']:,}")
    
    print(f"\n📁 User Data Folders:")
    print(f"   Simulated Users: data/simulated_users/ (for RL training)")
    print(f"   Real Users: data/real_users/ (populated when users register)")
    
    print("\n✅ Database is ready!")
    print("   Users will be created when they register through the frontend")
    print("="*80 + "\n")
    
    session.close()


if __name__ == '__main__':
    setup_database()
