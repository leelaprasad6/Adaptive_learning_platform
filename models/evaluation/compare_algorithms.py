"""
Algorithm Comparison Module - FIXED
Comprehensive comparison of PPO, A2C, and DQN on all student profiles
"""

import os
import sys
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
from scipy import stats

# FIX: Add project root to Python path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from stable_baselines3 import PPO, A2C, DQN
from models.training.environment import AdaptiveQuizEnv


class AlgorithmComparator:
    """Compare trained RL algorithms"""
    
    def __init__(self):
        self.algorithms = {}
        self.question_bank = None
        self.student_profiles = None
        self.results = {
            'ppo': [],
            'a2c': [],
            'dqn': []
        }
        
        # Create output directory
        Path('models/evaluation/plots').mkdir(parents=True, exist_ok=True)
    
    def load_data(self):
        """Load question bank and student profiles"""
        print("\n" + "="*80)
        print("  LOADING DATA")
        print("="*80)
        
        # Questions
        with open('data/questions/question_bank.json', 'r') as f:
            self.question_bank = json.load(f)
        print(f"✅ Loaded {len(self.question_bank):,} questions")
        
        # Profiles
        with open('data/simulated_users/student_profiles.json', 'r') as f:
            self.student_profiles = json.load(f)
        print(f"✅ Loaded {len(self.student_profiles)} student profiles")
    
    def load_models(self):
        """Load trained models"""
        print("\n" + "="*80)
        print("  LOADING TRAINED MODELS")
        print("="*80)
        
        algorithms = {
            'ppo': 'models/trained_models/ppo/seed_0/final.zip',
            'a2c': 'models/trained_models/a2c/seed_0/final.zip',
            'dqn': 'models/trained_models/dqn/seed_0/final.zip'
        }
        
        for algo_name, model_path in algorithms.items():
            if not Path(model_path).exists():
                print(f"⚠️  {algo_name.upper()} model not found at {model_path}")
                print(f"   Skipping {algo_name.upper()}...")
                continue
            
            try:
                if algo_name == 'ppo':
                    model = PPO.load(model_path)
                elif algo_name == 'a2c':
                    model = A2C.load(model_path)
                elif algo_name == 'dqn':
                    model = DQN.load(model_path)
                
                self.algorithms[algo_name] = model
                print(f"✅ Loaded {algo_name.upper()} model")
                
            except Exception as e:
                print(f"❌ Error loading {algo_name.upper()}: {e}")
    
    def evaluate_algorithm(self, algo_name, model, n_episodes=50):
        """Evaluate one algorithm on all student profiles"""
        print(f"\n{'='*80}")
        print(f"  EVALUATING {algo_name.upper()}")
        print(f"{'='*80}")
        
        all_rewards = []
        all_learning_gains = []
        all_accuracies = []
        all_engagements = []
        
        # Test on each student profile
        for i, profile in enumerate(self.student_profiles):
            env = AdaptiveQuizEnv(self.question_bank, profile)
            
            episode_rewards = []
            episode_gains = []
            episode_accuracies = []
            episode_engagements = []
            
            for episode in range(n_episodes):
                obs, _ = env.reset()
                done = False
                episode_reward = 0
                episode_gain = 0
                correct = 0
                total = 0
                
                while not done:
                    action, _ = model.predict(obs, deterministic=True)
                    obs, reward, terminated, truncated, info = env.step(action)
                    done = terminated or truncated
                    
                    episode_reward += reward
                    episode_gain += info.get('learning_gain', 0)
                    
                    if info.get('is_correct'):
                        correct += 1
                    total += 1
                
                episode_rewards.append(episode_reward)
                episode_gains.append(episode_gain)
                episode_accuracies.append(correct / total if total > 0 else 0)
                episode_engagements.append(info.get('engagement', 0))
            
            # Average across episodes for this profile
            all_rewards.append(np.mean(episode_rewards))
            all_learning_gains.append(np.mean(episode_gains))
            all_accuracies.append(np.mean(episode_accuracies))
            all_engagements.append(np.mean(episode_engagements))
            
            if (i + 1) % 10 == 0:
                print(f"  Evaluated {i+1}/{len(self.student_profiles)} profiles...", end='\r')
        
        print(f"\n✅ Completed evaluation of {algo_name.upper()}")
        
        results = {
            'rewards': all_rewards,
            'learning_gains': all_learning_gains,
            'accuracies': all_accuracies,
            'engagements': all_engagements
        }
        
        self.results[algo_name] = results
        return results
    
    def compare_all(self):
        """Compare all algorithms"""
        print("\n" + "="*80)
        print("  COMPARING ALGORITHMS")
        print("="*80)
        
        for algo_name, model in self.algorithms.items():
            self.evaluate_algorithm(algo_name, model, n_episodes=10)
        
        self.print_statistics()
        self.plot_comparisons()
    
    def print_statistics(self):
        """Print statistical comparison"""
        print("\n" + "="*80)
        print("  STATISTICAL RESULTS")
        print("="*80 + "\n")
        
        # Summary statistics
        for algo_name in self.algorithms.keys():
            results = self.results[algo_name]
            
            print(f"{algo_name.upper()}:")
            print(f"  Mean Reward: {np.mean(results['rewards']):.2f} ± {np.std(results['rewards']):.2f}")
            print(f"  Mean Learning Gain: {np.mean(results['learning_gains']):.4f}")
            print(f"  Mean Accuracy: {np.mean(results['accuracies'])*100:.1f}%")
            print(f"  Mean Engagement: {np.mean(results['engagements']):.3f}")
            print()
        
        # Statistical tests
        if len(self.algorithms) >= 2:
            print("\n" + "-"*80)
            print("  STATISTICAL SIGNIFICANCE TESTS")
            print("-"*80 + "\n")
            
            algos = list(self.algorithms.keys())
            
            for i in range(len(algos)):
                for j in range(i+1, len(algos)):
                    algo1, algo2 = algos[i], algos[j]
                    
                    rewards1 = self.results[algo1]['rewards']
                    rewards2 = self.results[algo2]['rewards']
                    
                    t_stat, p_value = stats.ttest_ind(rewards1, rewards2)
                    
                    print(f"{algo1.upper()} vs {algo2.upper()}:")
                    print(f"  t-statistic: {t_stat:.3f}")
                    print(f"  p-value: {p_value:.4f}")
                    
                    if p_value < 0.05:
                        better = algo1 if np.mean(rewards1) > np.mean(rewards2) else algo2
                        print(f"  ✅ {better.upper()} is significantly better (p < 0.05)")
                    else:
                        print(f"  ⚠️  No significant difference")
                    print()
    
    def plot_comparisons(self):
        """Create comparison plots"""
        print("\n" + "="*80)
        print("  CREATING PLOTS")
        print("="*80)
        
        metrics = ['rewards', 'learning_gains', 'accuracies', 'engagements']
        titles = ['Rewards', 'Learning Gains', 'Accuracy', 'Engagement']
        
        fig, axes = plt.subplots(2, 2, figsize=(15, 12))
        axes = axes.flatten()
        
        for idx, (metric, title) in enumerate(zip(metrics, titles)):
            ax = axes[idx]
            
            # Prepare data for boxplot
            data_to_plot = []
            labels = []
            
            for algo_name in self.algorithms.keys():
                data_to_plot.append(self.results[algo_name][metric])
                labels.append(algo_name.upper())
            
            # Create boxplot
            bp = ax.boxplot(data_to_plot, labels=labels, patch_artist=True)
            
            # Color boxes
            colors = ['#3498db', '#e74c3c', '#2ecc71']
            for patch, color in zip(bp['boxes'], colors[:len(labels)]):
                patch.set_facecolor(color)
                patch.set_alpha(0.7)
            
            ax.set_title(f'{title} Comparison', fontsize=14, fontweight='bold')
            ax.set_ylabel(title, fontsize=12)
            ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        plot_path = 'models/evaluation/plots/algorithm_comparison.png'
        plt.savefig(plot_path, dpi=300, bbox_inches='tight')
        print(f"✅ Saved plot: {plot_path}")
        
        plt.close()
    
    def save_results(self):
        """Save comparison results"""
        output = {
            'summary': {},
            'detailed': self.results
        }
        
        for algo_name in self.algorithms.keys():
            results = self.results[algo_name]
            output['summary'][algo_name] = {
                'mean_reward': float(np.mean(results['rewards'])),
                'std_reward': float(np.std(results['rewards'])),
                'mean_learning_gain': float(np.mean(results['learning_gains'])),
                'mean_accuracy': float(np.mean(results['accuracies'])),
                'mean_engagement': float(np.mean(results['engagements']))
            }
        
        output_file = 'models/evaluation/comparison_results.json'
        with open(output_file, 'w') as f:
            json.dump(output, f, indent=2)
        
        print(f"\n✅ Results saved to {output_file}")


def main():
    """Main execution"""
    comparator = AlgorithmComparator()
    
    try:
        comparator.load_data()
        comparator.load_models()
        
        if not comparator.algorithms:
            print("\n❌ No trained models found!")
            print("   Run: python models/training/train_all.py")
            return
        
        comparator.compare_all()
        comparator.save_results()
        
        print("\n" + "="*80)
        print("  COMPARISON COMPLETE")
        print("="*80)
        print("\nResults saved to:")
        print("  - models/evaluation/comparison_results.json")
        print("  - models/evaluation/plots/algorithm_comparison.png")
        print()
        
    except FileNotFoundError as e:
        print(f"\n❌ File not found: {e}")
        print("   Make sure you've generated all data files and trained models")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    main()