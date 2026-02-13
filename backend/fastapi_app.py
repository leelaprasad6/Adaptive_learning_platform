"""
FastAPI Application
Async API endpoints for training, evaluation, and advanced analytics
"""

import sys
from pathlib import Path
from typing import List, Dict, Optional
from datetime import datetime

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn

sys.path.append(str(Path(__file__).parent.parent))

from config.config import FASTAPI_HOST, FASTAPI_PORT, ALLOWED_ORIGINS

# Create FastAPI app
app = FastAPI(
    title="Adaptive Learning Platform API",
    description="Async endpoints for training and analytics",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global training status
training_status = {
    'is_training': False,
    'current_algorithm': None,
    'progress': 0.0,
    'start_time': None,
    'estimated_time_remaining': None
}

# Pydantic models
class TrainingRequest(BaseModel):
    algorithms: List[str] = ['ppo', 'a2c', 'dqn']
    total_timesteps: int = 500000
    n_seeds: int = 3

class EvaluationRequest(BaseModel):
    n_profiles: int = 40
    n_episodes: int = 20

class AnalyticsQuery(BaseModel):
    user_id: str
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    subjects: Optional[List[str]] = None

# Routes
@app.get("/")
async def root():
    """API health check"""
    return {
        "status": "running",
        "service": "Adaptive Learning Platform - FastAPI",
        "version": "1.0.0",
        "timestamp": datetime.now().isoformat()
    }

@app.post("/api/train/start")
async def start_training(request: TrainingRequest, background_tasks: BackgroundTasks):
    """Start model training in background"""
    
    if training_status['is_training']:
        raise HTTPException(status_code=400, detail="Training already in progress")
    
    # Start training in background
    background_tasks.add_task(run_training, request)
    
    training_status['is_training'] = True
    training_status['start_time'] = datetime.now().isoformat()
    
    return {
        "message": "Training started",
        "algorithms": request.algorithms,
        "total_timesteps": request.total_timesteps,
        "n_seeds": request.n_seeds,
        "status": "running"
    }

@app.get("/api/train/status")
async def get_training_status():
    """Get current training status"""
    return training_status

@app.post("/api/train/stop")
async def stop_training():
    """Stop current training"""
    
    if not training_status['is_training']:
        raise HTTPException(status_code=400, detail="No training in progress")
    
    # In production, implement proper training cancellation
    training_status['is_training'] = False
    
    return {
        "message": "Training stop requested",
        "status": "stopped"
    }

@app.post("/api/evaluate/run")
async def run_evaluation(request: EvaluationRequest, background_tasks: BackgroundTasks):
    """Run algorithm comparison"""
    
    background_tasks.add_task(run_comparison, request)
    
    return {
        "message": "Evaluation started",
        "n_profiles": request.n_profiles,
        "n_episodes": request.n_episodes
    }

@app.post("/api/analytics/advanced")
async def get_advanced_analytics(query: AnalyticsQuery):
    """Get advanced analytics for a user"""
    
    # In production, implement actual analytics computation
    return {
        "user_id": query.user_id,
        "total_sessions": 0,
        "mastery_progression": [],
        "topic_strengths": {},
        "topic_weaknesses": {},
        "learning_velocity": 0.0,
        "predicted_mastery_date": None
    }

@app.post("/api/export/report")
async def export_report(user_id: str, format: str = "pdf"):
    """Export user progress report"""
    
    if format not in ['pdf', 'html', 'json', 'csv']:
        raise HTTPException(status_code=400, detail="Invalid format")
    
    # In production, generate actual report
    return {
        "message": "Report generation started",
        "user_id": user_id,
        "format": format,
        "download_url": f"/downloads/report_{user_id}.{format}"
    }

@app.get("/api/subjects")
async def get_subjects():
    """Get all available subjects"""
    from config.config import SUBJECTS
    
    return {
        "subjects": [
            {
                "key": key,
                "name": data['name'],
                "icon": data['icon'],
                "description": data['description'],
                "topic_count": len(data['topics'])
            }
            for key, data in SUBJECTS.items()
        ]
    }

@app.get("/api/topics/{subject_key}")
async def get_topics_for_subject(subject_key: str):
    """Get topics for a specific subject"""
    from config.config import SUBJECTS
    
    if subject_key not in SUBJECTS:
        raise HTTPException(status_code=404, detail="Subject not found")
    
    return {
        "subject": subject_key,
        "topics": SUBJECTS[subject_key]['topics']
    }

# Background task functions
async def run_training(request: TrainingRequest):
    """Background task to run training"""
    try:
        training_status['progress'] = 0.0
        
        # In production, actually run training
        # from models.training.train_all import TrainingPipeline
        # pipeline = TrainingPipeline()
        # pipeline.train_all()
        
        # Simulate training progress
        import asyncio
        for i in range(100):
            await asyncio.sleep(1)
            training_status['progress'] = (i + 1) / 100.0
        
        training_status['is_training'] = False
        training_status['progress'] = 1.0
        
    except Exception as e:
        training_status['is_training'] = False
        training_status['error'] = str(e)

async def run_comparison(request: EvaluationRequest):
    """Background task to run algorithm comparison"""
    try:
        # In production, actually run comparison
        # from models.evaluation.compare_algorithms import AlgorithmComparator
        # comparator = AlgorithmComparator()
        # comparator.run_complete_comparison(request.n_profiles, request.n_episodes)
        
        pass
    except Exception as e:
        print(f"Comparison error: {e}")

if __name__ == '__main__':
    print(f"""
    ╔══════════════════════════════════════════════════════════════════╗
    ║                                                                  ║
    ║          FastAPI Server Starting                                 ║
    ║          Adaptive Learning Platform                              ║
    ║                                                                  ║
    ╚══════════════════════════════════════════════════════════════════╝
    
    🌐 Server: http://{FASTAPI_HOST}:{FASTAPI_PORT}
    📚 Docs: http://{FASTAPI_HOST}:{FASTAPI_PORT}/docs
    📖 ReDoc: http://{FASTAPI_HOST}:{FASTAPI_PORT}/redoc
    """)
    
    uvicorn.run(
        "fastapi_app:app",
        host=FASTAPI_HOST,
        port=FASTAPI_PORT,
        reload=False
    )
