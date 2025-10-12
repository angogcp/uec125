"""
UEC125 Learning Platform - Main Application Entry Point
Flask-based learning platform for UEC exam preparation
"""

import os
from flask import Flask
from flask_login import LoginManager
from flask_bcrypt import Bcrypt
from flask_mail import Mail
from dotenv import load_dotenv
from flask import send_from_directory

# Load environment variables
load_dotenv()

# Import db from models to avoid circular imports
from models import db

# Initialize Flask extensions
login_manager = LoginManager()
bcrypt = Bcrypt()
mail = Mail()

def create_app():
    """Create and configure the Flask application"""
    app = Flask(__name__)
    
    # Configuration
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///db/uec125.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    # File upload configuration
    app.config['MAX_CONTENT_LENGTH'] = int(os.getenv('MAX_CONTENT_LENGTH', 10485760))  # 10MB
    app.config['UPLOAD_FOLDER'] = os.getenv('UPLOAD_FOLDER', 'temp_uploads')
    
    # Email configuration
    app.config['MAIL_SERVER'] = os.getenv('MAIL_SERVER', 'smtp.gmail.com')
    app.config['MAIL_PORT'] = int(os.getenv('MAIL_PORT', 587))
    app.config['MAIL_USE_TLS'] = os.getenv('MAIL_USE_TLS', 'True').lower() == 'true'
    app.config['MAIL_USERNAME'] = os.getenv('MAIL_USERNAME')
    app.config['MAIL_PASSWORD'] = os.getenv('MAIL_PASSWORD')
    
    # Google OAuth configuration
    app.config['GOOGLE_CLIENT_ID'] = os.getenv('GOOGLE_CLIENT_ID')
    app.config['GOOGLE_CLIENT_SECRET'] = os.getenv('GOOGLE_CLIENT_SECRET')
    
    # Deepseek AI configuration
    app.config['DEEPSEEK_API_KEY'] = os.getenv('DEEPSEEK_API_KEY')
    app.config['DEEPSEEK_API_URL'] = os.getenv('DEEPSEEK_API_URL', 'https://api.deepseek.com/v1')
    
    # Initialize extensions with app
    db.init_app(app)
    login_manager.init_app(app)
    bcrypt.init_app(app)
    mail.init_app(app)
    
    # Configure Flask-Login
    login_manager.login_view = 'auth.login'
    login_manager.login_message = '请登录以访问此页面。'
    login_manager.login_message_category = 'info'
    
    # Create upload directory if it doesn't exist
    upload_dir = app.config['UPLOAD_FOLDER']
    if not os.path.exists(upload_dir):
        os.makedirs(upload_dir)
    
    with app.app_context():
        # Import models to ensure they're registered
        from models import User, Chapter, Section, Question, PracticeRecord, StudySession, UserSettings, FileUpload
        
        @login_manager.user_loader
        def load_user(user_id):
            return User.query.get(int(user_id))
        
        # Register blueprints
        from routes.auth import auth_bp
        from routes.main import main_bp
        from routes.practice import practice_bp
        from routes.dashboard import dashboard_bp
        from routes.api import api_bp
        
        app.register_blueprint(auth_bp, url_prefix='/auth')
        app.register_blueprint(main_bp)
        app.register_blueprint(practice_bp, url_prefix='/practice')
        app.register_blueprint(dashboard_bp, url_prefix='/dashboard')
        app.register_blueprint(api_bp, url_prefix='/api')
        
        # Custom template filters
        @app.template_filter('datetime_format')
        def datetime_format(value, format='%Y-%m-%d %H:%M'):
            """Format datetime safely"""
            if value is None:
                return '未知时间'
            try:
                if hasattr(value, 'strftime'):
                    return value.strftime(format)
                elif isinstance(value, str):
                    from datetime import datetime
                    dt = datetime.fromisoformat(value.replace('Z', '+00:00'))
                    return dt.strftime(format)
                else:
                    return str(value)
            except Exception:
                return str(value)
        
        # Create database tables
        db.create_all()


    
    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, host='0.0.0.0', port=5100)

    # Serve images from images folder
    @app.route('/images/<path:filename>')
    def serve_image(filename):
        return send_from_directory('images', filename)