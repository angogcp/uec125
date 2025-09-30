#!/usr/bin/env python
"""
Initialize the database for UEC125 Learning Platform
"""

import os
from app import create_app, db
from models import User, UserSettings

def init_database():
    """Initialize database with tables and demo data"""
    app = create_app()
    
    with app.app_context():
        # Create all tables
        db.create_all()
        print("✅ Database tables created successfully!")
        
        # Check if demo user already exists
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
            demo_user.email_verified = True
            
            db.session.add(demo_user)
            db.session.flush()  # Get user ID
            
            # Create demo user settings
            demo_settings = UserSettings(user_id=demo_user.id)
            demo_settings.set_preferred_subjects(['数学'])
            
            db.session.add(demo_settings)
            db.session.commit()
            
            print("✅ Demo user created successfully!")
            print("   Username: demo")
            print("   Password: Demo123456")
        else:
            print("✅ Demo user already exists!")
        
        print("✅ Database initialization completed!")

if __name__ == '__main__':
    init_database()