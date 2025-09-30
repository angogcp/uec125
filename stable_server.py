#!/usr/bin/env python
"""
UEC125 Learning Platform - Stable Production Server
Run without debug mode for better stability during testing
"""

import os
from app import create_app

if __name__ == '__main__':
    # Create the Flask app
    app = create_app()
    
    # Configuration for stable operation
    host = '0.0.0.0'  # Allow external access
    port = 8080
    
    print("🚀 Starting UEC125 Learning Platform (Stable Mode) on Port 8080")
    print(f"📍 Local access: http://127.0.0.1:{port}")
    print(f"📍 Local access: http://localhost:{port}")
    print(f"📍 Network access: http://192.168.0.109:{port}")
    print("📚 Demo Account: username='demo', password='Demo123456'")
    print("⚠️  Debug mode disabled for stability")
    print("⏹️  Press Ctrl+C to stop the server")
    print("-" * 60)
    
    # Run the app in production mode (no debug, no auto-reload)
    app.run(
        debug=False,  # Disable debug mode
        host=host,
        port=port,
        threaded=True,
        use_reloader=False  # Disable auto-reload
    )