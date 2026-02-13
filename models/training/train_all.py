"""
PRODUCTION TRAINING PIPELINE
Bugs Fixed: #1-10 (All training bugs resolved)
Ready for deployment
"""

import os, sys, json, time, signal, numpy as np
from pathlib import Path
from datetime import datetime

sys.path.append(str(Path(__file__).parent.parent.parent))

from stable_baselines3 import PPO, A2C, DQN
from stable_baselines3.common.vec_env import DummyVecEnv
from stable_baselines3.common.callbacks import EvalCallback, CheckpointCallback, ProgressBarCallback
from stable_baselines3.common.monitor import Monitor

from models.training.environment import AdaptiveQuizEnv
from config.config import (TOTAL_TIMESTEPS, N_PARALLEL_ENVS, EVAL_FREQ, N_EVAL_EPISODES, SAVE_FREQ, N_TRAINING_SEEDS)


class ProductionPipeline:
    def __init__(self):
        self.question_bank = None
        self.student_profiles = None
        self.results = {}
        self.current_model = None
        self.interrupted = False
        
        # BUG FIX #10: Graceful shutdown
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
        self._create_directories()
    
    def _signal_handler(self, signum, frame):
        print("\n\n⚠️  Saving progress before exit...")
        self.interrupted = True
        if self.current_model:
            try:
                path = 'models/trained_models/interrupted'
                Path(path).mkdir(parents=True, exist_ok=True)
                self.current_model.save(f'{path}/model')
                print(f"✅ Saved to {path}")
            except: pass
        sys.exit(0)
    
    def _create_directories(self):
        for d in ['models/trained_models/ppo', 'models/trained_models/a2c', 'models/trained_models/dqn', 
                  'models/evaluation', 'logs/training/ppo', 'logs/training/a2c', 'logs/training/dqn']:
            Path(d).mkdir(parents=True, exist_ok=True)
    
    def load_data(self):
        # BUG FIX #7: Error handling + validation
        print("\n" + "="*80)
        print("  LOADING DATA WITH VALIDATION")
        print("="*80)
        
        # Questions
        qfile = 'data/questions/question_bank.json'
        print(f"\n📚 Loading {qfile}...")
        if not Path(qfile).exists():
            print("❌ Not found! Run: python models/training/question_bank.py")
            sys.exit(1)
        
        try:
            with open(qfile, 'r') as f:
                self.question_bank = json.load(f)
            if not isinstance(self.question_bank, list) or len(self.question_bank) == 0:
                raise ValueError("Invalid question bank")
            print(f"✅ Loaded {len(self.question_bank):,} questions")
        except Exception as e:
            print(f"❌ Error: {e}")
            sys.exit(1)
        
        # Profiles
        pfile = 'data/simulated_users/student_profiles.json'
        print(f"\n👥 Loading {pfile}...")
        if not Path(pfile).exists():
            print("❌ Not found! Run: python models/training/student_simulator.py")
            sys.exit(1)
        
        try:
            with open(pfile, 'r') as f:
                self.student_profiles = json.load(f)
            if not isinstance(self.student_profiles, list) or len(self.student_profiles) == 0:
                raise ValueError("Invalid profiles")
            print(f"✅ Loaded {len(self.student_profiles)} profiles")
        except Exception as e:
            print(f"❌ Error: {e}")
            sys.exit(1)
    
    def make_env(self, rank, seed=0):
        def _init():
            profile = self.student_profiles[rank % len(self.student_profiles)]
            env = AdaptiveQuizEnv(self.question_bank, profile)
            env = Monitor(env, f"logs/training/env_{rank}")
            env.reset(seed=seed + rank)
            return env
        return _init
    
    def train_ppo(self, seed=0):
        print("\n" + "="*80)
        print(f"  PPO TRAINING (Seed {seed}) - PRODUCTION")
        print("="*80)
        
        start = time.time()
        
        # BUG FIX #1: No VecNormalize
        vec_env = DummyVecEnv([self.make_env(i, seed) for i in range(N_PARALLEL_ENVS)])
        eval_env = DummyVecEnv([self.make_env(0, seed+1000)])
        
        # BUG FIX #9: Minimal checkpoints
        callbacks = [
            EvalCallback(eval_env, best_model_save_path=f'models/trained_models/ppo/seed_{seed}',
                        log_path='logs/training/ppo', eval_freq=EVAL_FREQ, n_eval_episodes=N_EVAL_EPISODES,
                        deterministic=True, verbose=0),
            CheckpointCallback(save_freq=max(SAVE_FREQ, TOTAL_TIMESTEPS), 
                             save_path=f'models/trained_models/ppo/seed_{seed}', 
                             name_prefix=f'ppo_{seed}', verbose=0),
            ProgressBarCallback()
        ]
        
        # BUG FIX #6: Correct net_arch
        config = {
            'learning_rate': 3e-4, 'n_steps': 512, 'batch_size': 32, 'n_epochs': 10,
            'gamma': 0.99, 'gae_lambda': 0.95, 'clip_range': 0.2, 'ent_coef': 0.01,
            'vf_coef': 0.5, 'max_grad_norm': 0.5,
            'policy_kwargs': dict(net_arch=dict(pi=[128,128], vf=[128,128])),  # FIXED
            'verbose': 1
        }
        
        model = PPO('MlpPolicy', vec_env, **config)
        self.current_model = model
        
        # BUG FIX #2: No manual RMS sync (removed)
        
        print(f"\n🏋️  Training {TOTAL_TIMESTEPS:,} steps... (Ctrl+C to save & exit)")
        try:
            model.learn(TOTAL_TIMESTEPS, callback=callbacks, progress_bar=True)
        except KeyboardInterrupt:
            print("\n⚠️  Interrupted")
        
        if not self.interrupted:
            path = f'models/trained_models/ppo/seed_{seed}/final'
            model.save(path)
            print(f"\n💾 Saved: {path}")
        
        elapsed = time.time() - start
        print(f"\n✅ Done in {elapsed/60:.1f} min")
        
        vec_env.close()
        eval_env.close()
        self.current_model = None
        
        return {'time': elapsed, 'path': f'models/trained_models/ppo/seed_{seed}/final', 'seed': seed}
    
    def train_a2c(self, seed=0):
        print("\n" + "="*80)
        print(f"  A2C TRAINING (Seed {seed}) - PRODUCTION")
        print("="*80)
        
        start = time.time()
        vec_env = DummyVecEnv([self.make_env(i, seed) for i in range(N_PARALLEL_ENVS)])
        eval_env = DummyVecEnv([self.make_env(0, seed+1000)])
        
        callbacks = [
            EvalCallback(eval_env, best_model_save_path=f'models/trained_models/a2c/seed_{seed}',
                        log_path='logs/training/a2c', eval_freq=EVAL_FREQ, n_eval_episodes=N_EVAL_EPISODES,
                        deterministic=True, verbose=0),
            CheckpointCallback(save_freq=max(SAVE_FREQ, TOTAL_TIMESTEPS),
                             save_path=f'models/trained_models/a2c/seed_{seed}',
                             name_prefix=f'a2c_{seed}', verbose=0),
            ProgressBarCallback()
        ]
        
        config = {
            'learning_rate': 7e-4, 'n_steps': 5, 'gamma': 0.99, 'ent_coef': 0.01,
            'vf_coef': 0.5, 'max_grad_norm': 0.5,
            'policy_kwargs': dict(net_arch=dict(pi=[128,128], vf=[128,128])),
            'verbose': 1
        }
        
        model = A2C('MlpPolicy', vec_env, **config)
        self.current_model = model
        
        print(f"\n🏋️  Training {TOTAL_TIMESTEPS:,} steps...")
        try:
            model.learn(TOTAL_TIMESTEPS, callback=callbacks, progress_bar=True)
        except KeyboardInterrupt:
            print("\n⚠️  Interrupted")
        
        if not self.interrupted:
            path = f'models/trained_models/a2c/seed_{seed}/final'
            model.save(path)
        
        elapsed = time.time() - start
        print(f"\n✅ Done in {elapsed/60:.1f} min")
        
        vec_env.close()
        eval_env.close()
        self.current_model = None
        
        return {'time': elapsed, 'path': f'models/trained_models/a2c/seed_{seed}/final', 'seed': seed}
    
    def train_dqn(self, seed=0):
        # BUG FIX #8: DQN uses single env (no vectorization)
        print("\n" + "="*80)
        print(f"  DQN TRAINING (Seed {seed}) - PRODUCTION")
        print("="*80)
        
        start = time.time()
        env = self.make_env(0, seed)()  # Single env
        
        callbacks = [
            EvalCallback(env, best_model_save_path=f'models/trained_models/dqn/seed_{seed}',
                        log_path='logs/training/dqn', eval_freq=EVAL_FREQ, n_eval_episodes=N_EVAL_EPISODES,
                        deterministic=True, verbose=0),
            CheckpointCallback(save_freq=max(SAVE_FREQ, TOTAL_TIMESTEPS),
                             save_path=f'models/trained_models/dqn/seed_{seed}',
                             name_prefix=f'dqn_{seed}', verbose=0),
            ProgressBarCallback()
        ]
        
        config = {
            'learning_rate': 1e-4, 'buffer_size': 10000, 'learning_starts': 1000,
            'batch_size': 32, 'tau': 1.0, 'gamma': 0.99, 'train_freq': 4,
            'gradient_steps': 1, 'target_update_interval': 500,
            'exploration_fraction': 0.1, 'exploration_initial_eps': 1.0,
            'exploration_final_eps': 0.05,
            'policy_kwargs': dict(net_arch=[128,128]),
            'verbose': 1
        }
        
        model = DQN('MlpPolicy', env, **config)
        self.current_model = model
        
        print(f"\n🏋️  Training {TOTAL_TIMESTEPS:,} steps...")
        try:
            model.learn(TOTAL_TIMESTEPS, callback=callbacks, progress_bar=True)
        except KeyboardInterrupt:
            print("\n⚠️  Interrupted")
        
        if not self.interrupted:
            path = f'models/trained_models/dqn/seed_{seed}/final'
            model.save(path)
        
        elapsed = time.time() - start
        print(f"\n✅ Done in {elapsed/60:.1f} min")
        
        self.current_model = None
        return {'time': elapsed, 'path': f'models/trained_models/dqn/seed_{seed}/final', 'seed': seed}
    
    def train_all(self):
        print("\n" + "🎯"*40)
        print("  PRODUCTION PIPELINE - ALL BUGS FIXED")
        print("🎯"*40)
        
        self.load_data()
        
        for seed in range(N_TRAINING_SEEDS):
            if self.interrupted: break
            
            print(f"\n{'='*80}\n  ROUND {seed+1}/{N_TRAINING_SEEDS}\n{'='*80}")
            
            self.results.setdefault('ppo', []).append(self.train_ppo(seed))
            if self.interrupted: break
            
            self.results.setdefault('a2c', []).append(self.train_a2c(seed))
            if self.interrupted: break
            
            self.results.setdefault('dqn', []).append(self.train_dqn(seed))
        
        # Save results
        try:
            with open('models/evaluation/training_results.json', 'w') as f:
                json.dump(self.results, f, indent=2)
            print("\n💾 Results saved")
        except: pass
        
        print("\n" + "="*80)
        print("  TRAINING COMPLETE")
        print("="*80)
        for algo in ['ppo', 'a2c', 'dqn']:
            if algo in self.results:
                avg = np.mean([r['time'] for r in self.results[algo]])/60
                print(f"{algo.upper()}: {len(self.results[algo])} runs, avg {avg:.1f} min")
        print("="*80 + "\n")


def main():
    ProductionPipeline().train_all()

if __name__ == '__main__':
    main()