#!/usr/bin/env python
"""Test login functionality"""

from app import create_app
from models import User, db

def test_login():
    """Test demo user login"""
    app = create_app()

    with app.app_context():
        # Find demo user
        demo_user = User.query.filter_by(username='demo').first()

        if not demo_user:
            print("Demo user not found!")
            return

        print(f"Testing login for user: {demo_user.username}")
        print(f"Email: {demo_user.email}")
        print(f"Grade: {demo_user.grade}")
        print(f"User ID: {demo_user.id}")
        print(f"Is active: {demo_user.is_active}")

        # Test password verification
        test_password = "Demo123456"
        password_ok = demo_user.check_password(test_password)
        print(f"Password '{test_password}' verification: {password_ok}")

        # Test alternative credentials
        print("\nTesting alternative login methods:")
        print(f"Username login: '{demo_user.username}' -> {password_ok}")
        print(f"Email login: '{demo_user.email}' -> {password_ok}")

        # Show all users
        all_users = User.query.all()
        print(f"\nTotal users: {len(all_users)}")
        for user in all_users:
            print(f"- {user.username} ({user.email}) - Active: {user.is_active}")

if __name__ == "__main__":
    test_login()