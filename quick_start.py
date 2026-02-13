"""
Quick Start Script
One-click setup for Adaptive Learning Platform
"""

import os
import sys
import subprocess
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent
os.chdir(PROJECT_ROOT)

print("""
╔══════════════════════════════════════════════════════════════════════╗
║                                                                      ║
║        🎓 ADAPTIVE LEARNING PLATFORM - QUICK START 🚀               ║
║                                                                      ║
╚══════════════════════════════════════════════════════════════════════╝
""")

def run_command(cmd, description):
    """Run a command and print status"""
    print(f"\n{description}...")
    try:
        result = subprocess.run(cmd, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} complete")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed:")
        print(e.stderr)
        return False

print("\n📋 This script will:")
print("  1. Check Python dependencies")
print("  2. Generate question bank (6,000+ questions)")
print("  3. Generate student profiles (50 profiles)")
print("  4. Generate content library (2,000+ items)")
print("  5. Initialize database")
print("  6. Option to train models or use demo mode")

input("\nPress Enter to continue...")

# Step 1: Check dependencies
print("\n" + "="*80)
print("STEP 1: Checking Dependencies")
print("="*80)

required_packages = [
    'stable_baselines3',
    'gymnasium',
    'torch',
    'flask',
    'streamlit',
    'sqlalchemy',
    'pandas',
    'plotly'
]

missing = []
for pkg in required_packages:
    try:
        __import__(pkg)
        print(f"  ✅ {pkg}")
    except ImportError:
        print(f"  ❌ {pkg} - MISSING")
        missing.append(pkg)

if missing:
    print(f"\n⚠️  Missing packages: {', '.join(missing)}")
    print("\nInstall with: pip install -r requirements.txt")
    sys.exit(1)

# Step 2: Generate question bank
print("\n" + "="*80)
print("STEP 2: Generating Question Bank")
print("="*80)

if Path('data/questions/question_bank.json').exists():
    print("  Question bank already exists. Regenerate? (y/n): ", end='')
    if input().lower() == 'y':
        run_command('python models/training/question_bank.py', 'Generating questions')
else:
    run_command('python models/training/question_bank.py', 'Generating questions')

# Step 3: Generate student profiles
print("\n" + "="*80)
print("STEP 3: Generating Student Profiles")
print("="*80)

if Path('data/simulated_users/student_profiles.json').exists():
    print("  Student profiles already exist. Regenerate? (y/n): ", end='')
    if input().lower() == 'y':
        run_command('python models/training/student_simulator.py', 'Generating profiles')
else:
    run_command('python models/training/student_simulator.py', 'Generating profiles')

# Step 4: Generate content library
print("\n" + "="*80)
print("STEP 4: Generating Content Library")
print("="*80)

if Path('data/content_library/content_library.json').exists():
    print("  Content library already exists. Regenerate? (y/n): ", end='')
    if input().lower() == 'y':
        run_command('python models/training/content_generator.py', 'Generating content')
else:
    run_command('python models/training/content_generator.py', 'Generating content')

# Step 5: Initialize database
print("\n" + "="*80)
print("STEP 5: Initializing Database")
print("="*80)

run_command('python database/setup_db.py', 'Setting up database')

# Step 6: Training option
print("\n" + "="*80)
print("STEP 6: Model Training")
print("="*80)

print("\n⚠️  Training models takes 4-6 hours on CPU")
print("\nOptions:")
print("  1. Train models now (recommended for research)")
print("  2. Skip training (use random baseline for demo)")
print("\nChoice (1/2): ", end='')

choice = input()

if choice == '1':
    print("\n🏋️  Starting training...")
    print("This will take several hours. You can stop with Ctrl+C and resume later.")
    input("Press Enter to start training...")
    run_command('python models/training/train_all.py', 'Training models')
else:
    print("\n⏭️  Skipping training (demo mode)")

# Final instructions
print("\n\n" + "="*80)
print("  ✅ SETUP COMPLETE!")
print("="*80)

print("""
🎉 Your Adaptive Learning Platform is ready!

📊 Data Generated:
  • Questions: data/questions/question_bank.json
  • Student Profiles (Simulated): data/simulated_users/student_profiles.json
  • Content: data/content_library/content_library.json
  • Database: database/adaptive_learning.db

📁 User Folders:
  • Simulated Users: data/simulated_users/ (for RL training - 50 profiles)
  • Real Users: data/real_users/ (populated when users register)

🚀 Next Steps:

1. Start Backend API:
   python backend/flask_app.py
   (Runs on http://localhost:5000)

2. Start Frontend (in another terminal):
   streamlit run frontend/streamlit_app.py
   (Opens browser at http://localhost:8501)

3. Register as a new user in the frontend

4. Optional - Run Algorithm Comparison:
   python models/evaluation/compare_algorithms.py

📚 Documentation:
  • README.md - Full documentation
  • INTEGRATION_PLAN.md - Technical details
  • config/config.py - Configuration options

Happy Learning! 🎓
""")

print("="*80)
