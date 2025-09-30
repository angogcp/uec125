#!/usr/bin/env python
"""
Simple test server to debug connection issues
"""

from flask import Flask
import os

# Create a minimal Flask app
test_app = Flask(__name__)

@test_app.route('/')
def hello():
    return '''
    <h1>🎉 UEC125 Test Server is Working!</h1>
    <p>If you can see this, the server is running correctly.</p>
    <p><a href="/test">Test Page</a></p>
    '''

@test_app.route('/test')
def test():
    return '''
    <h2>✅ Connection Test Successful</h2>
    <p>Server: Flask Test Server</p>
    <p>Port: 5100</p>
    <p>Host: 127.0.0.1</p>
    <p><a href="/">Back to Home</a></p>
    '''

if __name__ == '__main__':
    print("🚀 Starting Test Server")
    print("📍 URL: http://127.0.0.1:5100")
    print("⏹️  Press Ctrl+C to stop")
    print("-" * 40)
    
    try:
        test_app.run(
            host='127.0.0.1',
            port=5100,
            debug=True,
            use_reloader=False  # Disable reloader to avoid issues
        )
    except Exception as e:
        print(f"❌ Error: {e}")
        print("Trying alternative configuration...")
        try:
            test_app.run(
                host='localhost',
                port=5100,
                debug=False
            )
        except Exception as e2:
            print(f"❌ Alternative failed: {e2}")