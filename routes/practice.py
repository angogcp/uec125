"""
Practice routes for UEC125 Learning Platform
Question filtering, practice sessions, and answer submission
"""

import json
import os
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, session, current_app
from flask_login import login_required, current_user
from sqlalchemy import and_, or_, func
from datetime import datetime
from werkzeug.utils import secure_filename

from models import db, Question, Chapter, Section, PracticeRecord, StudySession, FileUpload
from utils.validators import validate_file_upload, sanitize_filename
from utils.ocr_processor import process_uploaded_file
from utils.ai_helper import get_ai_feedback

practice_bp = Blueprint('practice', __name__)

@practice_bp.route('/')
@login_required
def index():
    """Practice home - show filtering options"""
    # Get available filters
    subjects = db.session.query(Chapter.subject).distinct().all()
    subjects = [s[0] for s in subjects if s[0]]
    
    grades = db.session.query(Chapter.grade).distinct().all()
    grades = [g[0] for g in grades if g[0]]
    
    years = db.session.query(Question.year).distinct().order_by(Question.year.desc()).all()
    years = [y[0] for y in years if y[0]]
    
    question_types = db.session.query(Question.question_type).distinct().all()
    question_types = [t[0] for t in question_types if t[0]]
    
    # Get chapters grouped by subject and grade
    chapters = db.session.query(Chapter).order_by(Chapter.subject, Chapter.grade, Chapter.name).all()
    
    # Group chapters for easier template rendering
    grouped_chapters = {}
    for chapter in chapters:
        subject = chapter.subject
        grade = chapter.grade
        
        if subject not in grouped_chapters:
            grouped_chapters[subject] = {}
        if grade not in grouped_chapters[subject]:
            grouped_chapters[subject][grade] = []
        
        grouped_chapters[subject][grade].append(chapter)
    
    # Get user statistics
    user_stats = get_user_practice_stats(current_user.id)
    
    return render_template('practice/index.html',
                         subjects=subjects,
                         grades=grades,
                         years=years,
                         question_types=question_types,
                         grouped_chapters=grouped_chapters,
                         user_stats=user_stats)

def get_user_practice_stats(user_id):
    """Get comprehensive practice statistics for user"""
    records = PracticeRecord.query.filter_by(user_id=user_id).all()
    
    if not records:
        return None
    
    total_questions = len(records)
    correct_answers = sum(1 for r in records if r.is_correct)
    incorrect_answers = total_questions - correct_answers
    total_time_seconds = sum(r.time_spent for r in records if r.time_spent)
    total_hours = round(total_time_seconds / 3600, 1)
    accuracy = round((correct_answers / total_questions) * 100, 1) if total_questions > 0 else 0
    
    return {
        'total_questions': total_questions,
        'correct_answers': correct_answers,
        'incorrect_answers': incorrect_answers,
        'accuracy': accuracy,
        'total_hours': total_hours
    }

@practice_bp.route('/get_chapters')
@login_required
def get_chapters():
    """Get chapters data for AJAX requests"""
    try:
        chapters = db.session.query(Chapter).order_by(Chapter.subject, Chapter.grade, Chapter.name).all()
        
        # Group chapters by subject-grade
        grouped_chapters = {}
        for chapter in chapters:
            key = f"{chapter.subject}-{chapter.grade}"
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
        print(f"Error getting chapters: {e}")
        return jsonify({}), 500

@practice_bp.route('/count_questions', methods=['POST'])
@login_required
def count_questions():
    """Count questions based on filters for AJAX requests"""
    try:
        # Get filter parameters
        subjects = request.form.getlist('subjects')
        grades = request.form.getlist('grades')
        years = request.form.getlist('years')
        question_types = request.form.getlist('question_types')
        chapter_ids = request.form.getlist('chapters')
        
        # Build query
        query = db.session.query(Question)
        
        # Apply filters
        if subjects or grades or chapter_ids:
            # Join with chapters if filtering by subject/grade/chapter
            if subjects or grades:
                query = query.join(Section).join(Chapter)
                
                if subjects:
                    query = query.filter(Chapter.subject.in_(subjects))
                if grades:
                    query = query.filter(Chapter.grade.in_(grades))
            
            if chapter_ids:
                # Filter by specific chapters
                chapter_ids = [int(id) for id in chapter_ids if id.isdigit()]
                if chapter_ids:
                    query = query.join(Section).join(Chapter).filter(Chapter.id.in_(chapter_ids))
        
        # Filter by years
        if years:
            # Convert years to strings to match database format
            year_strings = [str(year) for year in years]
            query = query.filter(Question.year.in_(year_strings))
        
        # Filter by question types
        if question_types:
            query = query.filter(Question.question_type.in_(question_types))
        
        # Count questions
        count = query.count()
        
        return jsonify({'count': count})
    except Exception as e:
        print(f"Error counting questions: {e}")
        return jsonify({'count': 0}), 500

@practice_bp.route('/ocr_process', methods=['POST'])
@login_required
def ocr_process():
    """Process uploaded file for OCR"""
    try:
        if 'file' not in request.files:
            return jsonify({'success': False, 'message': '没有上传文件'})
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'success': False, 'message': '没有选择文件'})
        
        # Validate file type
        allowed_extensions = {'png', 'jpg', 'jpeg', 'pdf', 'heic'}
        if not ('.' in file.filename and file.filename.rsplit('.', 1)[1].lower() in allowed_extensions):
            return jsonify({'success': False, 'message': '不支持的文件格式'})
        
        # Save uploaded file temporarily
        filename = secure_filename(file.filename)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"{timestamp}_{filename}"
        filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
        
        # Ensure upload directory exists
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        file.save(filepath)
        
        try:
            # Process with OCR
            extracted_text = process_uploaded_file(filepath)
            
            # Clean up temporary file
            os.remove(filepath)
            
            if extracted_text:
                return jsonify({
                    'success': True,
                    'extracted_text': extracted_text,
                    'message': 'OCR识别成功'
                })
            else:
                return jsonify({
                    'success': False,
                    'message': '无法从图片中识别出文字，请确保图片清晰且包含文字内容'
                })
                
        except Exception as e:
            # Clean up temporary file on error
            if os.path.exists(filepath):
                os.remove(filepath)
            raise e
            
    except Exception as e:
        print(f"OCR processing error: {e}")
        return jsonify({
            'success': False,
            'message': 'OCR处理过程中出错，请重试'
        })

@practice_bp.route('/start', methods=['POST'])
@login_required
def start_session():
    """Start a new practice session with filters"""
    try:
        print(f"Starting practice session for user: {current_user.username}")
        
        # Get filter parameters
        filters = {
            'subjects': request.form.getlist('subjects'),
            'grades': request.form.getlist('grades'),
            'years': request.form.getlist('years'),
            'question_types': request.form.getlist('question_types'),
            'chapters': request.form.getlist('chapters')
        }
        
        practice_mode = request.form.get('practice_mode', 'sequential')
        time_limit = request.form.get('time_limit', type=int, default=30)
        question_count = request.form.get('question_count', type=int, default=10)
        difficulty = request.form.get('difficulty', '')
        
        print(f"Filters: {filters}")
        print(f"Mode: {practice_mode}, Time: {time_limit}, Count: {question_count}")
        
        # Handle "all" values and empty selections
        if 'all' in filters['years']:
            filters['years'] = []
        if 'all' in filters['question_types']:
            filters['question_types'] = []
        
        # If no subjects selected, use all available
        if not filters['subjects']:
            all_subjects = db.session.query(Chapter.subject).distinct().all()
            filters['subjects'] = [s[0] for s in all_subjects if s[0]]
            print(f"No subjects selected, using all: {filters['subjects']}")
        
        # If no grades selected, use all available
        if not filters['grades']:
            all_grades = db.session.query(Chapter.grade).distinct().all()
            filters['grades'] = [g[0] for g in all_grades if g[0]]
            print(f"No grades selected, using all: {filters['grades']}")
        
        # Build query based on filters
        query = db.session.query(Question).join(Section).join(Chapter)
        
        # Apply filters
        if filters['subjects']:
            query = query.filter(Chapter.subject.in_(filters['subjects']))
        if filters['grades']:
            query = query.filter(Chapter.grade.in_(filters['grades']))
        if filters['years']:
            query = query.filter(Question.year.in_(filters['years']))
        if filters['question_types']:
            query = query.filter(Question.question_type.in_(filters['question_types']))
        if filters['chapters']:
            chapter_ids = [int(c) for c in filters['chapters'] if c.isdigit()]
            if chapter_ids:
                query = query.filter(Chapter.id.in_(chapter_ids))
        if difficulty:
            query = query.filter(Question.difficulty == difficulty)
        
        # Get questions with limit handling
        if question_count == 0:  # All questions
            if practice_mode == 'random':
                questions = query.order_by(func.random()).all()
            else:
                questions = query.order_by(Question.id).all()
        else:  # Limited number
            if practice_mode == 'random':
                # For random mode, get random questions
                questions = query.order_by(func.random()).limit(question_count).all()
            else:
                # For sequential mode, ensure we get diverse question content
                # Get questions grouped by text to avoid duplicates
                all_questions = query.all()
                
                # Group questions by question text to get unique content
                unique_questions = {}
                for q in all_questions:
                    text_key = q.question_text[:50]  # Use first 50 chars as key
                    if text_key not in unique_questions:
                        unique_questions[text_key] = q
                
                # Take the requested number of unique questions
                unique_list = list(unique_questions.values())
                questions = unique_list[:question_count] if len(unique_list) >= question_count else unique_list
                
                print(f"Selected {len(questions)} unique questions from {len(all_questions)} total questions")
        
        print(f"Found {len(questions)} questions")
        
        if not questions:
            flash('没有找到符合条件的题目，请调整筛选条件。', 'warning')
            print("No questions found, redirecting back")
            return redirect(url_for('practice.index'))
        
        # Create study session
        study_session = StudySession(user_id=current_user.id)
        study_session.session_name = f"练习 - {datetime.now().strftime('%Y-%m-%d %H:%M')}"
        study_session.set_filters(filters)
        study_session.total_questions = len(questions)
        
        db.session.add(study_session)
        db.session.flush()
        
        print(f"Created study session: {study_session.id}")
        
        # Store session data
        session['current_session_id'] = study_session.id
        session['question_ids'] = [q.id for q in questions]
        session['current_question_index'] = 0
        session['session_start_time'] = datetime.utcnow().timestamp()
        session['time_limit_minutes'] = time_limit
        
        print(f"Session data stored: {session.get('current_session_id')}")
        
        db.session.commit()
        
        print("Redirecting to question page")
        return redirect(url_for('practice.question'))
        
    except Exception as e:
        print(f"Error starting session: {e}")
        import traceback
        traceback.print_exc()
        db.session.rollback()
        flash('启动练习会话时出错，请重试', 'error')
        return redirect(url_for('practice.index'))

@practice_bp.route('/question')
@login_required
def question():
    """Display current question"""
    try:
        # Debug logging
        print(f"Question route called by user: {current_user.username}")
        
        # Get session data
        session_id = session.get('current_session_id')
        question_ids = session.get('question_ids', [])
        current_index = session.get('current_question_index', 0)
        
        print(f"Session data - ID: {session_id}, Questions: {len(question_ids)}, Index: {current_index}")
        
        if not session_id or not question_ids or current_index >= len(question_ids):
            print("Invalid session data, redirecting to practice index")
            flash('练习会话已结束或无效，请重新开始练习。', 'warning')
            return redirect(url_for('practice.index'))
        
        # Get current question
        question_id = question_ids[current_index]
        question = Question.query.get(question_id)
        
        if not question:
            print(f"Question {question_id} not found")
            flash('题目不存在，请重新开始练习。', 'error')
            return redirect(url_for('practice.index'))
        
        print(f"Displaying question ID: {question.id}, Index: {current_index}, Text: {question.question_text[:50]}...")
        
        # Calculate time remaining
        start_time = session.get('session_start_time')
        time_limit = session.get('time_limit_minutes', 30)
        if start_time:
            elapsed_seconds = int(datetime.utcnow().timestamp() - start_time)
            total_seconds = time_limit * 60 if time_limit > 0 else 3600  # Default 1 hour if no limit
            remaining_seconds = max(0, total_seconds - elapsed_seconds)
        else:
            remaining_seconds = time_limit * 60 if time_limit > 0 else 3600
        
        # Get progress stats
        study_session = StudySession.query.get(session_id)
        answered_count = PracticeRecord.query.filter_by(session_id=session_id).count()
        skipped_count = 0  # TODO: Track skipped questions
        remaining_count = len(question_ids) - current_index - 1
        
        return render_template('practice/question.html',
                             question=question,
                             current_index=current_index,
                             total_questions=len(question_ids),
                             session_id=session_id,
                             time_remaining_seconds=remaining_seconds,
                             time_remaining=f"{remaining_seconds//60:02d}:{remaining_seconds%60:02d}",
                             answered_count=answered_count,
                             skipped_count=skipped_count,
                             remaining_count=remaining_count)
                             
    except Exception as e:
        print(f"Error displaying question: {e}")
        import traceback
        traceback.print_exc()
        flash('显示题目时出错，请重新开始练习。', 'error')
        return redirect(url_for('practice.index'))

@practice_bp.route('/submit_answer', methods=['POST'])
@login_required
def submit_answer():
    """Submit answer for current question"""
    try:
        question_id = request.form.get('question_id', type=int)
        session_id = request.form.get('session_id', type=int)
        user_answer = request.form.get('answer', '').strip()
        
        if not question_id or not session_id or not user_answer:
            return jsonify({'success': False, 'message': '缺少必要参数'})
        
        question = Question.query.get(question_id)
        if not question:
            return jsonify({'success': False, 'message': '题目不存在'})
        
        # Check if correct
        is_correct = user_answer.strip() == question.answer.strip()
        
        # Record the practice
        record = PracticeRecord(
            user_id=current_user.id,
            question_id=question_id,
            session_id=session_id,
            is_correct=is_correct,
            answer_given=user_answer,
            time_spent=30  # TODO: Calculate actual time spent
        )
        
        db.session.add(record)
        
        # Update session stats
        study_session = StudySession.query.get(session_id)
        if study_session:
            if is_correct:
                study_session.correct_answers += 1
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'is_correct': is_correct,
            'correct_answer': question.answer,
            'user_answer': user_answer,
            'explanation': question.explanation
        })
        
    except Exception as e:
        print(f"Error submitting answer: {e}")
        db.session.rollback()
        return jsonify({'success': False, 'message': '提交答案时出错'})

@practice_bp.route('/get_chapters_filtered', methods=['POST'])
@login_required
def get_chapters_filtered():
    """Get chapters based on selected subjects and grades (alternative endpoint)"""
    try:
        data = request.get_json()
        subjects = data.get('subjects', [])
        grades = data.get('grades', [])
        
        if not subjects or not grades:
            return jsonify({'success': True, 'chapters': []})
        
        chapters = Chapter.query.filter(
            Chapter.subject.in_(subjects),
            Chapter.grade.in_(grades)
        ).order_by(Chapter.subject, Chapter.grade, Chapter.name).all()
        
        chapter_data = []
        for chapter in chapters:
            chapter_data.append({
                'id': chapter.id,
                'name': chapter.name,
                'subject': chapter.subject,
                'grade': chapter.grade
            })
        
        return jsonify({'success': True, 'chapters': chapter_data})
        
    except Exception as e:
        print(f"Error fetching chapters: {e}")
        return jsonify({'success': False, 'message': '获取章节失败'})

@practice_bp.route('/upload_answer', methods=['POST'])
@login_required
def skip_question():
    """Skip current question"""
    try:
        data = request.get_json()
        question_id = data.get('question_id')
        session_id = data.get('session_id')
        
        # TODO: Record skipped question
        
        return jsonify({'success': True})
        
    except Exception as e:
        print(f"Error skipping question: {e}")
        return jsonify({'success': False, 'message': '跳过题目时出错'})

@practice_bp.route('/next_question')
@login_required
def next_question():
    """Move to next question"""
    try:
        current_index = session.get('current_question_index', 0)
        question_ids = session.get('question_ids', [])
        
        print(f"Next question: current_index={current_index}, total_questions={len(question_ids)}")
        
        if current_index < len(question_ids) - 1:
            # Increment the question index
            new_index = current_index + 1
            session['current_question_index'] = new_index
            session.permanent = True  # Ensure session persists
            print(f"Moving from question {current_index} to {new_index}")
            print(f"Question IDs available: {question_ids}")
            print(f"Next question ID will be: {question_ids[new_index] if new_index < len(question_ids) else 'END'}")
            return redirect(url_for('practice.question'))
        else:
            # End of session
            print("Reached end of questions, ending session")
            return redirect(url_for('practice.end_session'))
            
    except Exception as e:
        print(f"Error moving to next question: {e}")
        import traceback
        traceback.print_exc()
        flash('跳转到下一题时出错', 'error')
        return redirect(url_for('practice.index'))

@practice_bp.route('/end_session')
@login_required
def end_session():
    """End current practice session"""
    try:
        session_id = session.get('current_session_id')
        if session_id:
            study_session = StudySession.query.get(session_id)
            if study_session and not study_session.completed_at:
                study_session.completed_at = datetime.utcnow()
                
                # Calculate total time
                start_time = session.get('session_start_time')
                if start_time:
                    study_session.total_time = int(datetime.utcnow().timestamp() - start_time)
                
                db.session.commit()
        
        # Clear session data
        session.pop('current_session_id', None)
        session.pop('question_ids', None)
        session.pop('current_question_index', None)
        session.pop('session_start_time', None)
        session.pop('time_limit_minutes', None)
        
        return render_template('practice/results.html', session_id=session_id)
        
    except Exception as e:
        print(f"Error ending session: {e}")
        return redirect(url_for('practice.index'))

@practice_bp.route('/get_ai_hint', methods=['POST'])
@login_required
def get_ai_hint():
    """Get AI hint for current question"""
    try:
        data = request.get_json()
        question_id = data.get('question_id')
        question_text = data.get('question_text', '')
        
        # TODO: Integrate with AI service (DeepSeek)
        # For now, return a simple hint
        hint = f"提示：仔细阅读题目，思考相关的基础概念和公式。这道题考查的是基础知识的应用。"
        
        return jsonify({
            'success': True,
            'hint': hint
        })
        
    except Exception as e:
        print(f"Error getting AI hint: {e}")
        return jsonify({'success': False, 'message': 'AI提示暂时不可用'})

@practice_bp.route('/review_session/<int:session_id>')
@login_required
def review_session(session_id):
    """Review a completed practice session"""
    try:
        # Get the session
        study_session = StudySession.query.filter_by(
            id=session_id, 
            user_id=current_user.id
        ).first()
        
        if not study_session:
            flash('练习会话不存在', 'error')
            return redirect(url_for('practice.history'))
        
        # Get practice records for this session
        records = PracticeRecord.query.filter_by(session_id=session_id).all()
        
        # Calculate session statistics
        total_questions = len(records)
        correct_answers = sum(1 for r in records if r.is_correct)
        accuracy = round((correct_answers / total_questions) * 100, 1) if total_questions > 0 else 0
        
        session_stats = {
            'total_questions': total_questions,
            'correct_answers': correct_answers,
            'wrong_answers': total_questions - correct_answers,
            'accuracy': accuracy,
            'total_time': study_session.total_time or 0
        }
        
        return render_template('practice/review_session.html',
                             session=study_session,
                             records=records,
                             stats=session_stats)
        
    except Exception as e:
        print(f"Error reviewing session: {e}")
        flash('查看练习会话时出错', 'error')
        return redirect(url_for('practice.history'))

@practice_bp.route('/history')
@login_required
def history():
    """Show practice history"""
    try:
        # Get user's practice sessions
        sessions = StudySession.query.filter_by(user_id=current_user.id).order_by(
            StudySession.started_at.desc()
        ).all()
        
        # Get recent practice records
        recent_records = PracticeRecord.query.filter_by(user_id=current_user.id).order_by(
            PracticeRecord.attempted_at.desc()
        ).limit(20).all()
        
        return render_template('practice/history.html', 
                             sessions=sessions,
                             recent_records=recent_records)
        
    except Exception as e:
        print(f"Error getting practice history: {e}")
        flash('获取练习历史时出错', 'error')
        return redirect(url_for('main.dashboard'))

@practice_bp.route('/upload_answer', methods=['POST'])
@login_required
def upload_answer():
    """Upload image file for OCR processing"""
    try:
        if 'file' not in request.files:
            return jsonify({'success': False, 'message': '没有选择文件'})
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'success': False, 'message': '没有选择文件'})
        
        question_id = request.form.get('question_id', type=int)
        if not question_id:
            return jsonify({'success': False, 'message': '题目ID无效'})
        
        # Validate file
        if not validate_file_upload(file):
            return jsonify({'success': False, 'message': '文件格式不支持，请上传图片文件'})
        
        # Save file temporarily
        filename = secure_filename(file.filename)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        safe_filename = f"{timestamp}_{filename}"
        
        upload_folder = current_app.config['UPLOAD_FOLDER']
        if not os.path.exists(upload_folder):
            os.makedirs(upload_folder)
        
        filepath = os.path.join(upload_folder, safe_filename)
        file.save(filepath)
        
        # Process with OCR
        ocr_content = process_uploaded_file(filepath)
        
        # Save file record
        file_record = FileUpload(
            user_id=current_user.id,
            question_id=question_id,
            original_filename=filename,
            stored_filename=safe_filename,
            file_size=os.path.getsize(filepath),
            file_type=file.content_type or 'image/jpeg',
            ocr_content=ocr_content
        )
        db.session.add(file_record)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'OCR识别完成',
            'ocr_content': ocr_content,
            'file_id': file_record.id
        })
        
    except Exception as e:
        print(f"Error uploading file: {e}")
        db.session.rollback()
        return jsonify({'success': False, 'message': '文件上传失败，请重试'})


