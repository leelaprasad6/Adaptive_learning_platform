"""
Question Bank Generator
Generates 6,000+ questions across 10 subjects with 200 topics
"""

import sys
import json
import random
import numpy as np
from pathlib import Path
from typing import List, Dict

sys.path.append(str(Path(__file__).parent.parent.parent))

from config.config import (
    SUBJECTS, TOTAL_TOPICS, DIFFICULTY_LEVELS,
    QUESTIONS_PER_TOPIC_DIFFICULTY, QUESTION_TYPES,
    MCQ_OPTIONS_COUNT, get_topics_for_subject, get_global_topic_index
)


class QuestionBankGenerator:
    """Generates comprehensive question bank for all subjects"""
    
    def __init__(self, seed=42):
        random.seed(seed)
        np.random.seed(seed)
        self.questions = []
        
    def generate_all_questions(self) -> List[Dict]:
        """Generate all questions for all subjects"""
        
        print(f"\n{'='*80}")
        print("  QUESTION BANK GENERATION")
        print(f"{'='*80}\n")
        
        question_id = 0
        
        for subject_key, subject_data in SUBJECTS.items():
            print(f"\n📚 Generating questions for {subject_data['icon']} {subject_data['name']}...")
            
            for topic_idx, topic in enumerate(subject_data['topics']):
                global_topic_idx = get_global_topic_index(topic)
                
                for difficulty in range(1, DIFFICULTY_LEVELS + 1):
                    questions = self._generate_topic_difficulty_questions(
                        subject_key, topic, global_topic_idx, difficulty
                    )
                    
                    for q in questions:
                        q['id'] = question_id
                        q['question_id'] = question_id
                        question_id += 1
                        self.questions.append(q)
                
                if (topic_idx + 1) % 5 == 0:
                    print(f"  Generated {topic_idx + 1}/{len(subject_data['topics'])} topics...", end='\r')
            
            print(f"  ✅ Completed {len(subject_data['topics'])} topics for {subject_data['name']}")
        
        print(f"\n{'='*80}")
        print(f"  ✅ Total Questions Generated: {len(self.questions):,}")
        print(f"{'='*80}\n")
        
        return self.questions
    
    def _generate_topic_difficulty_questions(self, subject_key: str, 
                                            topic: str, topic_idx: int,
                                            difficulty: int) -> List[Dict]:
        """Generate questions for specific topic and difficulty"""
        
        questions = []
        
        for _ in range(QUESTIONS_PER_TOPIC_DIFFICULTY):
            question = self._create_question(
                subject_key, topic, topic_idx, difficulty
            )
            questions.append(question)
        
        return questions
    
    def _create_question(self, subject_key: str, topic: str,
                        topic_idx: int, difficulty: int) -> Dict:
        """Create a single question"""
        
        # Normalize difficulty to 0-1 scale
        difficulty_normalized = difficulty / DIFFICULTY_LEVELS
        
        # Estimate time based on difficulty
        base_time = 40
        difficulty_time = difficulty * 15
        estimated_time = base_time + difficulty_time + random.randint(-10, 10)
        
        # Select question type
        question_type = random.choice(QUESTION_TYPES)
        
        # Generate question content
        if question_type == 'mcq':
            content = self._generate_mcq(subject_key, topic, difficulty)
        elif question_type == 'true_false':
            content = self._generate_true_false(subject_key, topic, difficulty)
        elif question_type == 'fill_blank':
            content = self._generate_fill_blank(subject_key, topic, difficulty)
        else:  # numerical
            content = self._generate_numerical(subject_key, topic, difficulty)
        
        return {
            'subject': subject_key,
            'topic': topic,
            'topic_idx': topic_idx,
            'difficulty': difficulty_normalized,
            'difficulty_level': difficulty,
            'question_type': question_type,
            'question_text': content['text'],
            'options': content.get('options', []),
            'correct_answer': content['correct'],
            'explanation': content['explanation'],
            'estimated_time': estimated_time,
            'tags': content.get('tags', []),
            'hint': content.get('hint', '')
        }
    
    def _generate_mcq(self, subject: str, topic: str, difficulty: int) -> Dict:
        """Generate MCQ question"""
        
        # Subject-specific question templates
        templates = self._get_subject_templates(subject, topic, difficulty)
        
        if templates:
            template = random.choice(templates)
            return template
        
        # Generic fallback
        return {
            'text': f"Which of the following best describes {topic}?",
            'options': [
                f"Concept A related to {topic}",
                f"Concept B related to {topic}",
                f"Concept C related to {topic}",
                f"Concept D related to {topic}"
            ],
            'correct': 0,
            'explanation': f"This question tests understanding of {topic}.",
            'tags': [topic.lower().replace(' ', '_')]
        }
    
    def _generate_true_false(self, subject: str, topic: str, difficulty: int) -> Dict:
        """Generate True/False question"""
        
        is_true = random.choice([True, False])
        
        return {
            'text': f"True or False: {topic} involves {self._get_topic_characteristic(subject, topic)}",
            'options': ['True', 'False'],
            'correct': 0 if is_true else 1,
            'explanation': f"This statement is {'true' if is_true else 'false'} because...",
            'tags': ['true_false', topic.lower().replace(' ', '_')]
        }
    
    def _generate_fill_blank(self, subject: str, topic: str, difficulty: int) -> Dict:
        """Generate fill-in-the-blank question"""
        
        blank_word = self._get_key_term(subject, topic)
        
        return {
            'text': f"The key concept in {topic} is _______, which refers to...",
            'options': [blank_word, f"Not {blank_word}", f"Similar to {blank_word}", "None"],
            'correct': 0,
            'explanation': f"The blank should be filled with '{blank_word}'.",
            'tags': ['fill_blank', topic.lower().replace(' ', '_')]
        }
    
    def _generate_numerical(self, subject: str, topic: str, difficulty: int) -> Dict:
        """Generate numerical question"""
        
        # Generate simple numerical problem
        num1 = random.randint(1, 10 * difficulty)
        num2 = random.randint(1, 10 * difficulty)
        
        operation = random.choice(['add', 'subtract', 'multiply'])
        
        if operation == 'add':
            result = num1 + num2
            op_text = f"{num1} + {num2}"
        elif operation == 'subtract':
            result = num1 - num2
            op_text = f"{num1} - {num2}"
        else:
            result = num1 * num2
            op_text = f"{num1} × {num2}"
        
        return {
            'text': f"Calculate: {op_text} = ?",
            'options': [str(result), str(result + 1), str(result - 1), str(result + 2)],
            'correct': 0,
            'explanation': f"{op_text} = {result}",
            'tags': ['numerical', topic.lower().replace(' ', '_')]
        }
    
    def _get_subject_templates(self, subject: str, topic: str, difficulty: int) -> List[Dict]:
        """Get subject-specific question templates"""
        
        # This is a simplified version - in production, you'd have extensive templates
        templates_map = {
            'mathematics': self._get_math_templates(topic, difficulty),
            'physics': self._get_physics_templates(topic, difficulty),
            'chemistry': self._get_chemistry_templates(topic, difficulty),
            'biology': self._get_biology_templates(topic, difficulty),
            'computer_science': self._get_cs_templates(topic, difficulty),
            'english': self._get_english_templates(topic, difficulty),
            'history': self._get_history_templates(topic, difficulty),
            'geography': self._get_geography_templates(topic, difficulty),
            'economics': self._get_economics_templates(topic, difficulty),
            'general_knowledge': self._get_gk_templates(topic, difficulty)
        }
        
        return templates_map.get(subject, [])
    
    def _get_math_templates(self, topic: str, difficulty: int) -> List[Dict]:
        """Math-specific templates"""
        x = random.randint(1, 10 * difficulty)
        y = random.randint(1, 10 * difficulty)
        
        return [{
            'text': f"If x = {x}, what is 2x + {y}?",
            'options': [str(2*x + y), str(x + y), str(2*x), str(x*y)],
            'correct': 0,
            'explanation': f"2({x}) + {y} = {2*x + y}",
            'tags': [topic.lower().replace(' ', '_'), 'algebra']
        }]
    
    def _get_physics_templates(self, topic: str, difficulty: int) -> List[Dict]:
        """Physics-specific templates"""
        return [{
            'text': f"What is the SI unit for {topic.lower()}?",
            'options': ["Meter", "Second", "Kilogram", "Ampere"],
            'correct': 0,
            'explanation': f"The SI unit is meter.",
            'tags': [topic.lower().replace(' ', '_'), 'units']
        }]
    
    def _get_chemistry_templates(self, topic: str, difficulty: int) -> List[Dict]:
        """Chemistry-specific templates"""
        return [{
            'text': f"Which element is most important in {topic}?",
            'options': ["Hydrogen", "Carbon", "Oxygen", "Nitrogen"],
            'correct': random.randint(0, 3),
            'explanation': f"This element plays a key role in {topic}.",
            'tags': [topic.lower().replace(' ', '_'), 'elements']
        }]
    
    def _get_biology_templates(self, topic: str, difficulty: int) -> List[Dict]:
        """Biology-specific templates"""
        return [{
            'text': f"What is the primary function of {topic}?",
            'options': [
                "Growth and development",
                "Energy production",
                "Waste removal",
                "Protection"
            ],
            'correct': 0,
            'explanation': f"{topic} primarily functions in growth and development.",
            'tags': [topic.lower().replace(' ', '_'), 'function']
        }]
    
    def _get_cs_templates(self, topic: str, difficulty: int) -> List[Dict]:
        """Computer Science templates"""
        return [{
            'text': f"What is the time complexity of {topic}?",
            'options': ["O(1)", "O(n)", "O(log n)", "O(n²)"],
            'correct': random.randint(0, 3),
            'explanation': f"The time complexity depends on implementation.",
            'tags': [topic.lower().replace(' ', '_'), 'complexity']
        }]
    
    def _get_english_templates(self, topic: str, difficulty: int) -> List[Dict]:
        """English-specific templates"""
        return [{
            'text': f"Identify the {topic} in: 'The quick brown fox jumps'",
            'options': ["The", "quick", "brown", "jumps"],
            'correct': 0,
            'explanation': f"This is an example of {topic}.",
            'tags': [topic.lower().replace(' ', '_'), 'grammar']
        }]
    
    def _get_history_templates(self, topic: str, difficulty: int) -> List[Dict]:
        """History-specific templates"""
        years = [1776, 1865, 1914, 1945, 1969, 2001]
        year = random.choice(years)
        
        return [{
            'text': f"Which event is associated with {topic}?",
            'options': [
                f"Event in {year}",
                f"Event in {year + 10}",
                f"Event in {year - 10}",
                f"Event in {year + 50}"
            ],
            'correct': 0,
            'explanation': f"This event occurred in {year}.",
            'tags': [topic.lower().replace(' ', '_'), 'events']
        }]
    
    def _get_geography_templates(self, topic: str, difficulty: int) -> List[Dict]:
        """Geography-specific templates"""
        return [{
            'text': f"Which region is most associated with {topic}?",
            'options': ["Asia", "Africa", "Europe", "Americas"],
            'correct': random.randint(0, 3),
            'explanation': f"This region is characterized by {topic}.",
            'tags': [topic.lower().replace(' ', '_'), 'regions']
        }]
    
    def _get_economics_templates(self, topic: str, difficulty: int) -> List[Dict]:
        """Economics-specific templates"""
        return [{
            'text': f"What happens to {topic} when demand increases?",
            'options': [
                "Price increases",
                "Price decreases",
                "No change",
                "Depends on supply"
            ],
            'correct': 3,
            'explanation': f"The effect on {topic} depends on various factors.",
            'tags': [topic.lower().replace(' ', '_'), 'theory']
        }]
    
    def _get_gk_templates(self, topic: str, difficulty: int) -> List[Dict]:
        """General Knowledge templates"""
        return [{
            'text': f"Which of the following is true about {topic}?",
            'options': [
                "Statement A",
                "Statement B",
                "Statement C",
                "All of the above"
            ],
            'correct': random.randint(0, 3),
            'explanation': f"This is a fact about {topic}.",
            'tags': [topic.lower().replace(' ', '_'), 'facts']
        }]
    
    def _get_topic_characteristic(self, subject: str, topic: str) -> str:
        """Get characteristic description of topic"""
        characteristics = [
            "systematic analysis",
            "practical applications",
            "theoretical foundations",
            "empirical observations",
            "critical thinking"
        ]
        return random.choice(characteristics)
    
    def _get_key_term(self, subject: str, topic: str) -> str:
        """Get key term for the topic"""
        # Extract first significant word from topic
        words = topic.split()
        return words[0] if words else "concept"
    
    def save_to_json(self, filename='data/questions/question_bank.json'):
        """Save question bank to JSON"""
        filepath = Path(filename)
        filepath.parent.mkdir(parents=True, exist_ok=True)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(self.questions, f, indent=2, ensure_ascii=False)
        
        print(f"✅ Saved {len(self.questions):,} questions to {filename}")
    
    def get_statistics(self) -> Dict:
        """Get question bank statistics"""
        stats = {
            'total_questions': len(self.questions),
            'by_subject': {},
            'by_difficulty': {i: 0 for i in range(1, DIFFICULTY_LEVELS + 1)},
            'by_type': {}
        }
        
        for q in self.questions:
            # By subject
            subject = q['subject']
            stats['by_subject'][subject] = stats['by_subject'].get(subject, 0) + 1
            
            # By difficulty
            diff_level = q['difficulty_level']
            stats['by_difficulty'][diff_level] += 1
            
            # By type
            q_type = q['question_type']
            stats['by_type'][q_type] = stats['by_type'].get(q_type, 0) + 1
        
        return stats
    
    def print_statistics(self):
        """Print comprehensive statistics"""
        stats = self.get_statistics()
        
        print(f"\n{'='*80}")
        print("  QUESTION BANK STATISTICS")
        print(f"{'='*80}\n")
        
        print(f"📊 Total Questions: {stats['total_questions']:,}\n")
        
        print("By Subject:")
        for subject, count in sorted(stats['by_subject'].items()):
            subject_name = SUBJECTS[subject]['name']
            percentage = (count / stats['total_questions']) * 100
            print(f"  {SUBJECTS[subject]['icon']} {subject_name:.<30} {count:>5} ({percentage:>5.1f}%)")
        
        print(f"\nBy Difficulty Level:")
        for level in range(1, DIFFICULTY_LEVELS + 1):
            count = stats['by_difficulty'][level]
            percentage = (count / stats['total_questions']) * 100
            print(f"  Level {level} {'⭐' * level:.<20} {count:>5} ({percentage:>5.1f}%)")
        
        print(f"\nBy Question Type:")
        for q_type, count in sorted(stats['by_type'].items()):
            percentage = (count / stats['total_questions']) * 100
            print(f"  {q_type:.<20} {count:>5} ({percentage:>5.1f}%)")
        
        print(f"\n{'='*80}\n")


def generate_question_bank(seed=42):
    """Main function to generate question bank"""
    print("\n" + "📚" * 40)
    print("  QUESTION BANK GENERATION")
    print("📚" * 40)
    
    generator = QuestionBankGenerator(seed=seed)
    questions = generator.generate_all_questions()
    generator.print_statistics()
    generator.save_to_json()
    
    return questions


if __name__ == '__main__':
    generate_question_bank()
