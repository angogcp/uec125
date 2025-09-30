#!/usr/bin/env python3
"""
Test script to create a demo user and verify database functionality
"""

from app import create_app
from models import db, User, UserSettings
from datetime import datetime

def test_user_creation():
    """Test creating a demo user"""
    app = create_app()
    
    with app.app_context():
        # Try to create a demo user
        try:
            # Check if demo user already exists
            demo_user = User.query.filter_by(username='demo').first()
            if demo_user:
                print("Demo user already exists")
                return True
            
            # Create demo user
            demo_user = User(
                username='demo',
                email='demo@example.com',
                full_name='Demo User',
                grade='初二上',
                password='demo123'
            )
            
            db.session.add(demo_user)
            db.session.commit()
            
            # Create user settings
            user_settings = UserSettings(
                user_id=demo_user.id,
                theme='light',
                language='zh',
                notifications_enabled=True
            )
            
            db.session.add(user_settings)
            db.session.commit()
            
            print(f"Demo user created successfully: {demo_user.username}")
            return True
            
        except Exception as e:
            print(f"Error creating demo user: {e}")
            db.session.rollback()
            return False

if __name__ == '__main__':
    success = test_user_creation()
    if success:
        print("User creation test passed!")
    else:
        print("User creation test failed!")