"""
Content Library Generator
Generates learning content (articles, videos, exercises) for each topic
"""

import sys
import json
import random
from pathlib import Path
from typing import List, Dict

sys.path.append(str(Path(__file__).parent.parent.parent))

from config.config import (
    SUBJECTS, CONTENT_TYPES, CONTENT_DIFFICULTY_LEVELS,
    CONTENT_ITEMS_PER_TOPIC, get_global_topic_index
)


class ContentLibraryGenerator:
    """Generates learning content for all topics"""
    
    def __init__(self, seed=42):
        random.seed(seed)
        self.content_items = []
    
    def generate_all_content(self) -> List[Dict]:
        """Generate content for all topics"""
        
        print(f"\n{'='*80}")
        print("  CONTENT LIBRARY GENERATION")
        print(f"{'='*80}\n")
        
        content_id = 0
        
        for subject_key, subject_data in SUBJECTS.items():
            print(f"\n📖 Generating content for {subject_data['icon']} {subject_data['name']}...")
            
            for topic in subject_data['topics']:
                global_topic_idx = get_global_topic_index(topic)
                
                # Generate multiple content items per topic
                for _ in range(CONTENT_ITEMS_PER_TOPIC):
                    content = self._create_content_item(
                        subject_key, topic, global_topic_idx, content_id
                    )
                    self.content_items.append(content)
                    content_id += 1
            
            print(f"  ✅ Generated {len(subject_data['topics']) * CONTENT_ITEMS_PER_TOPIC} content items")
        
        print(f"\n{'='*80}")
        print(f"  ✅ Total Content Items: {len(self.content_items):,}")
        print(f"{'='*80}\n")
        
        return self.content_items
    
    def _create_content_item(self, subject_key: str, topic: str,
                            topic_idx: int, content_id: int) -> Dict:
        """Create a single content item"""
        
        content_type = random.choice(CONTENT_TYPES)
        difficulty = random.randint(1, CONTENT_DIFFICULTY_LEVELS)
        
        # Generate content based on type
        if content_type == 'article':
            item = self._generate_article(subject_key, topic, difficulty)
        elif content_type == 'video':
            item = self._generate_video(subject_key, topic, difficulty)
        elif content_type == 'exercise':
            item = self._generate_exercise(subject_key, topic, difficulty)
        elif content_type == 'tutorial':
            item = self._generate_tutorial(subject_key, topic, difficulty)
        else:  # reference
            item = self._generate_reference(subject_key, topic, difficulty)
        
        return {
            'id': content_id,
            'content_id': content_id,
            'subject': subject_key,
            'topic': topic,
            'topic_idx': topic_idx,
            'type': content_type,
            'difficulty': difficulty / CONTENT_DIFFICULTY_LEVELS,  # Normalized
            'difficulty_level': difficulty,
            'title': item['title'],
            'description': item['description'],
            'url': item.get('url', ''),
            'content': item.get('content', ''),
            'duration_minutes': item.get('duration', 10),
            'tags': item.get('tags', []),
            'author': item.get('author', 'System'),
            'created_date': '2026-01-01',
            'rating': round(random.uniform(3.5, 5.0), 1)
        }
    
    def _generate_article(self, subject: str, topic: str, difficulty: int) -> Dict:
        """Generate article content"""
        
        difficulty_desc = ['Beginner', 'Elementary', 'Intermediate', 'Advanced', 'Expert']
        
        return {
            'title': f"Understanding {topic}: A {difficulty_desc[difficulty-1]} Guide",
            'description': f"Comprehensive article covering {topic} fundamentals and applications.",
            'content': f"""
# {topic}

## Introduction
This article provides a {difficulty_desc[difficulty-1].lower()} level introduction to {topic} 
in the context of {SUBJECTS[subject]['name']}.

## Key Concepts
- Fundamental principles of {topic}
- Practical applications
- Common misconceptions
- Best practices

## Examples
Detailed examples demonstrating {topic} in action...

## Summary
{topic} is an essential concept that...
            """.strip(),
            'duration': 5 + difficulty * 3,  # Reading time
            'tags': [topic.lower().replace(' ', '_'), 'article', f'level_{difficulty}'],
            'author': f"{SUBJECTS[subject]['name']} Team"
        }
    
    def _generate_video(self, subject: str, topic: str, difficulty: int) -> Dict:
        """Generate video content"""
        
        return {
            'title': f"{topic} Explained - Video Lesson",
            'description': f"Visual explanation of {topic} with examples and demonstrations.",
            'url': f"https://example.com/videos/{subject}/{topic.lower().replace(' ', '_')}.mp4",
            'duration': 8 + difficulty * 4,  # Video length
            'tags': [topic.lower().replace(' ', '_'), 'video', 'visual'],
            'author': f"Prof. {SUBJECTS[subject]['name']}"
        }
    
    def _generate_exercise(self, subject: str, topic: str, difficulty: int) -> Dict:
        """Generate practice exercise"""
        
        return {
            'title': f"{topic} - Practice Exercises",
            'description': f"Hands-on exercises to master {topic}.",
            'content': f"""
# Practice Exercises: {topic}

## Exercise 1
Problem statement related to {topic}...

## Exercise 2
More complex problem involving {topic}...

## Exercise 3
Advanced application of {topic}...

## Solutions
Detailed solutions with explanations...
            """.strip(),
            'duration': 15 + difficulty * 5,  # Practice time
            'tags': [topic.lower().replace(' ', '_'), 'exercise', 'practice'],
            'author': 'Practice Team'
        }
    
    def _generate_tutorial(self, subject: str, topic: str, difficulty: int) -> Dict:
        """Generate step-by-step tutorial"""
        
        return {
            'title': f"Step-by-Step: Mastering {topic}",
            'description': f"Guided tutorial with interactive examples for {topic}.",
            'content': f"""
# Tutorial: {topic}

## Prerequisites
What you need to know before starting...

## Step 1: Basics
Understanding the fundamentals of {topic}...

## Step 2: Application
Applying {topic} to solve problems...

## Step 3: Advanced Techniques
Advanced strategies for {topic}...

## Practice Projects
Real-world projects to reinforce learning...
            """.strip(),
            'duration': 20 + difficulty * 6,
            'tags': [topic.lower().replace(' ', '_'), 'tutorial', 'interactive'],
            'author': 'Tutorial Team'
        }
    
    def _generate_reference(self, subject: str, topic: str, difficulty: int) -> Dict:
        """Generate reference material"""
        
        return {
            'title': f"{topic} - Quick Reference",
            'description': f"Quick reference guide for {topic} with formulas and key points.",
            'content': f"""
# Quick Reference: {topic}

## Key Formulas
Important formulas for {topic}...

## Definitions
Essential definitions related to {topic}...

## Common Patterns
Frequently used patterns in {topic}...

## Tips & Tricks
Helpful hints for working with {topic}...
            """.strip(),
            'duration': 3 + difficulty * 2,
            'tags': [topic.lower().replace(' ', '_'), 'reference', 'quick_guide'],
            'author': 'Reference Team'
        }
    
    def save_to_json(self, filename='data/content_library/content_library.json'):
        """Save content library to JSON"""
        filepath = Path(filename)
        filepath.parent.mkdir(parents=True, exist_ok=True)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(self.content_items, f, indent=2, ensure_ascii=False)
        
        print(f"✅ Saved {len(self.content_items):,} content items to {filename}")
    
    def get_statistics(self) -> Dict:
        """Get content library statistics"""
        stats = {
            'total_items': len(self.content_items),
            'by_subject': {},
            'by_type': {},
            'by_difficulty': {i: 0 for i in range(1, CONTENT_DIFFICULTY_LEVELS + 1)}
        }
        
        for item in self.content_items:
            # By subject
            subject = item['subject']
            stats['by_subject'][subject] = stats['by_subject'].get(subject, 0) + 1
            
            # By type
            c_type = item['type']
            stats['by_type'][c_type] = stats['by_type'].get(c_type, 0) + 1
            
            # By difficulty
            diff = item['difficulty_level']
            stats['by_difficulty'][diff] += 1
        
        return stats
    
    def print_statistics(self):
        """Print content library statistics"""
        stats = self.get_statistics()
        
        print(f"\n{'='*80}")
        print("  CONTENT LIBRARY STATISTICS")
        print(f"{'='*80}\n")
        
        print(f"📚 Total Content Items: {stats['total_items']:,}\n")
        
        print("By Subject:")
        for subject, count in sorted(stats['by_subject'].items()):
            subject_name = SUBJECTS[subject]['name']
            percentage = (count / stats['total_items']) * 100
            print(f"  {SUBJECTS[subject]['icon']} {subject_name:.<30} {count:>5} ({percentage:>5.1f}%)")
        
        print(f"\nBy Content Type:")
        for c_type, count in sorted(stats['by_type'].items()):
            percentage = (count / stats['total_items']) * 100
            print(f"  {c_type:.<20} {count:>5} ({percentage:>5.1f}%)")
        
        print(f"\nBy Difficulty Level:")
        for level in range(1, CONTENT_DIFFICULTY_LEVELS + 1):
            count = stats['by_difficulty'][level]
            percentage = (count / stats['total_items']) * 100
            print(f"  Level {level} {'⭐' * level:.<20} {count:>5} ({percentage:>5.1f}%)")
        
        print(f"\n{'='*80}\n")


def generate_content_library(seed=42):
    """Main function to generate content library"""
    print("\n" + "📖" * 40)
    print("  CONTENT LIBRARY GENERATION")
    print("📖" * 40)
    
    generator = ContentLibraryGenerator(seed=seed)
    content = generator.generate_all_content()
    generator.print_statistics()
    generator.save_to_json()
    
    return content


if __name__ == '__main__':
    generate_content_library()
