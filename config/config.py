"""
Comprehensive Configuration for Adaptive Learning Platform
10 Computer Science Subjects - AI, ML, Python, etc.
"""

import os
from pathlib import Path

# ============================================================================
# PROJECT PATHS
# ============================================================================
BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / 'data'
MODELS_DIR = BASE_DIR / 'models'
LOGS_DIR = BASE_DIR / 'logs'
DATABASE_DIR = BASE_DIR / 'database'

# ============================================================================
# DATABASE CONFIGURATION
# ============================================================================
DATABASE_URL = "sqlite:///database/adaptive_learning.db"
DATABASE_PATH = str(DATABASE_DIR / 'adaptive_learning.db')

# ============================================================================
# API CONFIGURATION
# ============================================================================
FLASK_HOST = "0.0.0.0"
FLASK_PORT = 5000
FLASK_DEBUG = False

FASTAPI_HOST = "0.0.0.0"
FASTAPI_PORT = 8000
FASTAPI_DEBUG = False

ALLOWED_ORIGINS = [
    "http://localhost:8501",
    "http://127.0.0.1:8501",
    "http://localhost:3000",
]

# ============================================================================
# SUBJECT AND TOPIC DEFINITIONS - 10 COMPUTER SCIENCE SUBJECTS
# ============================================================================

SUBJECTS = {
    'python_programming': {
        'name': 'Python Programming',
        'icon': '🐍',
        'description': 'Core Python programming concepts',
        'topics': [
            'Variables and Data Types', 'Control Flow', 'Functions', 'Lists and Tuples',
            'Dictionaries and Sets', 'String Manipulation', 'File I/O', 'Exception Handling',
            'Object-Oriented Programming', 'Modules and Packages', 'List Comprehensions',
            'Decorators', 'Generators', 'Context Managers', 'Regular Expressions',
            'Lambda Functions', 'Map/Filter/Reduce', 'Iterators', 'Threading', 'Asyncio'
        ]
    },
    'data_structures': {
        'name': 'Data Structures & Algorithms',
        'icon': '📊',
        'description': 'Essential data structures and algorithms',
        'topics': [
            'Arrays and Lists', 'Linked Lists', 'Stacks', 'Queues',
            'Hash Tables', 'Trees', 'Binary Search Trees', 'Heaps',
            'Graphs', 'Sorting Algorithms', 'Searching Algorithms', 'Dynamic Programming',
            'Greedy Algorithms', 'Backtracking', 'Divide and Conquer', 'Graph Traversal',
            'Time Complexity', 'Space Complexity', 'Recursion', 'Memoization'
        ]
    },
    'machine_learning': {
        'name': 'Machine Learning',
        'icon': '🤖',
        'description': 'Machine learning algorithms and techniques',
        'topics': [
            'Supervised Learning', 'Unsupervised Learning', 'Linear Regression', 'Logistic Regression',
            'Decision Trees', 'Random Forests', 'SVM', 'K-Nearest Neighbors',
            'Naive Bayes', 'Clustering', 'K-Means', 'Hierarchical Clustering',
            'Dimensionality Reduction', 'PCA', 'Feature Engineering', 'Model Evaluation',
            'Cross Validation', 'Overfitting and Underfitting', 'Ensemble Methods', 'Gradient Boosting'
        ]
    },
    'deep_learning': {
        'name': 'Deep Learning & Neural Networks',
        'icon': '🧠',
        'description': 'Neural networks and deep learning',
        'topics': [
            'Neural Networks Basics', 'Activation Functions', 'Backpropagation', 'Gradient Descent',
            'CNN', 'RNN', 'LSTM', 'GRU',
            'Transfer Learning', 'Autoencoders', 'GANs', 'Transformers',
            'Attention Mechanism', 'BERT', 'GPT', 'Image Classification',
            'Object Detection', 'NLP', 'Computer Vision', 'PyTorch and TensorFlow'
        ]
    },
    'ai_fundamentals': {
        'name': 'Artificial Intelligence',
        'icon': '🎯',
        'description': 'AI concepts and techniques',
        'topics': [
            'Search Algorithms', 'Heuristic Search', 'A* Algorithm', 'Minimax',
            'Alpha-Beta Pruning', 'Constraint Satisfaction', 'Knowledge Representation', 'Logic',
            'Planning', 'Markov Decision Processes', 'Reinforcement Learning', 'Q-Learning',
            'Policy Gradient', 'Multi-Agent Systems', 'Game Theory', 'Probabilistic Reasoning',
            'Bayesian Networks', 'Hidden Markov Models', 'Expert Systems', 'Fuzzy Logic'
        ]
    },
    'web_development': {
        'name': 'Web Development',
        'icon': '🌐',
        'description': 'Web technologies and frameworks',
        'topics': [
            'HTML5', 'CSS3', 'JavaScript', 'React',
            'Vue.js', 'Angular', 'Node.js', 'Express',
            'RESTful APIs', 'GraphQL', 'WebSockets', 'Authentication',
            'Flask', 'Django', 'FastAPI', 'Databases',
            'SQL', 'MongoDB', 'Redis', 'Deployment'
        ]
    },
    'databases': {
        'name': 'Databases & SQL',
        'icon': '💾',
        'description': 'Database management and querying',
        'topics': [
            'Relational Databases', 'SQL Basics', 'Joins', 'Subqueries',
            'Indexes', 'Normalization', 'Transactions', 'ACID Properties',
            'NoSQL', 'MongoDB', 'Redis', 'Cassandra',
            'Database Design', 'Query Optimization', 'Stored Procedures', 'Triggers',
            'Views', 'Data Warehousing', 'ETL', 'Database Security'
        ]
    },
    'cloud_devops': {
        'name': 'Cloud Computing & DevOps',
        'icon': '☁️',
        'description': 'Cloud platforms and DevOps practices',
        'topics': [
            'AWS Basics', 'EC2', 'S3', 'Lambda',
            'Azure', 'Google Cloud', 'Docker', 'Kubernetes',
            'CI/CD', 'Jenkins', 'GitHub Actions', 'Terraform',
            'Ansible', 'Monitoring', 'Logging', 'Load Balancing',
            'Microservices', 'Serverless', 'API Gateway', 'Cloud Security'
        ]
    },
    'cybersecurity': {
        'name': 'Cybersecurity',
        'icon': '🔒',
        'description': 'Security principles and practices',
        'topics': [
            'Cryptography', 'Encryption', 'Hashing', 'Digital Signatures',
            'SSL/TLS', 'Authentication', 'Authorization', 'OAuth',
            'SQL Injection', 'XSS', 'CSRF', 'Security Testing',
            'Penetration Testing', 'Network Security', 'Firewalls', 'VPN',
            'Intrusion Detection', 'Malware Analysis', 'Secure Coding', 'GDPR'
        ]
    },
    'software_engineering': {
        'name': 'Software Engineering',
        'icon': '⚙️',
        'description': 'Software development practices',
        'topics': [
            'SDLC', 'Agile', 'Scrum', 'Kanban',
            'Version Control', 'Git', 'Code Review', 'Testing',
            'Unit Testing', 'Integration Testing', 'TDD', 'BDD',
            'Design Patterns', 'SOLID Principles', 'Refactoring', 'Clean Code',
            'Documentation', 'Project Management', 'Requirements Engineering', 'Software Architecture'
        ]
    }
}

# Calculate totals
TOTAL_TOPICS = sum(len(subject['topics']) for subject in SUBJECTS.values())
SUBJECT_NAMES = list(SUBJECTS.keys())
N_SUBJECTS = len(SUBJECTS)

# Topic mappings
TOPIC_TO_SUBJECT = {}
GLOBAL_TOPIC_INDEX = {}
current_index = 0

for subject_key, subject_data in SUBJECTS.items():
    for topic in subject_data['topics']:
        TOPIC_TO_SUBJECT[topic] = subject_key
        GLOBAL_TOPIC_INDEX[topic] = current_index
        current_index += 1

# ============================================================================
# QUESTION BANK CONFIGURATION
# ============================================================================
DIFFICULTY_LEVELS = 5
QUESTIONS_PER_TOPIC_DIFFICULTY = 6
TOTAL_QUESTIONS = TOTAL_TOPICS * DIFFICULTY_LEVELS * QUESTIONS_PER_TOPIC_DIFFICULTY

QUESTION_TYPES = ['mcq', 'true_false', 'fill_blank', 'numerical']
MCQ_OPTIONS_COUNT = 4

# ============================================================================
# STUDENT PROFILE CONFIGURATION
# ============================================================================
N_STUDENT_PROFILES = 50

LEARNING_SPEED_MIN = 0.2
LEARNING_SPEED_MAX = 1.5
START_LEVEL_MIN = 0.05
START_LEVEL_MAX = 0.75
CONSISTENCY_MIN = 0.2
CONSISTENCY_MAX = 0.98
ENGAGEMENT_MIN = 0.3
ENGAGEMENT_MAX = 1.0
DIFFICULTY_PREF_MIN = 0.2
DIFFICULTY_PREF_MAX = 1.2
MASTERY_DECAY_MIN = 0.0005
MASTERY_DECAY_MAX = 0.015
FATIGUE_RATE_MIN = 0.005
FATIGUE_RATE_MAX = 0.06

# ============================================================================
# RL ENVIRONMENT CONFIGURATION
# ============================================================================

MAX_QUESTIONS_PER_SESSION = 25

# State space dimension - CORRECTED
# Components:
# - overall_mastery: 1
# - topic_mastery: TOTAL_TOPICS (200)
# - recent_accuracy: 1
# - avg_time_ratio: 1
# - current_streak_norm: 1
# - questions_ratio: 1
# - engagement: 1
# - fatigue: 1
# - last_5_difficulties: 5
# - last_5_topics (one-hot): 5 * TOTAL_TOPICS (1000)
# - asked_fraction: 1
# Total: 1 + 200 + 6 + 5 + 1000 + 1 = 1213
STATE_DIM = 1 + TOTAL_TOPICS + 6 + 5 + (5 * TOTAL_TOPICS) + 1

# Reward function weights
REWARD_WEIGHTS = {
    'learning_gain': 0.35,
    'correctness': 0.15,
    'difficulty_match': 0.20,
    'engagement': 0.15,
    'time_efficiency': 0.10,
    'retention': 0.05
}

# Penalties
PENALTY_REPETITION = 3.0
PENALTY_POOR_MATCH = 1.5
PENALTY_DIFFICULTY_JUMP = 2.0

# Difficulty matching
OPTIMAL_DIFFICULTY_OFFSET = 0.15
POOR_MATCH_THRESHOLD = 0.4
DIFFICULTY_JUMP_THRESHOLD = 0.3

# ============================================================================
# TRAINING CONFIGURATION - FASTER SETTINGS
# ============================================================================

TOTAL_TIMESTEPS = 10000  # Reduced for faster training
N_PARALLEL_ENVS = 4  # Reduced
EVAL_FREQ = 5000
N_EVAL_EPISODES = 10
SAVE_FREQ = 10000
N_TRAINING_SEEDS = 1  # Single seed for faster testing

# PPO (Optimized)
PPO_CONFIG = {
    'learning_rate': 2.5e-4,
    'n_steps': 2048,
    'batch_size': 64,
    'n_epochs': 10,
    'gamma': 0.99,
    'gae_lambda': 0.95,
    'clip_range': 0.2,
    'clip_range_vf': None,
    'ent_coef': 0.01,
    'vf_coef': 0.5,
    'max_grad_norm': 0.5,
    'policy_kwargs': dict(net_arch=[dict(pi=[256, 256], vf=[256, 256])]),
    'verbose': 1,
    'tensorboard_log': str(LOGS_DIR / 'tensorboard' / 'ppo')
}

# A2C (Standard)
A2C_CONFIG = {
    'learning_rate': 7e-4,
    'n_steps': 5,
    'gamma': 0.99,
    'gae_lambda': 1.0,
    'ent_coef': 0.01,
    'vf_coef': 0.5,
    'max_grad_norm': 0.5,
    'policy_kwargs': dict(net_arch=[dict(pi=[128, 128], vf=[128, 128])]),
    'verbose': 1,
    'tensorboard_log': str(LOGS_DIR / 'tensorboard' / 'a2c')
}

# DQN (Standard)
DQN_CONFIG = {
    'learning_rate': 1e-4,
    'buffer_size': 100000,
    'learning_starts': 1000,
    'batch_size': 32,
    'tau': 1.0,
    'gamma': 0.99,
    'train_freq': 4,
    'gradient_steps': 1,
    'target_update_interval': 1000,
    'exploration_fraction': 0.1,
    'exploration_initial_eps': 1.0,
    'exploration_final_eps': 0.05,
    'policy_kwargs': dict(net_arch=[256, 256]),
    'verbose': 1,
    'tensorboard_log': str(LOGS_DIR / 'tensorboard' / 'dqn')
}

# ============================================================================
# CONTENT LIBRARY CONFIGURATION
# ============================================================================

CONTENT_TYPES = ['article', 'video', 'exercise', 'tutorial', 'reference']
CONTENT_DIFFICULTY_LEVELS = 5
CONTENT_ITEMS_PER_TOPIC = 10

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def get_subject_info(subject_key):
    return SUBJECTS.get(subject_key)

def get_all_topics():
    topics = []
    for subject_data in SUBJECTS.values():
        topics.extend(subject_data['topics'])
    return topics

def get_topics_for_subject(subject_key):
    subject = SUBJECTS.get(subject_key)
    return subject['topics'] if subject else []

def get_global_topic_index(topic_name):
    return GLOBAL_TOPIC_INDEX.get(topic_name)

def get_subject_for_topic(topic_name):
    return TOPIC_TO_SUBJECT.get(topic_name)

if __name__ == '__main__':
    print("\n" + "="*80)
    print("  CONFIGURATION SUMMARY")
    print("="*80)
    print(f"\n📚 Subjects: {N_SUBJECTS}")
    for subject_key, subject_data in SUBJECTS.items():
        print(f"  • {subject_data['icon']} {subject_data['name']}: {len(subject_data['topics'])} topics")
    print(f"\n📊 Total Topics: {TOTAL_TOPICS}")
    print(f"📝 Total Questions: {TOTAL_QUESTIONS:,}")
    print(f"📏 State Dimension: {STATE_DIM}")
    print(f"⏱️  Training Timesteps: {TOTAL_TIMESTEPS:,}")
    print("="*80 + "\n")
