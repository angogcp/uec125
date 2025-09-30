"""
Dashboard routes for UEC125 Learning Platform
Analytics, progress tracking, and reporting
"""

from flask import Blueprint, render_template, request, jsonify, redirect, url_for
from flask_login import login_required, current_user
from sqlalchemy import func, desc, and_
from datetime import datetime, timedelta
import json

from models import db, Question, Chapter, PracticeRecord, StudySession, UserSettings
from utils.ai_helper import get_concept_explanation

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('/')
@login_required
def index():
    """Main dashboard redirect"""
    return redirect(url_for('main.dashboard'))

@dashboard_bp.route('/analytics')
@login_required
def analytics():
    """Detailed analytics page"""
    # Time period filter
    period = request.args.get('period', '30')  # days
    days_back = int(period)
    start_date = datetime.utcnow() - timedelta(days=days_back)
    
    # Basic statistics
    total_questions = PracticeRecord.query.filter_by(user_id=current_user.id).count()
    correct_answers = PracticeRecord.query.filter_by(
        user_id=current_user.id, is_correct=True
    ).count()
    
    overall_accuracy = round((correct_answers / total_questions * 100), 1) if total_questions > 0 else 0
    
    # Time-based performance
    daily_stats = db.session.query(
        func.date(PracticeRecord.attempted_at).label('date'),
        func.count(PracticeRecord.id).label('total'),
        func.sum(func.cast(PracticeRecord.is_correct, db.Integer)).label('correct')
    ).filter(
        PracticeRecord.user_id == current_user.id,
        PracticeRecord.attempted_at >= start_date
    ).group_by(func.date(PracticeRecord.attempted_at)).all()
    
    # Format for chart
    chart_data = []
    for stat in daily_stats:
        # Handle both datetime and string date objects safely
        try:
            if hasattr(stat.date, 'strftime'):
                formatted_date = stat.date.strftime('%Y-%m-%d')
            elif isinstance(stat.date, str):
                # If it's already a string, use as-is
                formatted_date = stat.date
            else:
                # Try to convert to string
                formatted_date = str(stat.date)
        except (AttributeError, TypeError) as e:
            print(f"Date formatting error in dashboard: {e}, type: {type(stat.date)}, value: {stat.date}")
            formatted_date = str(stat.date) if stat.date else 'Unknown'
            
        chart_data.append({
            'date': formatted_date,
            'total': stat.total,
            'correct': stat.correct or 0,
            'accuracy': round((stat.correct or 0) / stat.total * 100, 1) if stat.total > 0 else 0
        })
    
    # Subject performance
    subject_stats = db.session.query(
        Chapter.subject,
        func.count(PracticeRecord.id).label('total'),
        func.sum(func.cast(PracticeRecord.is_correct, db.Integer)).label('correct'),
        func.avg(PracticeRecord.time_spent).label('avg_time')
    ).join(
        Question, Chapter.id == Question.section_id  # Assuming section links to chapter
    ).join(
        PracticeRecord, Question.id == PracticeRecord.question_id
    ).filter(
        PracticeRecord.user_id == current_user.id,
        PracticeRecord.attempted_at >= start_date
    ).group_by(Chapter.subject).all()
    
    subjects = []
    for stat in subject_stats:
        subjects.append({
            'name': stat.subject,
            'total': stat.total,
            'correct': stat.correct or 0,
            'accuracy': round((stat.correct or 0) / stat.total * 100, 1) if stat.total > 0 else 0,
            'avg_time': round(stat.avg_time or 0, 1)
        })
    
    # Question type performance
    type_stats = db.session.query(
        Question.question_type,
        func.count(PracticeRecord.id).label('total'),
        func.sum(func.cast(PracticeRecord.is_correct, db.Integer)).label('correct')
    ).join(
        PracticeRecord, Question.id == PracticeRecord.question_id
    ).filter(
        PracticeRecord.user_id == current_user.id,
        PracticeRecord.attempted_at >= start_date
    ).group_by(Question.question_type).all()
    
    question_types = []
    for stat in type_stats:
        question_types.append({
            'type': stat.question_type,
            'total': stat.total,
            'correct': stat.correct or 0,
            'accuracy': round((stat.correct or 0) / stat.total * 100, 1) if stat.total > 0 else 0
        })
    
    # Recent sessions
    recent_sessions = StudySession.query.filter_by(
        user_id=current_user.id
    ).filter(
        StudySession.started_at >= start_date
    ).order_by(desc(StudySession.started_at)).limit(10).all()
    
    return render_template('dashboard/analytics.html',
                         period=period,
                         total_questions=total_questions,
                         overall_accuracy=overall_accuracy,
                         chart_data=chart_data,
                         subjects=subjects,
                         question_types=question_types,
                         recent_sessions=recent_sessions)

@dashboard_bp.route('/progress')
@login_required
def progress():
    """Progress tracking page"""
    # Get user's grade level for appropriate content
    user_grade = current_user.grade
    grade_level = user_grade.split('上')[0] if '上' in user_grade else user_grade.split('下')[0]
    
    # Get chapters for user's grade
    chapters = Chapter.query.filter_by(grade=grade_level).all()
    
    # Get user's performance per chapter
    chapter_progress = []
    for chapter in chapters:
        # Get questions for this chapter
        questions_in_chapter = db.session.query(Question).join(
            Section
        ).filter(Section.chapter_id == chapter.id).count()
        
        # Get attempted questions
        attempted = db.session.query(PracticeRecord).join(
            Question
        ).join(Section).filter(
            Section.chapter_id == chapter.id,
            PracticeRecord.user_id == current_user.id
        ).count()
        
        # Get correct answers
        correct = db.session.query(PracticeRecord).join(
            Question
        ).join(Section).filter(
            Section.chapter_id == chapter.id,
            PracticeRecord.user_id == current_user.id,
            PracticeRecord.is_correct == True
        ).count()
        
        progress = round((attempted / questions_in_chapter * 100), 1) if questions_in_chapter > 0 else 0
        accuracy = round((correct / attempted * 100), 1) if attempted > 0 else 0
        
        chapter_progress.append({
            'chapter': chapter,
            'total_questions': questions_in_chapter,
            'attempted': attempted,
            'correct': correct,
            'progress': progress,
            'accuracy': accuracy,
            'status': get_chapter_status(progress, accuracy)
        })
    
    return render_template('dashboard/progress.html', 
                         chapter_progress=chapter_progress,
                         user_grade=user_grade)

@dashboard_bp.route('/weak-areas')
@login_required
def weak_areas():
    """Identify and display weak areas"""
    # Find chapters with low accuracy
    weak_chapters = db.session.query(
        Chapter.id,
        Chapter.name,
        Chapter.subject,
        func.count(PracticeRecord.id).label('total'),
        func.sum(func.cast(PracticeRecord.is_correct, db.Integer)).label('correct')
    ).join(
        Section, Chapter.id == Section.chapter_id
    ).join(
        Question, Section.id == Question.section_id
    ).join(
        PracticeRecord, Question.id == PracticeRecord.question_id
    ).filter(
        PracticeRecord.user_id == current_user.id
    ).group_by(Chapter.id, Chapter.name, Chapter.subject).having(
        func.sum(func.cast(PracticeRecord.is_correct, db.Integer)) * 100.0 / func.count(PracticeRecord.id) < 70
    ).having(
        func.count(PracticeRecord.id) >= 5  # At least 5 attempts
    ).order_by(
        (func.sum(func.cast(PracticeRecord.is_correct, db.Integer)) * 100.0 / func.count(PracticeRecord.id)).asc()
    ).all()
    
    weak_areas = []
    for chapter in weak_chapters:
        accuracy = round((chapter.correct or 0) / chapter.total * 100, 1) if chapter.total > 0 else 0
        
        # Get recent mistakes in this chapter
        recent_mistakes = db.session.query(PracticeRecord, Question).join(
            Question
        ).join(Section).filter(
            Section.chapter_id == chapter.id,
            PracticeRecord.user_id == current_user.id,
            PracticeRecord.is_correct == False
        ).order_by(desc(PracticeRecord.attempted_at)).limit(3).all()
        
        weak_areas.append({
            'chapter_id': chapter.id,
            'name': chapter.name,
            'subject': chapter.subject,
            'total': chapter.total,
            'correct': chapter.correct or 0,
            'accuracy': accuracy,
            'recent_mistakes': recent_mistakes,
            'improvement_suggestion': get_improvement_suggestion(accuracy, chapter.name)
        })
    
    return render_template('dashboard/weak_areas.html', weak_areas=weak_areas)

@dashboard_bp.route('/study-plan')
@login_required
def study_plan():
    """Generate personalized study plan"""
    # Get user's performance data
    user_stats = get_user_performance_summary(current_user.id)
    
    # Generate study recommendations
    recommendations = generate_study_recommendations(user_stats)
    
    # Get user's schedule preferences
    settings = current_user.settings
    preferred_subjects = settings.get_preferred_subjects() if settings else ['数学']
    
    return render_template('dashboard/study_plan.html',
                         recommendations=recommendations,
                         preferred_subjects=preferred_subjects,
                         user_stats=user_stats)

@dashboard_bp.route('/reports')
@login_required
def reports():
    """Generate and display reports"""
    report_type = request.args.get('type', 'weekly')
    
    if report_type == 'weekly':
        report_data = generate_weekly_report(current_user.id)
    elif report_type == 'monthly':
        report_data = generate_monthly_report(current_user.id)
    else:
        report_data = generate_custom_report(current_user.id, request.args)
    
    return render_template('dashboard/reports.html',
                         report_type=report_type,
                         report_data=report_data)

# Helper functions

def get_chapter_status(progress, accuracy):
    """Determine chapter mastery status"""
    if progress < 20:
        return 'not-started'
    elif progress < 60:
        return 'in-progress'
    elif accuracy < 60:
        return 'needs-review'
    elif accuracy < 80:
        return 'good'
    else:
        return 'mastered'

def get_improvement_suggestion(accuracy, chapter_name):
    """Generate improvement suggestions"""
    if accuracy < 40:
        return f"建议回顾{chapter_name}的基础概念，多做练习题"
    elif accuracy < 60:
        return f"需要加强{chapter_name}的理解，重点练习错题"
    else:
        return f"继续保持，可以尝试更有挑战性的题目"

def get_user_performance_summary(user_id):
    """Get comprehensive user performance summary"""
    # This would be implemented with detailed analytics
    return {
        'overall_accuracy': 75.5,
        'total_questions': 150,
        'study_streak': 5,
        'weak_subjects': ['数学'],
        'strong_subjects': ['科学'],
        'recent_trend': 'improving'
    }

def generate_study_recommendations(user_stats):
    """Generate AI-powered study recommendations"""
    # This would integrate with AI service
    return [
        {
            'priority': 'high',
            'subject': '数学',
            'topic': '代数运算',
            'reason': '准确率较低，需要加强练习',
            'action': '每天练习10道相关题目'
        },
        {
            'priority': 'medium',
            'subject': '科学',
            'topic': '物理概念',
            'reason': '基础扎实，可以拓展难度',
            'action': '尝试综合应用题'
        }
    ]

def generate_weekly_report(user_id):
    """Generate weekly performance report"""
    week_ago = datetime.utcnow() - timedelta(days=7)
    
    records = PracticeRecord.query.filter(
        PracticeRecord.user_id == user_id,
        PracticeRecord.attempted_at >= week_ago
    ).all()
    
    return {
        'period': '过去7天',
        'total_questions': len(records),
        'correct_answers': sum(1 for r in records if r.is_correct),
        'study_days': len(set(r.attempted_at.date() for r in records)),
        'average_accuracy': round(sum(1 for r in records if r.is_correct) / len(records) * 100, 1) if records else 0
    }

def generate_monthly_report(user_id):
    """Generate monthly performance report"""
    month_ago = datetime.utcnow() - timedelta(days=30)
    
    records = PracticeRecord.query.filter(
        PracticeRecord.user_id == user_id,
        PracticeRecord.attempted_at >= month_ago
    ).all()
    
    return {
        'period': '过去30天',
        'total_questions': len(records),
        'correct_answers': sum(1 for r in records if r.is_correct),
        'study_days': len(set(r.attempted_at.date() for r in records)),
        'average_accuracy': round(sum(1 for r in records if r.is_correct) / len(records) * 100, 1) if records else 0
    }

def generate_custom_report(user_id, args):
    """Generate custom report based on parameters"""
    # Implementation for custom date ranges and filters
    return {
        'period': '自定义',
        'message': '自定义报告功能开发中'
    }