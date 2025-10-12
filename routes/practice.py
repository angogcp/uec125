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
    
    total_questions = Question.query.count()
    total_years = len(years)
    total_subjects = len(subjects)
    total_grades = len(grades)
    total_chapters = db.session.query(Chapter).count()
    
    return render_template('practice/index.html',
                         subjects=subjects,
                         grades=grades,
                         years=years,
                         question_types=question_types,
                         grouped_chapters=grouped_chapters,
                         user_stats=user_stats,
                         total_questions=total_questions,
                         total_years=total_years,
                         total_subjects=total_subjects,
                         total_grades=total_grades,
                         total_chapters=total_chapters)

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

@practice_bp.route('/get_chapters', methods=['POST'])
@login_required
def get_chapters():
    """Get filtered chapters data for AJAX requests"""
    try:
        data = request.get_json()
        subjects = data.get('subjects', [])
        grades = data.get('grades', [])
        
        query = db.session.query(Chapter)
        if subjects:
            query = query.filter(Chapter.subject.in_(subjects))
        if grades:
            query = query.filter(Chapter.grade.in_(grades))
        
        chapters = query.order_by(Chapter.subject, Chapter.grade, Chapter.name).all()
        
        chapter_list = []
        for chapter in chapters:
            chapter_list.append({
                'id': chapter.id,
                'display_name': f"{chapter.name} ({chapter.subject} {chapter.grade})",
                'name': chapter.name,
                'subject': chapter.subject,
                'grade': chapter.grade
            })
        
        return jsonify({
            'success': True,
            'chapters': chapter_list
        })
    except Exception as e:
        print(f"Error getting chapters: {e}")
        return jsonify({'success': False, 'message': str(e)}), 500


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
        
        return jsonify({'success': True, 'count': count})
    except Exception as e:
        print(f"Error counting questions: {e}")
        return jsonify({'success': False, 'count': 0}), 500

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
        # Get filter parameters from form
        subjects = request.form.getlist('subjects')
        grades = request.form.getlist('grades')
        years = request.form.getlist('years')
        question_types = request.form.getlist('question_types')
        chapters = request.form.getlist('chapters')
        duration = request.form.get('duration', 20, type=int)
        shuffle = request.form.get('shuffle', 1, type=int)

        # Build query to get questions
        query = db.session.query(Question)

        # Apply filters
        if subjects or grades or chapters:
            # Join with chapters if filtering by subject/grade/chapter
            if subjects or grades:
                query = query.join(Section).join(Chapter)

                if subjects:
                    query = query.filter(Chapter.subject.in_(subjects))
                if grades:
                    query = query.filter(Chapter.grade.in_(grades))

            if chapters:
                # Filter by specific chapters
                chapter_ids = [int(id) for id in chapters if id.isdigit()]
                if chapter_ids:
                    query = query.join(Section).join(Chapter).filter(Chapter.id.in_(chapter_ids))

        # Filter by years
        if years:
            year_strings = [str(year) for year in years]
            query = query.filter(Question.year.in_(year_strings))

        # Filter by question types
        if question_types:
            query = query.filter(Question.question_type.in_(question_types))

        # Get questions
        questions = query.all()

        if not questions:
            flash('没有符合条件的题目，请调整筛选条件。', 'warning')
            return redirect(url_for('practice.index'))

        # Shuffle questions if requested
        if shuffle == 1:
            import random
            random.shuffle(questions)

        # Create study session
        study_session = StudySession(
            user_id=current_user.id,
            total_questions=len(questions),
            session_name=f"练习 - {len(questions)}道题目",
            started_at=datetime.utcnow()
        )
        db.session.add(study_session)
        db.session.commit()

        # Store filters in session as JSON
        filter_data = {
            'subjects': subjects,
            'grades': grades,
            'years': years,
            'question_types': question_types,
            'chapters': chapters,
            'duration': duration,
            'shuffle': shuffle
        }
        study_session.set_filters(filter_data)
        db.session.commit()

        # Store session data in Flask session
        session['current_session_id'] = study_session.id
        session['question_ids'] = [q.id for q in questions]
        session['current_question_index'] = 0
        session['session_start_time'] = int(datetime.utcnow().timestamp())
        session['time_limit_minutes'] = duration
        session.permanent = True

        flash(f'练习已开始！共{len(questions)}道题目，时长限制{duration}分钟。', 'success')
        return redirect(url_for('practice.question'))

    except Exception as e:
        print(f"Error starting practice session: {e}")
        import traceback
        traceback.print_exc()
        flash(f'启动练习时出错：{str(e)}', 'error')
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
        
        try:
            print(f"Displaying question ID: {question.id}, Index: {current_index}")
        except Exception as e:
            print(f"Error logging question details: {e}")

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
        
        import re
        processed_text = question.question_text
        
        # 从问题文本中移除选项部分（如果是选择题）
        if question.question_type == '选择题' or (question.options and len(question.options.strip()) > 0):
            # 移除选项部分，通常是以A. B. C. D. E.开头的行
            processed_text = re.sub(r'(?m)^[A-E]\.\s+.*$', '', processed_text)
            # 清理可能留下的多余空行
            processed_text = re.sub(r'<br><br>+', '<br><br>', processed_text)
        
        # 更强大的图片处理 - 处理多种可能的格式
        # 处理 ![]换行(images/hash) 格式
        processed_text = re.sub(r'!\[\][\s\n]*\(images/([a-f0-9]+)\)', 
                               r'<img src="/images/\1.jpg" alt="Question Image" class="img-fluid" style="max-width: 100%;">', 
                               processed_text)
                               
        # 处理 ![](images/hash) 格式
        processed_text = re.sub(r'!\[\]\(images/([a-f0-9]+)\)', 
                               r'<img src="/images/\1.jpg" alt="Question Image" class="img-fluid" style="max-width: 100%;">', 
                               processed_text)
                               
        # 处理单独的 (images/hash) 引用
        processed_text = re.sub(r'(?<!\!)\(images/([a-f0-9]+)\)', 
                               r'<img src="/images/\1.jpg" alt="Question Image" class="img-fluid" style="max-width: 100%;">', 
                               processed_text)

        # Process LaTeX math expressions for MathJax
        processed_text = re.sub(r'(\\frac(?:\[\d+\])?\{[^}]+\}\{[^}]+\})', r'\(\1\)', processed_text)
        processed_text = re.sub(r'(\\sqrt(?:\[\d+\])?\{[^}]+\})', r'\(\1\)', processed_text)
        processed_text = processed_text.replace('\n', '<br>')

        processed_options = []
        # 确保问题类型正确 - 检查是否有选项但被标记为非选择题
        if question.question_type == '选择题' or (question.options and len(question.options.strip()) > 0):
            # 如果有选项但类型不是选择题，强制设置为选择题
            if question.question_type != '选择题':
                print(f"修正问题类型: ID {question.id} 从 {question.question_type} 到 选择题")
                question.question_type = '选择题'
                db.session.commit()
                
            for opt in question.get_options():
                # Fix LaTeX expressions in options by adding delimiters
                processed_opt = opt
                # Check if the option already has LaTeX delimiters
                if '\\(' not in processed_opt and '\\[' not in processed_opt:
                    # Process specific LaTeX patterns
                    if '\\frac' in processed_opt:
                        processed_opt = '$' + processed_opt + '$'
                    elif '\\sqrt' in processed_opt:
                        processed_opt = '$' + processed_opt + '$'
                processed_options.append({'value': opt, 'display': processed_opt})
        
        # 确保作答题类型正确 - 如果没有选项但被标记为选择题
        elif question.question_type == '选择题' and (not question.options or len(question.options.strip()) == 0):
            print(f"修正问题类型: ID {question.id} 从 选择题 到 作答题")
            question.question_type = '作答题'
            db.session.commit()

        return render_template('practice/question.html',
                             question=question,
                             processed_text=processed_text,
                             processed_options=processed_options,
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
        
        if not question_id or not session_id:
            return jsonify({'success': False, 'message': '缺少必要参数'})
        if not user_answer:
            return jsonify({'success': False, 'message': '请提供答案'})
        
        question = Question.query.get(question_id)
        if not question:
            return jsonify({'success': False, 'message': '题目不存在'})
        
        # 确保答案可用，如果答案为None或空字符串，设置为默认值
        if not question.answer or question.answer.strip() == "":
            question.answer = "暂无标准答案"
            answer_available = False
        else:
            answer_available = True
            
        # 确保解释可用
        if not question.explanation or question.explanation.strip() == "":
            question.explanation = "暂无解析"
            
        # Check if correct
        if answer_available and question.answer != "暂无标准答案":
            is_correct = user_answer.strip() == question.answer.strip()
        else:
            is_correct = False
        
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

        current_index = session.get('current_question_index', 0)
        question_ids = session.get('question_ids', [])
        has_next = current_index + 1 < len(question_ids)

        return jsonify({
            'success': True,
            'is_correct': is_correct,
            'correct_answer': question.answer if answer_available else '',
            'user_answer': user_answer,
            'explanation': question.explanation,
            'has_next': has_next,
            'answer_available': answer_available
        })
        
    except Exception as e:
        print(f"Error submitting answer: {e}")
        db.session.rollback()
        return jsonify({'success': False, 'message': f'提交答案时出错: {str(e)}'})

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


