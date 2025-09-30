#!/usr/bin/env python
"""
Simple Flask runner with error handling
"""

import sys
import traceback
from app import create_app

def run_app():
    try:
        print("🚀 Creating Flask app...")
        app = create_app()
        print("✅ App created successfully!")
        
        print("🌐 Starting server on http://127.0.0.1:5100")
        print("👤 Demo: username='demo', password='Demo123456'")
        print("⏹️  Press Ctrl+C to stop")
        print("-" * 50)
        
        app.run(
            host='127.0.0.1',
            port=5100,
            debug=True,
            use_reloader=False,  # Disable reloader to avoid issues
            threaded=True
        )
        
    except ImportError as e:
        print(f"❌ Import Error: {e}")
        print("🔍 Checking missing modules...")
        traceback.print_exc()
        
    except Exception as e:
        print(f"❌ Runtime Error: {e}")
        print("🔍 Full error details:")
        traceback.print_exc()

if __name__ == '__main__':
    run_app()