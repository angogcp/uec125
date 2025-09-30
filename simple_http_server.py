#!/usr/bin/env python
"""
Simple HTTP server to test connectivity
"""

import http.server
import socketserver
import webbrowser
import threading
import time

PORT = 8080

class CustomHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/' or self.path == '/index.html':
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            
            html_content = """
<!DOCTYPE html>
<html>
<head>
    <title>UEC125 Connection Test</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 40px; background: #f5f5f5; }
        .container { background: white; padding: 30px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
        .success { color: #28a745; }
        .info { color: #007bff; }
        .warning { color: #ffc107; }
        h1 { color: #333; }
        .button { background: #007bff; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px; display: inline-block; margin: 10px 5px; }
        .button:hover { background: #0056b3; }
    </style>
</head>
<body>
    <div class="container">
        <h1>🎉 UEC125 Connection Test - SUCCESS!</h1>
        <p class="success">✅ If you can see this page, your browser and network are working correctly!</p>
        
        <h2>🔧 Next Steps:</h2>
        <p class="info">Since this simple server works, the issue is likely with the Flask application configuration.</p>
        
        <h3>🌐 Try these UEC125 URLs:</h3>
        <a href="http://127.0.0.1:5100" class="button">Main App (Port 5100)</a>
        <a href="http://localhost:5100" class="button">Alternative URL</a>
        <a href="http://127.0.0.1:5100/auth/login" class="button">Login Page</a>
        
        <h3>📋 Troubleshooting Info:</h3>
        <ul>
            <li><strong>This test server:</strong> http://127.0.0.1:8080 (Port 8080)</li>
            <li><strong>UEC125 Flask app:</strong> http://127.0.0.1:5100 (Port 5100)</li>
            <li><strong>Demo account:</strong> username=demo, password=Demo123456</li>
        </ul>
        
        <h3>🛠️ If Flask app still doesn't work:</h3>
        <ol>
            <li>Check Windows Firewall settings</li>
            <li>Try disabling antivirus temporarily</li>
            <li>Check if any VPN or proxy is active</li>
            <li>Try running PowerShell as Administrator</li>
        </ol>
        
        <div style="background: #e9ecef; padding: 15px; border-radius: 5px; margin-top: 20px;">
            <strong>🔍 Server Status Check:</strong><br>
            If this page loads but Flask doesn't, the issue is Flask-specific, not network-related.
        </div>
    </div>
</body>
</html>
            """
            self.wfile.write(html_content.encode())
        else:
            super().do_GET()

def start_test_server():
    try:
        with socketserver.TCPServer(("127.0.0.1", PORT), CustomHandler) as httpd:
            print(f"🌐 Test server running at http://127.0.0.1:{PORT}")
            print("📝 This will help diagnose the connection issue")
            print("⏹️  Press Ctrl+C to stop")
            print("-" * 50)
            
            # Open browser after a short delay
            def open_browser():
                time.sleep(2)
                webbrowser.open(f'http://127.0.0.1:{PORT}')
            
            threading.Thread(target=open_browser, daemon=True).start()
            httpd.serve_forever()
            
    except Exception as e:
        print(f"❌ Test server failed: {e}")
        print("🔄 Trying alternative port...")
        try:
            with socketserver.TCPServer(("127.0.0.1", 8081), CustomHandler) as httpd:
                print(f"🌐 Test server running at http://127.0.0.1:8081")
                webbrowser.open('http://127.0.0.1:8081')
                httpd.serve_forever()
        except Exception as e2:
            print(f"❌ Alternative port also failed: {e2}")

if __name__ == '__main__':
    start_test_server()