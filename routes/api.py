"""
API routes for UEC125 Learning Platform
RESTful APIs for frontend interactions and mobile apps
"""

from flask import Blueprint, request, jsonify, current_app
from flask_login import login_required, current_user
from sqlalchemy import func, desc, and_
from datetime import datetime, timedelta
import json

from models import db, Question, Chapter, Section, PracticeRecord, StudySession, UserSettings
from utils.ai_helper import get_ai_feedback, get_step_by_step_solution, get_similar_questions
from utils.validators import validate_search_query

api_bp = Blueprint('api', __name__)

@api_bp.route('/chapters', methods=['GET'])
@login_required
def get_chapters():
    """Get all chapters grouped by subject and grade"""
    try:
        chapters = db.session.query(Chapter).order_by(
            Chapter.subject, Chapter.grade, Chapter.name
        ).all()
        
        # Group chapters by subject and grade
        grouped_chapters = {}
        for chapter in chapters:
            key = f"{chapter.subject}_{chapter.grade}"
            if key not in grouped_chapters:
                grouped_chapters[key] = []
            
            grouped_chapters[key].append({
                'id': chapter.id,
                'name': chapter.name,
                'subject': chapter.subject,
                'grade': chapter.grade
            })
        
        return jsonify(grouped_chapters)
    
    except Exception as e:
        current_app.logger.error(f"Error getting chapters: {e}")
        return jsonify({'error': 'Failed to get chapters'}), 500

@api_bp.route('/question-count', methods=['POST'])
@login_required
def get_question_count():
    """Get count of questions matching the filter criteria"""
    try:
        filters = request.get_json()
        
        # Build query
        query = db.session.query(Question).join(Section).join(Chapter)
        
        # Apply filters
        if filters.get('subjects'):
            subjects = [s for s in filters['subjects'] if s]
            if subjects:
                query = query.filter(Chapter.subject.in_(subjects))
        
        if filters.get('grades'):
            grades = [g for g in filters['grades'] if g]
            if grades:
                query = query.filter(Chapter.grade.in_(grades))
        
        if filters.get('years'):
            years = [y for y in filters['years'] if y and y != 'all']
            if years:
                query = query.filter(Question.year.in_(years))
        
        if filters.get('chapters'):
            chapters = [c for c in filters['chapters'] if c]
            if chapters:
                query = query.filter(Chapter.id.in_(chapters))
        
        # Get count
        count = query.count()
        
        return jsonify({'count': count})
    
    except Exception as e:
        current_app.logger.error(f"Error getting question count: {e}")
        return jsonify({'error': 'Failed to get question count', 'count': 0}), 500

@api_bp.route('/questions/search', methods=['GET'])
@login_required
def search_questions():
    """Search questions with filters"""
    try:
        # Get search parameters
        query = request.args.get('q', '').strip()
        subject = request.args.get('subject')
        grade = request.args.get('grade')
        year = request.args.get('year')
        question_type = request.args.get('type')
        page = request.args.get('page', 1, type=int)
        per_page = min(request.args.get('per_page', 20, type=int), 100)
        
        # Build query
        questions_query = db.session.query(Question).join(Section).join(Chapter)
        
        # Apply filters
        if query and validate_search_query(query):
            questions_query = questions_query.filter(
                Question.question_text.contains(query)
            )
        
        if subject:
            questions_query = questions_query.filter(Chapter.subject == subject)
        
        if grade:
            questions_query = questions_query.filter(Chapter.grade == grade)
        
        if year:
            questions_query = questions_query.filter(Question.year == year)
        
        if question_type:
            questions_query = questions_query.filter(Question.question_type == question_type)
        
        # Pagination
        pagination = questions_query.paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        questions = []
        for q in pagination.items:
            questions.append({
                'id': q.id,
                'question_text': q.question_text,
                'question_type': q.question_type,
                'year': q.year,
                'options': q.get_options() if q.question_type == '选择题' else None,
                'chapter': {
                    'name': q.section.chapter.name,
                    'subject': q.section.chapter.subject,
                    'grade': q.section.chapter.grade
                }
            })
        
        return jsonify({
            'success': True,
            'questions': questions,
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total': pagination.total,
                'pages': pagination.pages,
                'has_next': pagination.has_next,
                'has_prev': pagination.has_prev
            }
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@api_bp.route('/questions/<int:question_id>', methods=['GET'])
@login_required
def get_question(question_id):
    """Get single question details"""
    try:
        question = Question.query.get_or_404(question_id)
        
        # Check if user has attempted this question
        user_record = PracticeRecord.query.filter_by(
            user_id=current_user.id,
            question_id=question_id
        ).first()
        
        return jsonify({
            'success': True,
            'question': {
                'id': question.id,
                'question_text': question.question_text,
                'question_type': question.question_type,
                'year': question.year,
                'options': question.get_options() if question.question_type == '选择题' else None,
                'answer': question.answer if user_record else None,  # Only show if attempted
                'explanation': question.explanation if user_record else None,
                'chapter': {
                    'name': question.section.chapter.name,
                    'subject': question.section.chapter.subject,
                    'grade': question.section.chapter.grade
                },
                'user_record': {
                    'attempted': bool(user_record),
                    'is_correct': user_record.is_correct if user_record else None,
                    'answer_given': user_record.answer_given if user_record else None,
                    'attempted_at': user_record.attempted_at.isoformat() if user_record else None
                }
            }
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@api_bp.route('/questions/<int:question_id>/ai-solution', methods=['GET'])
@login_required
def get_ai_solution(question_id):
    """Get AI-powered step-by-step solution"""
    try:
        question = Question.query.get_or_404(question_id)
        
        # Check if user has attempted the question
        user_record = PracticeRecord.query.filter_by(
            user_id=current_user.id,
            question_id=question_id
        ).first()
        
        if not user_record:
            return jsonify({
                'success': False,
                'error': '请先尝试回答该题目'
            }), 403
        
        # Get AI solution
        solution = get_step_by_step_solution(question.question_text)
        
        if solution:
            return jsonify({
                'success': True,
                'solution': solution
            })
        else:
            return jsonify({
                'success': False,
                'error': 'AI解答服务暂时不可用'
            }), 503
            
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@api_bp.route('/questions/<int:question_id>/similar', methods=['GET'])
@login_required
def get_similar_questions_api(question_id):
    """Get similar questions using AI"""
    try:
        question = Question.query.get_or_404(question_id)
        difficulty = request.args.get('difficulty', 'same')
        
        similar_questions = get_similar_questions(question.question_text, difficulty)
        
        return jsonify({
            'success': True,
            'similar_questions': similar_questions
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@api_bp.route('/practice/submit', methods=['POST'])
@login_required
def submit_practice_answer():
    """Submit practice answer via API"""
    try:
        data = request.get_json() or request.form.to_dict()
        
        question_id = int(data.get('question_id'))
        answer = data.get('answer', '').strip()
        time_spent = int(data.get('time_spent', 0))
        session_id = data.get('session_id')
        
        question = Question.query.get_or_404(question_id)
        
        # Determine correctness
        is_correct = False
        if question.question_type == '选择题':
            is_correct = answer.upper() == (question.answer or '').upper()
        
        # Save record
        record = PracticeRecord(
            user_id=current_user.id,
            question_id=question_id,
            is_correct=is_correct,
            answer_given=answer,
            time_spent=time_spent,
            session_id=session_id
        )
        
        db.session.add(record)
        db.session.commit()
        
        # Get AI feedback for open-ended questions
        ai_feedback = None
        if question.question_type == '作答题':
            ai_feedback = get_ai_feedback(question.question_text, answer, question.answer)
        
        return jsonify({
            'success': True,
            'is_correct': is_correct,
            'correct_answer': question.answer if question.question_type == '选择题' else None,
            'explanation': question.explanation,
            'ai_feedback': ai_feedback
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@api_bp.route('/user/stats', methods=['GET'])
@login_required
def get_user_stats():
    """Get user statistics"""
    try:
        period = request.args.get('period', '30')  # days
        days_back = int(period)
        start_date = datetime.utcnow() - timedelta(days=days_back)
        
        # Basic stats
        total_records = PracticeRecord.query.filter_by(user_id=current_user.id)
        period_records = total_records.filter(PracticeRecord.attempted_at >= start_date)
        
        total_questions = total_records.count()
        period_questions = period_records.count()
        
        total_correct = total_records.filter_by(is_correct=True).count()
        period_correct = period_records.filter_by(is_correct=True).count()
        
        # Subject breakdown
        subject_stats = db.session.query(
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
            PracticeRecord.user_id == current_user.id,
            PracticeRecord.attempted_at >= start_date
        ).group_by(Chapter.subject).all()
        
        subjects = {}
        for stat in subject_stats:
            subjects[stat.subject] = {
                'total': stat.total,
                'correct': stat.correct or 0,
                'accuracy': round((stat.correct or 0) / stat.total * 100, 1) if stat.total > 0 else 0
            }
        
        return jsonify({
            'success': True,
            'stats': {
                'total': {
                    'questions': total_questions,
                    'correct': total_correct,
                    'accuracy': round(total_correct / total_questions * 100, 1) if total_questions > 0 else 0
                },
                'period': {
                    'days': days_back,
                    'questions': period_questions,
                    'correct': period_correct,
                    'accuracy': round(period_correct / period_questions * 100, 1) if period_questions > 0 else 0
                },
                'subjects': subjects
            }
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@api_bp.route('/user/progress', methods=['GET'])
@login_required
def get_user_progress():
    """Get user progress by chapter"""
    try:
        user_grade = current_user.grade
        grade_level = user_grade.split('上')[0] if '上' in user_grade else user_grade.split('下')[0]
        
        # Get chapters for user's grade
        chapters = Chapter.query.filter_by(grade=grade_level).all()
        
        progress_data = []
        for chapter in chapters:
            # Get questions count
            total_questions = db.session.query(Question).join(Section).filter(
                Section.chapter_id == chapter.id
            ).count()
            
            # Get user's attempts
            attempted = db.session.query(PracticeRecord).join(Question).join(Section).filter(
                Section.chapter_id == chapter.id,
                PracticeRecord.user_id == current_user.id
            ).count()
            
            # Get correct answers
            correct = db.session.query(PracticeRecord).join(Question).join(Section).filter(
                Section.chapter_id == chapter.id,
                PracticeRecord.user_id == current_user.id,
                PracticeRecord.is_correct == True
            ).count()
            
            progress_data.append({
                'chapter_id': chapter.id,
                'chapter_name': chapter.name,
                'subject': chapter.subject,
                'total_questions': total_questions,
                'attempted': attempted,
                'correct': correct,
                'progress': round(attempted / total_questions * 100, 1) if total_questions > 0 else 0,
                'accuracy': round(correct / attempted * 100, 1) if attempted > 0 else 0
            })
        
        return jsonify({
            'success': True,
            'progress': progress_data
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@api_bp.route('/filters/options', methods=['GET'])
@login_required
def get_filter_options():
    """Get available filter options"""
    try:
        subjects = db.session.query(Chapter.subject).distinct().all()
        grades = db.session.query(Chapter.grade).distinct().all()
        years = db.session.query(Question.year).distinct().order_by(Question.year.desc()).all()
        question_types = db.session.query(Question.question_type).distinct().all()
        
        return jsonify({
            'success': True,
            'options': {
                'subjects': [s[0] for s in subjects],
                'grades': [g[0] for g in grades],
                'years': [y[0] for y in years],
                'question_types': [t[0] for t in question_types]
            }
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@api_bp.route('/user/settings', methods=['GET', 'POST'])
@login_required
def user_settings():
    """Get or update user settings"""
    try:
        settings = current_user.settings
        if not settings:
            settings = UserSettings(user_id=current_user.id)
            db.session.add(settings)
            db.session.commit()
        
        if request.method == 'GET':
            return jsonify({
                'success': True,
                'settings': {
                    'theme': settings.theme,
                    'language': settings.language,
                    'notifications_enabled': settings.notifications_enabled,
                    'privacy_level': settings.privacy_level,
                    'preferred_subjects': settings.get_preferred_subjects()
                }
            })
        
        else:  # POST
            data = request.get_json() or request.form.to_dict()
            
            if 'theme' in data:
                settings.theme = data['theme']
            if 'notifications_enabled' in data:
                settings.notifications_enabled = bool(data['notifications_enabled'])
            if 'privacy_level' in data:
                settings.privacy_level = data['privacy_level']
            if 'preferred_subjects' in data:
                settings.set_preferred_subjects(data['preferred_subjects'])
            
            settings.updated_at = datetime.utcnow()
            db.session.commit()
            
            return jsonify({
                'success': True,
                'message': '设置已更新'
            })
            
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# Error handlers for API
@api_bp.errorhandler(404)
def api_not_found(error):
    return jsonify({'success': False, 'error': 'API endpoint not found'}), 404

@api_bp.errorhandler(500)
def api_server_error(error):
    return jsonify({'success': False, 'error': 'Internal server error'}), 500