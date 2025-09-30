"""
Email utilities for UEC125 Learning Platform
Email verification, password reset, and notifications
"""

from flask import current_app, url_for, render_template
from flask_mail import Message
from utils.security import generate_token
import logging

def send_email(to, subject, template, **kwargs):
    """Send email using Flask-Mail"""
    from flask import current_app
    from app import mail  # Import here to avoid circular import
    
    try:
        msg = Message(
            subject=subject,
            recipients=[to],
            html=template,
            sender=current_app.config['MAIL_USERNAME']
        )
        mail.send(msg)
        return True
    except Exception as e:
        logging.error(f"Failed to send email to {to}: {e}")
        return False

def send_verification_email(user):
    """Send email verification email"""
    token = generate_token(user.email, 'email-verification', expires_hours=24)
    verify_url = url_for('auth.verify_email', token=token, _external=True)
    
    template = render_template('emails/verify_email.html', 
                             user=user, 
                             verify_url=verify_url)
    
    subject = 'UEC125 学习平台 - 邮箱验证'
    
    return send_email(user.email, subject, template)

def send_password_reset_email(user):
    """Send password reset email"""
    token = generate_token(user.email, 'password-reset', expires_hours=1)
    reset_url = url_for('auth.reset_password_confirm', token=token, _external=True)
    
    template = render_template('emails/password_reset.html',
                             user=user,
                             reset_url=reset_url)
    
    subject = 'UEC125 学习平台 - 密码重置'
    
    return send_email(user.email, subject, template)

def send_grade_upgrade_notification(user, old_grade, new_grade):
    """Send grade upgrade notification"""
    template = render_template('emails/grade_upgrade.html',
                             user=user,
                             old_grade=old_grade,
                             new_grade=new_grade)
    
    subject = 'UEC125 学习平台 - 年级自动升级通知'
    
    return send_email(user.email, subject, template)

def send_parent_notification(parent_email, student_name, message, notification_type='info'):
    """Send notification to parent"""
    template = render_template('emails/parent_notification.html',
                             student_name=student_name,
                             message=message,
                             notification_type=notification_type)
    
    subject = f'UEC125 学习平台 - {student_name} 学习通知'
    
    return send_email(parent_email, subject, template)

def send_practice_summary(user, session_data):
    """Send practice session summary"""
    template = render_template('emails/practice_summary.html',
                             user=user,
                             session=session_data)
    
    subject = 'UEC125 学习平台 - 练习总结'
    
    return send_email(user.email, subject, template)

def send_weekly_report(user, report_data):
    """Send weekly learning report"""
    template = render_template('emails/weekly_report.html',
                             user=user,
                             report=report_data)
    
    subject = 'UEC125 学习平台 - 周学习报告'
    
    return send_email(user.email, subject, template)