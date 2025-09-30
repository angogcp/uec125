#!/usr/bin/env python
"""
UEC125 Learning Platform - Run Script
Easy way to start the application
"""

import os
from app import create_app

if __name__ == '__main__':
    # Create the Flask app
    app = create_app()
    
    # Get configuration from environment with network access
    debug = os.getenv('FLASK_ENV', 'production') == 'development'
    host = os.getenv('FLASK_HOST', '0.0.0.0')  # Changed to 0.0.0.0 for network access
    port = int(os.getenv('FLASK_PORT', 5100))
    
    print("🚀 Starting UEC125 Learning Platform")
    print(f"📍 Running on http://127.0.0.1:{port}")
    print(f"📍 Network access: http://192.168.0.109:{port}")  # Your actual IP
    print("📚 Demo Account: username='demo', password='Demo123456'")
    print("⏹️  Press Ctrl+C to stop the server")
    print("-" * 50)
    
    # Run the app
    app.run(
        debug=debug,
        host=host,  # 0.0.0.0 allows external access
        port=port,
        threaded=True
    )