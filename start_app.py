#!/usr/bin/env python
"""
UEC125 Learning Platform - Enhanced Startup Script
Comprehensive startup with health checks and browser launching
"""

import os
import sys
import time
import webbrowser
import subprocess
from pathlib import Path

def check_dependencies():
    """Check if all required dependencies are installed"""
    print("🔍 Checking dependencies...")
    
    try:
        import flask
        import flask_login
        import flask_bcrypt
        import flask_mail
        import sqlalchemy
        import PIL
        import pytesseract
        print("✅ All core dependencies found")
        return True
    except ImportError as e:
        print(f"❌ Missing dependency: {e}")
        print("💡 Run: pip install -r requirements.txt")
        return False

def check_database():
    """Check if database is properly set up"""
    print("🗄️  Checking database...")
    
    db_path = Path("db/uec125.db")
    if not db_path.exists():
        print("❌ Database file not found")
        return False
    
    # Test database connection
    try:
        from app import create_app
        app = create_app()
        with app.app_context():
            from models import User, Question, Chapter
            user_count = User.query.count()
            question_count = Question.query.count()
            chapter_count = Chapter.query.count()
            
            print(f"✅ Database connected: {user_count} users, {chapter_count} chapters, {question_count} questions")
            return True
    except Exception as e:
        print(f"❌ Database error: {e}")
        return False

def check_port_availability(port=5100):
    """Check if the port is available"""
    import socket
    
    print(f"🔌 Checking port {port}...")
    
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        result = s.connect_ex(('127.0.0.1', port))
        if result == 0:
            print(f"⚠️  Port {port} is already in use")
            return False
        else:
            print(f"✅ Port {port} is available")
            return True

def start_server():
    """Start the Flask development server"""
    print("🚀 Starting UEC125 Learning Platform...")
    
    # Import and create the app
    from app import create_app
    app = create_app()
    
    # Configuration
    host = '0.0.0.0'  # Allow external connections
    port = 5100
    debug = True
    
    print("=" * 60)
    print("🎓 UEC125 学习平台 - 启动成功!")
    print("=" * 60)
    print(f"🌐 本地访问: http://127.0.0.1:{port}")
    print(f"🌐 局域网访问: http://192.168.0.109:{port}")
    print("👤 演示账户:")
    print("   用户名: demo")
    print("   密码: Demo123456")
    print("=" * 60)
    print("💡 提示:")
    print("   - 如果浏览器无法访问，请尝试：")
    print("     1. 清除浏览器缓存")
    print("     2. 尝试无痕/隐私浏览模式")
    print("     3. 检查防火墙设置")
    print("     4. 尝试不同的浏览器")
    print("=" * 60)
    print("⏹️  按 Ctrl+C 停止服务器")
    print("=" * 60)
    
    # Try to open browser after a delay
    def open_browser():
        time.sleep(2)  # Wait for server to start
        url = f"http://127.0.0.1:{port}"
        try:
            webbrowser.open(url)
            print(f"🌐 已尝试在浏览器中打开: {url}")
        except Exception as e:
            print(f"⚠️  无法自动打开浏览器: {e}")
    
    # Start browser opening in background
    import threading
    browser_thread = threading.Thread(target=open_browser, daemon=True)
    browser_thread.start()
    
    # Start the Flask app
    try:
        app.run(
            host=host,
            port=port,
            debug=debug,
            threaded=True,
            use_reloader=False  # Disable reloader to prevent double startup
        )
    except KeyboardInterrupt:
        print("\n👋 服务器已停止")
    except Exception as e:
        print(f"❌ 服务器启动失败: {e}")

def main():
    """Main startup function"""
    print("🎓 UEC125 学习平台 - 启动检查")
    print("=" * 50)
    
    # Check dependencies
    if not check_dependencies():
        sys.exit(1)
    
    # Check database
    if not check_database():
        print("💡 尝试运行: python init_db.py")
        sys.exit(1)
    
    # Check port
    if not check_port_availability():
        print("💡 请关闭占用端口的程序或修改端口设置")
        choice = input("是否继续启动? (y/N): ").lower().strip()
        if choice != 'y':
            sys.exit(1)
    
    print("✅ 所有检查通过!")
    print()
    
    # Start the server
    start_server()

if __name__ == '__main__':
    main()