"""
Enhanced Student Profile Generator
Generates diverse student learning profiles across all 10 subjects
Simulates realistic learning patterns, subject affinities, and cognitive traits
"""

import sys
import json
import numpy as np
from pathlib import Path
from typing import List, Dict, Tuple

# Add parent to path
sys.path.append(str(Path(__file__).parent.parent.parent))

from config.config import (
    SUBJECTS, TOTAL_TOPICS, N_STUDENT_PROFILES,
    LEARNING_SPEED_MIN, LEARNING_SPEED_MAX,
    START_LEVEL_MIN, START_LEVEL_MAX,
    CONSISTENCY_MIN, CONSISTENCY_MAX,
    ENGAGEMENT_MIN, ENGAGEMENT_MAX,
    DIFFICULTY_PREF_MIN, DIFFICULTY_PREF_MAX,
    MASTERY_DECAY_MIN, MASTERY_DECAY_MAX,
    FATIGUE_RATE_MIN, FATIGUE_RATE_MAX,
    get_all_topics, get_topics_for_subject
)


class EnhancedStudentProfileGenerator:
    """
    Generates realistic student profiles with:
    - Subject-specific aptitudes (stronger in some subjects)
    - Topic-level proficiencies within subjects
    - Learning style preferences (visual, auditory, kinesthetic, reading/writing)
    - Cognitive traits (working memory, attention span, processing speed)
    - Temporal patterns (time-of-day performance variations)
    - Forgetting curves with individual decay rates
    - Motivation and self-regulation characteristics
    """
    
    def __init__(self, seed=42):
        np.random.seed(seed)
        self.profiles = []
        self.all_topics = get_all_topics()
        
    def generate_profiles(self, n_profiles=N_STUDENT_PROFILES) -> List[Dict]:
        """Generate diverse student profiles"""
        
        print(f"\n{'='*80}")
        print(f"  GENERATING {n_profiles} DIVERSE STUDENT PROFILES")
        print(f"{'='*80}\n")
        
        # Generate systematic combinations for diversity
        learning_speeds = np.linspace(LEARNING_SPEED_MIN, LEARNING_SPEED_MAX, 8)
        start_levels = np.linspace(START_LEVEL_MIN, START_LEVEL_MAX, 5)
        
        profile_id = 0
        
        # Generate systematic profiles (covering parameter space)
        for learning_speed in learning_speeds:
            for start_level in start_levels:
                if profile_id >= n_profiles:
                    break
                
                profile = self._create_systematic_profile(
                    profile_id, learning_speed, start_level
                )
                self.profiles.append(profile)
                profile_id += 1
                
                if profile_id % 10 == 0:
                    print(f"  Generated {profile_id}/{n_profiles} profiles...", end='\r')
        
        # Fill remaining with random profiles for more diversity
        while len(self.profiles) < n_profiles:
            profile = self._create_random_profile(profile_id)
            self.profiles.append(profile)
            profile_id += 1
            
            if profile_id % 10 == 0:
                print(f"  Generated {profile_id}/{n_profiles} profiles...", end='\r')
        
        print(f"  ✅ Generated {len(self.profiles)}/{n_profiles} profiles          ")
        return self.profiles
    
    def _create_systematic_profile(self, profile_id: int, 
                                   learning_speed: float, 
                                   start_level: float) -> Dict:
        """Create a profile with systematic parameter variation"""
        
        # Randomize other parameters
        consistency = np.random.uniform(CONSISTENCY_MIN, CONSISTENCY_MAX)
        engagement = np.random.uniform(ENGAGEMENT_MIN, ENGAGEMENT_MAX)
        difficulty_pref = np.random.uniform(DIFFICULTY_PREF_MIN, DIFFICULTY_PREF_MAX)
        
        return self._create_profile(
            profile_id, learning_speed, start_level,
            consistency, engagement, difficulty_pref
        )
    
    def _create_random_profile(self, profile_id: int) -> Dict:
        """Create a completely random profile"""
        
        return self._create_profile(
            profile_id,
            learning_speed=np.random.uniform(LEARNING_SPEED_MIN, LEARNING_SPEED_MAX),
            start_level=np.random.uniform(START_LEVEL_MIN, START_LEVEL_MAX),
            consistency=np.random.uniform(CONSISTENCY_MIN, CONSISTENCY_MAX),
            engagement=np.random.uniform(ENGAGEMENT_MIN, ENGAGEMENT_MAX),
            difficulty_pref=np.random.uniform(DIFFICULTY_PREF_MIN, DIFFICULTY_PREF_MAX)
        )
    
    def _create_profile(self, profile_id: int, learning_speed: float,
                       start_level: float, consistency: float,
                       engagement: float, difficulty_pref: float) -> Dict:
        """Create a complete student profile with all attributes"""
        
        # === SUBJECT APTITUDES ===
        # Students have varying strengths across subjects
        subject_aptitudes = self._generate_subject_aptitudes(start_level)
        
        # === TOPIC PROFICIENCIES ===
        # Within each subject, students have topic-specific proficiencies
        topic_aptitudes = self._generate_topic_aptitudes(subject_aptitudes)
        
        # === LEARNING STYLE ===
        # VARK model: Visual, Auditory, Reading/Writing, Kinesthetic
        learning_style = self._generate_learning_style()
        
        # === COGNITIVE TRAITS ===
        cognitive_traits = {
            'working_memory': np.random.uniform(0.4, 1.0),  # Affects complex problem solving
            'attention_span': np.random.uniform(0.3, 1.0),  # Affects session length tolerance
            'processing_speed': np.random.uniform(0.5, 1.2),  # Affects time taken per question
            'pattern_recognition': np.random.uniform(0.4, 1.0),  # Helps with similar questions
        }
        
        # === TEMPORAL PATTERNS ===
        # Performance varies by time of day
        temporal_pattern = self._generate_temporal_pattern()
        
        # === FORGETTING CHARACTERISTICS ===
        mastery_decay_rate = np.random.uniform(MASTERY_DECAY_MIN, MASTERY_DECAY_MAX)
        forgetting_curve_steepness = np.random.uniform(0.5, 2.0)
        
        # === MOTIVATION & SELF-REGULATION ===
        motivation = np.random.uniform(0.3, 1.0)
        self_regulation = np.random.uniform(0.2, 0.95)
        growth_mindset = np.random.uniform(0.3, 1.0)
        
        # === FATIGUE CHARACTERISTICS ===
        fatigue_rate = np.random.uniform(FATIGUE_RATE_MIN, FATIGUE_RATE_MAX)
        recovery_rate = np.random.uniform(0.05, 0.15)
        
        # === SESSION PREFERENCES ===
        optimal_session_length = int(15 + (engagement * 15) + (cognitive_traits['attention_span'] * 10))
        preferred_difficulty_offset = (difficulty_pref - 0.7) * 0.2
        
        # === RESPONSE CHARACTERISTICS ===
        response_patterns = {
            'impulsivity': np.random.uniform(0.1, 0.9),  # Higher = faster but less accurate
            'perfectionism': np.random.uniform(0.1, 0.9),  # Higher = slower but more accurate
            'risk_taking': difficulty_pref,  # Willingness to try harder questions
            'guess_when_unsure': np.random.uniform(0.2, 0.8),  # Probability of guessing
        }
        
        # === GENERATE DESCRIPTIVE NAME ===
        profile_name = self._generate_profile_name(
            learning_speed, start_level, consistency, 
            engagement, difficulty_pref, subject_aptitudes
        )
        
        # === COMPILE COMPLETE PROFILE ===
        profile = {
            # Identification
            'id': profile_id,
            'name': profile_name,
            
            # Core learning parameters
            'learning_speed': float(learning_speed),
            'start_level': float(start_level),
            'consistency': float(consistency),
            'engagement': float(engagement),
            'difficulty_preference': float(difficulty_pref),
            
            # Aptitudes (subject and topic level)
            'subject_aptitudes': subject_aptitudes,
            'topic_aptitudes': topic_aptitudes,
            
            # Learning style (VARK)
            'learning_style': learning_style,
            
            # Cognitive traits
            'cognitive_traits': cognitive_traits,
            
            # Temporal patterns
            'temporal_pattern': temporal_pattern,
            
            # Forgetting characteristics
            'mastery_decay_rate': float(mastery_decay_rate),
            'forgetting_curve_steepness': float(forgetting_curve_steepness),
            
            # Motivation and regulation
            'motivation': float(motivation),
            'self_regulation': float(self_regulation),
            'growth_mindset': float(growth_mindset),
            
            # Fatigue
            'fatigue_rate': float(fatigue_rate),
            'recovery_rate': float(recovery_rate),
            
            # Session preferences
            'optimal_session_length': optimal_session_length,
            'preferred_difficulty_offset': float(preferred_difficulty_offset),
            
            # Response patterns
            'response_patterns': response_patterns,
            
            # Metadata
            'profile_type': self._classify_learner_type(
                learning_speed, consistency, engagement, subject_aptitudes
            )
        }
        
        return profile
    
    def _generate_subject_aptitudes(self, base_level: float) -> Dict[str, float]:
        """Generate subject-specific aptitudes"""
        
        subject_aptitudes = {}
        
        # Some students are well-rounded, others have spiky profiles
        spikiness = np.random.uniform(0.1, 0.4)  # How much subjects vary
        
        for subject_key in SUBJECTS.keys():
            # Each subject gets a variation around base level
            aptitude = np.clip(
                base_level + np.random.normal(0, spikiness),
                0.05, 0.95
            )
            subject_aptitudes[subject_key] = float(aptitude)
        
        return subject_aptitudes
    
    def _generate_topic_aptitudes(self, subject_aptitudes: Dict[str, float]) -> List[float]:
        """Generate topic-level proficiencies based on subject aptitudes"""
        
        topic_aptitudes = []
        
        for subject_key, subject_data in SUBJECTS.items():
            subject_base = subject_aptitudes[subject_key]
            topic_variation = 0.15  # Variation within subject
            
            for topic in subject_data['topics']:
                # Topics vary around subject base aptitude
                topic_aptitude = np.clip(
                    subject_base + np.random.normal(0, topic_variation),
                    0.05, 0.95
                )
                topic_aptitudes.append(float(topic_aptitude))
        
        return topic_aptitudes
    
    def _generate_learning_style(self) -> Dict[str, float]:
        """Generate VARK learning style preferences (sum to 1.0)"""
        
        # Generate random preferences
        raw = np.random.dirichlet([1, 1, 1, 1])
        
        return {
            'visual': float(raw[0]),      # Learns from diagrams, charts, images
            'auditory': float(raw[1]),    # Learns from lectures, discussions
            'reading_writing': float(raw[2]),  # Learns from text, notes
            'kinesthetic': float(raw[3])  # Learns by doing, practice
        }
    
    def _generate_temporal_pattern(self) -> Dict[str, float]:
        """Generate time-of-day performance patterns"""
        
        # Some people are morning larks, some are night owls
        peak_hour = np.random.choice(['morning', 'afternoon', 'evening', 'night'])
        
        patterns = {
            'morning': {'morning': 1.0, 'afternoon': 0.8, 'evening': 0.6, 'night': 0.4},
            'afternoon': {'morning': 0.7, 'afternoon': 1.0, 'evening': 0.9, 'night': 0.5},
            'evening': {'morning': 0.6, 'afternoon': 0.9, 'evening': 1.0, 'night': 0.8},
            'night': {'morning': 0.5, 'afternoon': 0.7, 'evening': 0.9, 'night': 1.0}
        }
        
        return {
            'peak_time': peak_hour,
            'performance_by_time': patterns[peak_hour]
        }
    
    def _classify_learner_type(self, learning_speed: float, consistency: float,
                               engagement: float, subject_aptitudes: Dict) -> str:
        """Classify learner into archetypal categories"""
        
        # Calculate average aptitude
        avg_aptitude = np.mean(list(subject_aptitudes.values()))
        
        # Determine type
        if learning_speed > 1.0 and consistency > 0.7 and avg_aptitude > 0.6:
            return "High Achiever"
        elif learning_speed > 0.8 and engagement > 0.8:
            return "Fast Learner"
        elif consistency > 0.8 and engagement > 0.7:
            return "Steady Worker"
        elif learning_speed < 0.5 and avg_aptitude < 0.4:
            return "Struggling Learner"
        elif consistency < 0.4:
            return "Inconsistent Performer"
        elif engagement < 0.5:
            return "Low Engagement"
        else:
            return "Average Learner"
    
    def _generate_profile_name(self, learning_speed: float, start_level: float,
                              consistency: float, engagement: float,
                              difficulty_pref: float, 
                              subject_aptitudes: Dict) -> str:
        """Generate descriptive profile name"""
        
        # Learning speed
        if learning_speed < 0.5:
            speed_desc = "Slow"
        elif learning_speed < 0.8:
            speed_desc = "Moderate"
        elif learning_speed < 1.1:
            speed_desc = "Fast"
        else:
            speed_desc = "VeryFast"
        
        # Starting level
        if start_level < 0.25:
            level_desc = "Beginner"
        elif start_level < 0.5:
            level_desc = "Intermediate"
        else:
            level_desc = "Advanced"
        
        # Consistency
        if consistency < 0.4:
            cons_desc = "Inconsistent"
        elif consistency < 0.7:
            cons_desc = "Moderate"
        else:
            cons_desc = "Consistent"
        
        # Engagement
        if engagement < 0.5:
            eng_desc = "LowEng"
        elif engagement < 0.75:
            eng_desc = "ModEng"
        else:
            eng_desc = "HighEng"
        
        # Subject strength (strongest subject)
        strongest_subject = max(subject_aptitudes.items(), key=lambda x: x[1])[0]
        subject_abbrev = strongest_subject[:4].capitalize()
        
        return f"{speed_desc}_{level_desc}_{cons_desc}_{eng_desc}_{subject_abbrev}"
    
    def save_to_json(self, filename='data/simulated_users/student_profiles.json'):
        """Save profiles to JSON file"""
        
        filepath = Path(filename)
        filepath.parent.mkdir(parents=True, exist_ok=True)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(self.profiles, f, indent=2, ensure_ascii=False)
        
        print(f"\n✅ Saved {len(self.profiles)} student profiles to {filename}")
    
    def get_statistics(self) -> Dict:
        """Generate statistics about the profile collection"""
        
        if not self.profiles:
            return {}
        
        stats = {
            'total_profiles': len(self.profiles),
            'learning_speed': self._calc_stats([p['learning_speed'] for p in self.profiles]),
            'start_level': self._calc_stats([p['start_level'] for p in self.profiles]),
            'consistency': self._calc_stats([p['consistency'] for p in self.profiles]),
            'engagement': self._calc_stats([p['engagement'] for p in self.profiles]),
            'difficulty_preference': self._calc_stats([p['difficulty_preference'] for p in self.profiles]),
            'learner_types': self._count_learner_types()
        }
        
        return stats
    
    def _calc_stats(self, values: List[float]) -> Dict:
        """Calculate mean, min, max for a list of values"""
        return {
            'mean': float(np.mean(values)),
            'std': float(np.std(values)),
            'min': float(np.min(values)),
            'max': float(np.max(values))
        }
    
    def _count_learner_types(self) -> Dict:
        """Count distribution of learner types"""
        types = {}
        for profile in self.profiles:
            learner_type = profile['profile_type']
            types[learner_type] = types.get(learner_type, 0) + 1
        return types
    
    def print_statistics(self):
        """Print comprehensive statistics"""
        
        stats = self.get_statistics()
        
        print(f"\n{'='*80}")
        print("  STUDENT PROFILE STATISTICS")
        print(f"{'='*80}\n")
        
        print(f"📊 Total Profiles: {stats['total_profiles']}\n")
        
        print("Core Parameters:")
        print(f"  Learning Speed:  {stats['learning_speed']['mean']:.3f} ± {stats['learning_speed']['std']:.3f} "
              f"[{stats['learning_speed']['min']:.3f} - {stats['learning_speed']['max']:.3f}]")
        print(f"  Start Level:     {stats['start_level']['mean']:.3f} ± {stats['start_level']['std']:.3f} "
              f"[{stats['start_level']['min']:.3f} - {stats['start_level']['max']:.3f}]")
        print(f"  Consistency:     {stats['consistency']['mean']:.3f} ± {stats['consistency']['std']:.3f} "
              f"[{stats['consistency']['min']:.3f} - {stats['consistency']['max']:.3f}]")
        print(f"  Engagement:      {stats['engagement']['mean']:.3f} ± {stats['engagement']['std']:.3f} "
              f"[{stats['engagement']['min']:.3f} - {stats['engagement']['max']:.3f}]")
        
        print(f"\nLearner Type Distribution:")
        for learner_type, count in sorted(stats['learner_types'].items(), 
                                         key=lambda x: x[1], reverse=True):
            percentage = (count / stats['total_profiles']) * 100
            print(f"  {learner_type:.<25} {count:>3} ({percentage:>5.1f}%)")
        
        print(f"\n{'='*80}\n")
    
    def print_sample_profiles(self, n=3):
        """Print sample profiles in detail"""
        
        print(f"\n{'='*80}")
        print(f"  SAMPLE STUDENT PROFILES (showing {n})")
        print(f"{'='*80}\n")
        
        for i, profile in enumerate(self.profiles[:n]):
            print(f"Profile {profile['id']}: {profile['name']}")
            print(f"  Type: {profile['profile_type']}")
            print(f"  Learning Speed: {profile['learning_speed']:.2f}")
            print(f"  Start Level: {profile['start_level']:.2f}")
            print(f"  Consistency: {profile['consistency']:.2f}")
            print(f"  Engagement: {profile['engagement']:.2f}")
            print(f"  Optimal Session: {profile['optimal_session_length']} questions")
            
            print(f"  Subject Aptitudes (top 3):")
            top_subjects = sorted(profile['subject_aptitudes'].items(), 
                                key=lambda x: x[1], reverse=True)[:3]
            for subject, aptitude in top_subjects:
                print(f"    • {SUBJECTS[subject]['name']}: {aptitude:.2f}")
            
            print(f"  Learning Style:")
            for style, value in profile['learning_style'].items():
                if value > 0.25:  # Show dominant styles
                    print(f"    • {style}: {value:.2%}")
            
            print(f"  Peak Performance: {profile['temporal_pattern']['peak_time']}")
            print()


def generate_student_profiles(n_profiles=N_STUDENT_PROFILES, seed=42):
    """Main function to generate and save student profiles"""
    
    print("\n" + "🎯"*40)
    print("  ENHANCED STUDENT PROFILE GENERATION")
    print("🎯"*40)
    
    generator = EnhancedStudentProfileGenerator(seed=seed)
    profiles = generator.generate_profiles(n_profiles=n_profiles)
    
    generator.print_statistics()
    generator.print_sample_profiles(n=3)
    generator.save_to_json()
    
    return profiles


if __name__ == '__main__':
    profiles = generate_student_profiles()
