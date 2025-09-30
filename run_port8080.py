#!/usr/bin/env python
"""
UEC125 Learning Platform - Alternative Run Script on Port 8080
Easy way to start the application on port 8080
"""

import os
from app import create_app

if __name__ == '__main__':
    # Create the Flask app
    app = create_app()
    
    # Configuration for port 8080
    debug = os.getenv('FLASK_ENV', 'production') == 'development'
    host = '0.0.0.0'  # Allow external access
    port = 8080
    
    print("🚀 Starting UEC125 Learning Platform on Port 8080")
    print(f"📍 Local access: http://127.0.0.1:{port}")
    print(f"📍 Local access: http://localhost:{port}")
    print(f"📍 Network access: http://192.168.0.109:{port}")
    print("📚 Demo Account: username='demo', password='Demo123456'")
    print("⏹️  Press Ctrl+C to stop the server")
    print("-" * 60)
    
    # Run the app
    app.run(
        debug=debug,
        host=host,
        port=port,
        threaded=True
    )