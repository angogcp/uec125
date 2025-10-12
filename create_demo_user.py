#!/usr/bin/env python
"""Create demo user in fresh database"""

from app import create_app
from models import db, User, UserSettings

def create_demo():
    """Create demo user"""
    app = create_app()

    with app.app_context():
        # Check if demo user exists
        demo_user = User.query.filter_by(username='demo').first()

        if not demo_user:
            # Create demo user
            demo_user = User(
                username='demo',
                email='demo@example.com',
                full_name='Demo User',
                grade='初一上',
                password='Demo123456'
            )
            db.session.add(demo_user)
            db.session.commit()

            # Create user settings
            settings = UserSettings(
                user_id=demo_user.id,
                theme='light',
                language='zh',
                notifications_enabled=True
            )
            db.session.add(settings)
            db.session.commit()

            print("Demo user created successfully!")
            print("Username: demo")
            print("Password: Demo123456")
        else:
            print("Demo user already exists")

        # Show all users
        users = User.query.all()
        print(f"\nTotal users in database: {len(users)}")
        for user in users:
            print(f"- {user.username} ({user.email})")

if __name__ == "__main__":
    create_demo()