"""
Main routes for UEC125 Learning Platform
Homepage, dashboard, and general pages
"""

from flask import Blueprint, render_template, redirect, url_for, request, session, flash
from flask_login import login_required, current_user
from sqlalchemy import func, desc
from datetime import datetime, timedelta

from models import db, User, Question, Chapter, PracticeRecord, StudySession, UserSettings

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    """Homepage"""
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    
    # Get some statistics for homepage
    stats = {
        'total_questions': Question.query.count(),
        'total_users': User.query.filter_by(is_active=True).count(),
        'subjects': ['数学', '科学'],
        'grades': ['初一', '初二', '初三', '高一', '高二', '高三']
    }
    
    return render_template('main/index.html', stats=stats)

@main_bp.route('/dashboard')
@login_required
def dashboard():
    """User dashboard"""
    # Check for grade upgrade suggestion
    grade_suggestion = session.get('grade_upgrade_suggestion')
    
    # Get user's recent activity
    recent_sessions = StudySession.query.filter_by(
        user_id=current_user.id
    ).order_by(desc(StudySession.started_at)).limit(5).all()
    
    # Get practice statistics
    total_questions = PracticeRecord.query.filter_by(user_id=current_user.id).count()
    correct_answers = PracticeRecord.query.filter_by(
        user_id=current_user.id, 
        is_correct=True
    ).count()
    
    accuracy = round((correct_answers / total_questions * 100), 1) if total_questions > 0 else 0
    
    # Get subject performance
    subject_stats = db.session.query(
        Chapter.subject,
        func.count(PracticeRecord.id).label('total'),
        func.sum(func.cast(PracticeRecord.is_correct, db.Integer)).label('correct')
    ).join(
        Question, Chapter.id == Question.section_id
    ).join(
        PracticeRecord, Question.id == PracticeRecord.question_id
    ).filter(
        PracticeRecord.user_id == current_user.id
    ).group_by(Chapter.subject).all()
    
    # Format subject statistics
    subjects = []
    for stat in subject_stats:
        subjects.append({
            'name': stat.subject,
            'total': stat.total,
            'correct': stat.correct or 0,
            'accuracy': round((stat.correct or 0) / stat.total * 100, 1) if stat.total > 0 else 0
        })
    
    # Get weekly progress (last 7 days)
    week_ago = datetime.utcnow() - timedelta(days=7)
    weekly_progress = db.session.query(
        func.date(PracticeRecord.attempted_at).label('date'),
        func.count(PracticeRecord.id).label('questions'),
        func.sum(func.cast(PracticeRecord.is_correct, db.Integer)).label('correct')
    ).filter(
        PracticeRecord.user_id == current_user.id,
        PracticeRecord.attempted_at >= week_ago
    ).group_by(func.date(PracticeRecord.attempted_at)).all()
    
    # Format weekly progress for chart
    progress_data = []
    for progress in weekly_progress:
        # Handle both datetime and string date objects
        try:
            if hasattr(progress.date, 'strftime'):
                formatted_date = progress.date.strftime('%m-%d')
            else:
                # If it's a string, convert to date first
                if isinstance(progress.date, str):
                    from datetime import datetime as dt
                    date_obj = dt.strptime(str(progress.date), '%Y-%m-%d').date()
                    formatted_date = date_obj.strftime('%m-%d')
                else:
                    formatted_date = str(progress.date)
        except Exception as e:
            print(f"Date formatting error: {e}, using string representation")
            formatted_date = str(progress.date)
        
        progress_data.append({
            'date': formatted_date,
            'questions': progress.questions,
            'correct': progress.correct or 0,
            'accuracy': round((progress.correct or 0) / progress.questions * 100, 1) if progress.questions > 0 else 0
        })
    
    return render_template('main/dashboard.html',
                         grade_suggestion=grade_suggestion,
                         recent_sessions=recent_sessions,
                         total_questions=total_questions,
                         accuracy=accuracy,
                         subjects=subjects,
                         progress_data=progress_data)

@main_bp.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    """User profile management"""
    if request.method == 'POST':
        # Update profile information
        full_name = request.form.get('full_name', '').strip()
        grade = request.form.get('grade', '').strip()
        
        # Update user info
        if full_name and len(full_name) >= 2:
            current_user.full_name = full_name
        
        if grade:
            from utils.validators import validate_grade
            if validate_grade(grade):
                current_user.grade = grade
                current_user.grade_last_updated = datetime.utcnow()
            else:
                flash('无效的年级选择。', 'error')
                return render_template('main/profile.html')
        
        # Update settings
        settings = current_user.settings
        if not settings:
            settings = UserSettings(user_id=current_user.id)
            db.session.add(settings)
        
        settings.theme = request.form.get('theme', 'light')
        settings.notifications_enabled = bool(request.form.get('notifications_enabled'))
        settings.privacy_level = request.form.get('privacy_level', 'open')
        settings.parent_notifications = bool(request.form.get('parent_notifications'))
        
        # Update preferred subjects
        preferred_subjects = request.form.getlist('preferred_subjects')
        settings.set_preferred_subjects(preferred_subjects)
        
        current_user.updated_at = datetime.utcnow()
        
        try:
            db.session.commit()
            flash('个人资料已更新。', 'success')
        except Exception as e:
            db.session.rollback()
            flash('更新失败，请重试。', 'error')
        
        return redirect(url_for('main.profile'))
    
    # Get available subjects and grades
    subjects = ['数学', '科学']
    grades = ['初一上', '初一下', '初二上', '初二下', '初三上', '初三下',
              '高一上', '高一下', '高二上', '高二下', '高三上', '高三下']
    
    return render_template('main/profile.html', subjects=subjects, grades=grades)

@main_bp.route('/about')
def about():
    """About page"""
    return render_template('main/about.html')

@main_bp.route('/help')
def help():
    """Help and FAQ page"""
    return render_template('main/help.html')

@main_bp.route('/privacy')
def privacy():
    """Privacy policy page"""
    return render_template('main/privacy.html')

@main_bp.route('/terms')
def terms():
    """Terms of service page"""
    return render_template('main/terms.html')

@main_bp.route('/contact')
def contact():
    """Contact page"""
    return render_template('main/contact.html')

@main_bp.route('/statistics')
@login_required
def statistics():
    """Detailed statistics page"""
    # Get comprehensive user statistics
    
    # Overall stats
    total_questions = PracticeRecord.query.filter_by(user_id=current_user.id).count()
    correct_answers = PracticeRecord.query.filter_by(
        user_id=current_user.id, 
        is_correct=True
    ).count()
    
    # Time-based statistics
    today = datetime.utcnow().date()
    this_week = datetime.utcnow() - timedelta(days=7)
    this_month = datetime.utcnow() - timedelta(days=30)
    
    stats = {
        'total': {
            'questions': total_questions,
            'correct': correct_answers,
            'accuracy': round((correct_answers / total_questions * 100), 1) if total_questions > 0 else 0
        },
        'today': get_period_stats(current_user.id, today),
        'week': get_period_stats(current_user.id, this_week),
        'month': get_period_stats(current_user.id, this_month)
    }
    
    # Chapter-wise performance
    chapter_stats = db.session.query(
        Chapter.name,
        Chapter.subject,
        func.count(PracticeRecord.id).label('total'),
        func.sum(func.cast(PracticeRecord.is_correct, db.Integer)).label('correct')
    ).join(
        Question, Chapter.id == Question.section_id
    ).join(
        PracticeRecord, Question.id == PracticeRecord.question_id
    ).filter(
        PracticeRecord.user_id == current_user.id
    ).group_by(Chapter.id, Chapter.name, Chapter.subject).all()
    
    chapters = []
    for stat in chapter_stats:
        chapters.append({
            'name': stat.name,
            'subject': stat.subject,
            'total': stat.total,
            'correct': stat.correct or 0,
            'accuracy': round((stat.correct or 0) / stat.total * 100, 1) if stat.total > 0 else 0
        })
    
    return render_template('main/statistics.html', stats=stats, chapters=chapters)

def get_period_stats(user_id, start_date):
    """Get statistics for a specific period"""
    if isinstance(start_date, datetime):
        records = PracticeRecord.query.filter(
            PracticeRecord.user_id == user_id,
            PracticeRecord.attempted_at >= start_date
        ).all()
    else:  # date object (for today)
        records = PracticeRecord.query.filter(
            PracticeRecord.user_id == user_id,
            func.date(PracticeRecord.attempted_at) == start_date
        ).all()
    
    total = len(records)
    correct = sum(1 for r in records if r.is_correct)
    
    return {
        'questions': total,
        'correct': correct,
        'accuracy': round((correct / total * 100), 1) if total > 0 else 0
    }