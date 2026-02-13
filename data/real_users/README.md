# Real Users Data

This folder stores data for actual users who register through the system.

## Structure

When a user registers:
1. User account created in database
2. User profile JSON saved here: `{user_id}.json`
3. Contains learning preferences, progress, etc.

## Difference from Simulated Users

- **Simulated Users** (`data/simulated_users/`): 
  - Used for RL training
  - 50 pre-generated diverse profiles
  - Represent various learner types
  
- **Real Users** (`data/real_users/`):
  - Actual people using the system
  - Created on registration
  - Profiles evolve based on actual performance

## File Format

Each user file contains:
```json
{
  "user_id": "uuid",
  "username": "username",
  "created_at": "timestamp",
  "learning_style": {...},
  "subject_aptitudes": {...},
  "topic_proficiencies": [...],
  "session_history": [...],
  "preferences": {...}
}
```

## Privacy Note

This folder should be:
- Backed up regularly
- Excluded from version control (.gitignore)
- Protected with appropriate permissions
