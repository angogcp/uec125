"""
Authentication routes for UEC125 Learning Platform
Includes login, registration, Google OAuth, and password reset
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash, session, jsonify
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash
import secrets
import re
from datetime import datetime, timedelta

from models import db, User, UserSettings

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """User login with email/username and password"""
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    
    if request.method == 'POST':
        identifier = request.form.get('identifier')  # email or username
        password = request.form.get('password')
        remember = bool(request.form.get('remember'))
        
        if not identifier or not password:
            flash('请输入邮箱/用户名和密码。', 'error')
            return render_template('auth/login.html')
        
        # Find user by email or username
        user = User.query.filter(
            (User.email == identifier) | (User.username == identifier)
        ).first()
        
        if user and user.check_password(password):
            if not user.is_active:
                flash('账户已被停用，请联系管理员。', 'error')
                return render_template('auth/login.html')
            
            # Skip email verification for now in development
            # if not user.email_verified:
            #     flash('请先验证您的邮箱地址。', 'warning')
            #     return redirect(url_for('auth.resend_verification', email=user.email))
            
            # Update last login
            user.last_login = datetime.utcnow()
            
            # Skip grade progression check for now
            # suggested_grade = user.check_grade_progression()
            # if suggested_grade and suggested_grade != user.grade:
            #     session['grade_upgrade_suggestion'] = {
            #         'current': user.grade,
            #         'suggested': suggested_grade
            #     }
            
            db.session.commit()
            
            # Login user
            login_user(user, remember=remember)
            
            # Create session record - we'll implement this later
            
            flash(f'欢迎回来，{user.full_name}！', 'success')
            
            # Redirect to intended page or dashboard
            next_page = request.args.get('next')
            return redirect(next_page) if next_page else redirect(url_for('main.dashboard'))
        
        else:
            flash('邮箱/用户名或密码错误。', 'error')
    
    return render_template('auth/login.html')

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """User registration"""
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    
    if request.method == 'POST':
        # Get form data
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip().lower()
        full_name = request.form.get('full_name', '').strip()
        grade = request.form.get('grade', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        
        # Validation
        errors = []
        
        if not validate_username(username):
            errors.append('用户名必须是3-20个字符，只能包含字母、数字和下划线。')
        
        if not validate_email(email):
            errors.append('请输入有效的邮箱地址。')
        
        if not full_name or len(full_name) < 2:
            errors.append('请输入您的真实姓名。')
        
        if not grade:
            errors.append('请选择您的年级。')
        
        if not validate_password(password):
            errors.append('密码至少8位，包含大小写字母和数字。')
        
        if password != confirm_password:
            errors.append('两次输入的密码不一致。')
        
        # Check for existing users
        if User.query.filter_by(username=username).first():
            errors.append('用户名已存在。')
        
        if User.query.filter_by(email=email).first():
            errors.append('邮箱已被注册。')
        
        if errors:
            for error in errors:
                flash(error, 'error')
            return render_template('auth/register.html')
        
        # Create new user
        try:
            user = User(
                username=username,
                email=email,
                full_name=full_name,
                grade=grade,
                password=password
            )
            
            db.session.add(user)
            db.session.flush()  # Get user ID
            
            # Create user settings
            settings = UserSettings(user_id=user.id)
            settings.set_preferred_subjects(['数学'])  # Default subject
            db.session.add(settings)
            
            db.session.commit()
            
            # Send verification email
            send_verification_email(user)
            
            flash('注册成功！请检查您的邮箱并点击验证链接。', 'success')
            return redirect(url_for('auth.login'))
            
        except Exception as e:
            db.session.rollback()
            flash('注册失败，请稍后重试。', 'error')
            return render_template('auth/register.html')
    
    return render_template('auth/register.html')

@auth_bp.route('/google-login')
def google_login():
    """Initiate Google OAuth login"""
    auth_url = get_google_auth_url()
    return redirect(auth_url)

@auth_bp.route('/google-callback')
def google_callback():
    """Handle Google OAuth callback"""
    try:
        user_info = handle_google_callback(request.args.get('code'))
        
        if not user_info:
            flash('Google登录失败，请重试。', 'error')
            return redirect(url_for('auth.login'))
        
        # Check if user exists
        user = User.query.filter_by(google_id=user_info['id']).first()
        
        if not user:
            # Check if email already exists
            existing_user = User.query.filter_by(email=user_info['email']).first()
            if existing_user:
                # Link Google account to existing user
                existing_user.google_id = user_info['id']
                existing_user.email_verified = True
                db.session.commit()
                user = existing_user
            else:
                # Create new user
                username = user_info['email'].split('@')[0]
                # Ensure unique username
                counter = 1
                original_username = username
                while User.query.filter_by(username=username).first():
                    username = f"{original_username}_{counter}"
                    counter += 1
                
                user = User(
                    username=username,
                    email=user_info['email'],
                    full_name=user_info.get('name', ''),
                    grade='初一上',  # Default grade, user can change later
                    google_id=user_info['id']
                )
                user.email_verified = True
                
                db.session.add(user)
                db.session.flush()
                
                # Create user settings
                settings = UserSettings(user_id=user.id)
                settings.set_preferred_subjects(['数学'])
                db.session.add(settings)
                
                db.session.commit()
        
        # Login user
        login_user(user, remember=True)
        user.last_login = datetime.utcnow()
        db.session.commit()
        
        flash(f'欢迎，{user.full_name}！', 'success')
        return redirect(url_for('main.dashboard'))
        
    except Exception as e:
        flash('Google登录出现错误，请重试。', 'error')
        return redirect(url_for('auth.login'))

@auth_bp.route('/logout')
@login_required
def logout():
    """User logout"""
    # Invalidate session
    Session.query.filter_by(user_id=current_user.id).delete()
    db.session.commit()
    
    logout_user()
    flash('您已成功退出登录。', 'info')
    return redirect(url_for('main.index'))

@auth_bp.route('/verify-email/<token>')
def verify_email(token):
    """Verify email address"""
    try:
        # Decode token (implement in utils/security.py)
        from utils.security import verify_token
        email = verify_token(token, 'email-verification')
        
        if not email:
            flash('验证链接无效或已过期。', 'error')
            return redirect(url_for('auth.login'))
        
        user = User.query.filter_by(email=email).first()
        if not user:
            flash('用户不存在。', 'error')
            return redirect(url_for('auth.login'))
        
        if user.email_verified:
            flash('邮箱已经验证过了。', 'info')
            return redirect(url_for('auth.login'))
        
        user.email_verified = True
        db.session.commit()
        
        flash('邮箱验证成功！您现在可以登录了。', 'success')
        return redirect(url_for('auth.login'))
        
    except Exception as e:
        flash('验证过程出现错误。', 'error')
        return redirect(url_for('auth.login'))

@auth_bp.route('/resend-verification')
def resend_verification():
    """Resend verification email"""
    email = request.args.get('email')
    if not email:
        flash('请提供邮箱地址。', 'error')
        return redirect(url_for('auth.login'))
    
    user = User.query.filter_by(email=email).first()
    if not user:
        flash('用户不存在。', 'error')
        return redirect(url_for('auth.login'))
    
    if user.email_verified:
        flash('邮箱已经验证过了。', 'info')
        return redirect(url_for('auth.login'))
    
    try:
        send_verification_email(user)
        flash('验证邮件已重新发送，请检查您的邮箱。', 'success')
    except Exception as e:
        flash('发送邮件失败，请稍后重试。', 'error')
    
    return redirect(url_for('auth.login'))

@auth_bp.route('/reset-password', methods=['GET', 'POST'])
def reset_password():
    """Request password reset"""
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        
        if not validate_email(email):
            flash('请输入有效的邮箱地址。', 'error')
            return render_template('auth/reset_password.html')
        
        user = User.query.filter_by(email=email).first()
        if user:
            try:
                send_password_reset_email(user)
                flash('重置密码链接已发送到您的邮箱。', 'success')
            except Exception as e:
                flash('发送邮件失败，请稍后重试。', 'error')
        else:
            # Don't reveal if email exists for security
            flash('如果该邮箱已注册，您将收到重置密码链接。', 'info')
        
        return redirect(url_for('auth.login'))
    
    return render_template('auth/reset_password.html')

@auth_bp.route('/reset-password/<token>', methods=['GET', 'POST'])
def reset_password_confirm(token):
    """Confirm password reset"""
    try:
        from utils.security import verify_token
        email = verify_token(token, 'password-reset')
        
        if not email:
            flash('重置链接无效或已过期。', 'error')
            return redirect(url_for('auth.reset_password'))
        
        user = User.query.filter_by(email=email).first()
        if not user:
            flash('用户不存在。', 'error')
            return redirect(url_for('auth.reset_password'))
        
        if request.method == 'POST':
            password = request.form.get('password', '')
            confirm_password = request.form.get('confirm_password', '')
            
            if not validate_password(password):
                flash('密码至少8位，包含大小写字母和数字。', 'error')
                return render_template('auth/reset_password_confirm.html', token=token)
            
            if password != confirm_password:
                flash('两次输入的密码不一致。', 'error')
                return render_template('auth/reset_password_confirm.html', token=token)
            
            # Update password
            user.set_password(password)
            db.session.commit()
            
            # Invalidate all sessions
            Session.query.filter_by(user_id=user.id).delete()
            db.session.commit()
            
            flash('密码重置成功！请使用新密码登录。', 'success')
            return redirect(url_for('auth.login'))
        
        return render_template('auth/reset_password_confirm.html', token=token)
        
    except Exception as e:
        flash('重置过程出现错误。', 'error')
        return redirect(url_for('auth.reset_password'))

@auth_bp.route('/grade-upgrade', methods=['POST'])
@login_required
def handle_grade_upgrade():
    """Handle grade upgrade confirmation"""
    action = request.form.get('action')
    suggested_grade = session.get('grade_upgrade_suggestion', {}).get('suggested')
    
    if not suggested_grade:
        return redirect(url_for('main.dashboard'))
    
    if action == 'accept':
        current_user.upgrade_grade(suggested_grade)
        flash(f'年级已更新为：{suggested_grade}', 'success')
    elif action == 'decline':
        flash('已保持当前年级设置。', 'info')
    
    # Clear the suggestion from session
    session.pop('grade_upgrade_suggestion', None)
    
    return redirect(url_for('main.dashboard'))