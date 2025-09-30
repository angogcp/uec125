#!/usr/bin/env python
"""
Test login functionality
"""

from app import create_app, db
from models import User

def test_demo_user():
    app = create_app()
    
    with app.app_context():
        # Check if demo user exists
        user = User.query.filter_by(username='demo').first()
        
        if user:
            print("✅ Demo user found!")
            print(f"   Username: {user.username}")
            print(f"   Email: {user.email}")
            print(f"   Full name: {user.full_name}")
            print(f"   Grade: {user.grade}")
            print(f"   Email verified: {user.email_verified}")
            print(f"   Active: {user.is_active}")
            
            # Test password
            password_check = user.check_password('Demo123456')
            print(f"   Password check: {password_check}")
            
            if not password_check:
                print("❌ Password check failed - fixing...")
                user.set_password('Demo123456')
                db.session.commit()
                print("✅ Password fixed!")
            
        else:
            print("❌ Demo user not found - creating...")
            from models import UserSettings
            
            # Create demo user
            user = User(
                username='demo',
                email='demo@example.com',
                full_name='Demo User',
                grade='初一上',
                password='Demo123456'
            )
            user.email_verified = True
            
            db.session.add(user)
            db.session.flush()
            
            # Create user settings
            settings = UserSettings(user_id=user.id)
            settings.set_preferred_subjects(['数学'])
            
            db.session.add(settings)
            db.session.commit()
            
            print("✅ Demo user created!")

if __name__ == '__main__':
    test_demo_user()