#!/usr/bin/env python
"""
UEC125 Learning Platform - Stable Server
Robust server setup with proper error handling
"""

import os
import sys
import traceback
import signal
from app import create_app
from models import db, User
from werkzeug.security import generate_password_hash

def signal_handler(sig, frame):
    """Handle shutdown signals gracefully"""
    print('\n🛑 Shutting down server gracefully...')
    sys.exit(0)

def create_demo_user(app):
    """Create demo user if it doesn't exist"""
    try:
        with app.app_context():
            # Check if demo user exists
            demo_user = User.query.filter_by(username='demo').first()
            if not demo_user:
                demo_user = User(
                    username='demo',
                    email='demo@example.com',
                    password_hash=generate_password_hash('Demo123456'),
                    is_verified=True
                )
                db.session.add(demo_user)
                db.session.commit()
                print("✅ Demo user created successfully")
            else:
                print("✅ Demo user already exists")
    except Exception as e:
        print(f"⚠️ Error creating demo user: {e}")

def main():
    """Main server function"""
    try:
        # Register signal handlers
        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)
        
        # Create the Flask app
        print("🔧 Initializing Flask application...")
        app = create_app()
        
        # Initialize database
        print("🗄️ Initializing database...")
        with app.app_context():
            db.create_all()
            print("✅ Database initialized")
        
        # Create demo user
        create_demo_user(app)
        
        # Server configuration
        host = '127.0.0.1'  # Use localhost for stability
        port = 8080
        debug = False  # Disable debug for stability
        
        print("🚀 Starting UEC125 Learning Platform")
        print(f"📍 Server URL: http://{host}:{port}")
        print(f"📍 Practice URL: http://{host}:{port}/practice/")
        print(f"📍 Dashboard URL: http://{host}:{port}/dashboard")
        print("📚 Demo Account: username='demo', password='Demo123456'")
        print("⏹️  Press Ctrl+C to stop the server")
        print("-" * 60)
        
        # Run the app with error handling
        app.run(
            debug=debug,
            host=host,
            port=port,
            threaded=True,
            use_reloader=False  # Disable reloader for stability
        )
        
    except Exception as e:
        print(f"❌ Server startup error: {e}")
        print("📝 Traceback:")
        traceback.print_exc()
        sys.exit(1)

if __name__ == '__main__':
    main()