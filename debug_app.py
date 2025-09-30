#!/usr/bin/env python
"""
Debug version of UEC125 Learning Platform
Simplified version to test basic functionality
"""

import os
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = 'debug-secret-key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///debug.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize extensions
db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = '请登录以访问此页面。'

# User model
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128))
    full_name = db.Column(db.String(100))
    grade = db.Column(db.String(20), default='初一')
    is_active = db.Column(db.Boolean, default=True)
    email_verified = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Routes
@app.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return render_template('debug/index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        identifier = request.form.get('identifier')
        password = request.form.get('password')
        
        if not identifier or not password:
            flash('请输入用户名和密码。', 'error')
            return render_template('debug/login.html')
        
        user = User.query.filter(
            (User.email == identifier) | (User.username == identifier)
        ).first()
        
        if user and user.check_password(password):
            if not user.is_active:
                flash('账户已被停用。', 'error')
                return render_template('debug/login.html')
            
            user.last_login = datetime.utcnow()
            db.session.commit()
            
            login_user(user)
            flash(f'欢迎回来，{user.full_name or user.username}！', 'success')
            
            return redirect(url_for('dashboard'))
        else:
            flash('用户名或密码错误。', 'error')
    
    return render_template('debug/login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('您已成功登出。', 'info')
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    return render_template('debug/dashboard.html')

# Create database and demo user
def create_demo_data():
    with app.app_context():
        db.create_all()
        
        # Create demo user if not exists
        demo_user = User.query.filter_by(username='demo').first()
        if not demo_user:
            demo_user = User(
                username='demo',
                email='demo@example.com',
                full_name='演示用户',
                grade='初一',
                is_active=True,
                email_verified=True
            )
            demo_user.set_password('Demo123456')
            db.session.add(demo_user)
            db.session.commit()
            print("Demo user created: username='demo', password='Demo123456'")

if __name__ == '__main__':
    create_demo_data()
    
    print("🚀 Starting Debug UEC125 Learning Platform")
    print(f"📍 Running on http://127.0.0.1:5100")
    print("📚 Demo Account: username='demo', password='Demo123456'")
    print("⏹️  Press Ctrl+C to stop the server")
    print("-" * 50)
    
    app.run(debug=True, host='0.0.0.0', port=5100)