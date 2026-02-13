"""
Quick Database User Reset Script
Run this if registration is broken
"""

import sqlite3
from pathlib import Path

DB_PATH = 'database/adaptive_learning.db'

def reset_users():
    """Clear all users from database"""
    
    if not Path(DB_PATH).exists():
        print(f"❌ Database not found at {DB_PATH}")
        print("   Run backend first to create it")
        return
    
    print(f"\n⚠️  WARNING: This will DELETE ALL USERS from {DB_PATH}")
    confirm = input("Type 'yes' to continue: ")
    
    if confirm.lower() != 'yes':
        print("❌ Cancelled")
        return
    
    try:
        conn = sqlite3.connect(DB_PATH, timeout=30)
        cursor = conn.cursor()
        
        # Delete users
        cursor.execute("DELETE FROM users")
        deleted_users = cursor.rowcount
        
        # Delete user metrics
        cursor.execute("DELETE FROM user_metrics")
        
        # Delete quiz sessions
        cursor.execute("DELETE FROM quiz_sessions")
        
        conn.commit()
        conn.close()
        
        print(f"\n✅ Success!")
        print(f"   Deleted {deleted_users} users")
        print(f"   Database reset complete")
        print(f"\n   You can now register new users")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")


def list_users():
    """List all current users"""
    
    if not Path(DB_PATH).exists():
        print(f"❌ Database not found at {DB_PATH}")
        return
    
    try:
        conn = sqlite3.connect(DB_PATH, timeout=30)
        cursor = conn.cursor()
        
        cursor.execute("SELECT username, email, created_at FROM users")
        users = cursor.fetchall()
        
        if not users:
            print("\n✅ No users in database (clean state)")
        else:
            print(f"\n📋 Current users ({len(users)}):")
            print("-" * 60)
            for username, email, created_at in users:
                print(f"  Username: {username}")
                print(f"  Email: {email or 'N/A'}")
                print(f"  Created: {created_at}")
                print("-" * 60)
        
        conn.close()
        
    except Exception as e:
        print(f"\n❌ Error: {e}")


if __name__ == '__main__':
    print("\n" + "="*60)
    print("  DATABASE USER MANAGEMENT")
    print("="*60)
    
    print("\n1. List all users")
    print("2. Reset (delete all users)")
    print("3. Exit")
    
    choice = input("\nChoice (1/2/3): ")
    
    if choice == '1':
        list_users()
    elif choice == '2':
        reset_users()
    else:
        print("👋 Bye!")