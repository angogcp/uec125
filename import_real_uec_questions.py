#!/usr/bin/env python
"""
Import Real UEC Questions Script
Imports all mathematics and science questions from markdown files
"""

import os
import re
import sys
import json
from app import create_app
from models import db, Question, Chapter, Section

def parse_question_from_md(content, year, subject, grade):
    """Parse questions from markdown content"""
    questions = []
    
    # Split by sections separated by ---
    sections = content.split('---')
    
    for section in sections:
        section = section.strip()
        if not section:
            continue
        
        lines = section.split('\n')
        question_text = ""
        choices = []
        answer = ""
        question_type = "选择题"
        collecting_question = False
        year_found = None
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Skip headers and markdown formatting
            if line.startswith('#') or line.startswith('（') or line.startswith('(选择题)') or line.startswith('(作答题)'):
                if '作答题' in line:
                    question_type = "作答题"
                elif '选择题' in line:
                    question_type = "选择题"
                continue
            
            # Look for question number (e.g., "1. ", "2. ")
            if re.match(r'^\d+\.\s+', line):
                # If we already have a question, save it
                if question_text and (choices or question_type == "作答题"):
                    questions.append({
                        'question_text': question_text.strip(),
                        'question_type': question_type,
                        'choices': "\n".join(choices) if choices else "",
                        'correct_answer': answer,
                        'year': year_found or year,
                        'subject': subject,
                        'grade': grade,
                        'difficulty': 'medium'
                    })
                
                # Start new question
                question_text = re.sub(r'^\d+\.\s+', '', line)
                choices = []
                answer = ""
                collecting_question = True
                year_found = None
                continue
            
            # Look for year information [2011 年第 1 题]
            year_match = re.search(r'\[(\d{4})\s*年', line)
            if year_match:
                year_found = int(year_match.group(1))
                continue
            
            # Look for choices (A., B., C., D., E.)
            choice_match = re.match(r'([A-E])\.\s*(.+)', line)
            if choice_match and collecting_question:
                choice_letter = choice_match.group(1)
                choice_text = choice_match.group(2).strip()
                choices.append(f"{choice_letter}. {choice_text}")
                continue
            
            # If we're collecting a question and this is not a choice, add to question text
            if collecting_question:
                question_text += " " + line
        
        # Don't forget the last question in the section
        if question_text and (choices or question_type == "作答题"):
            questions.append({
                'question_text': question_text.strip(),
                'question_type': question_type,
                'choices': "\n".join(choices) if choices else "",
                'correct_answer': answer,
                'year': year_found or year,
                'subject': subject,
                'grade': grade,
                'difficulty': 'medium'
            })
    
    return questions

def import_questions_from_file(file_path, year, subject, grade):
    """Import questions from a single markdown file"""
    print(f"📖 Processing {file_path}...")
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        questions = parse_question_from_md(content, year, subject, grade)
        print(f"   Found {len(questions)} questions")
        
        return questions
    except Exception as e:
        print(f"❌ Error processing {file_path}: {e}")
        return []

def create_chapters_and_sections(subject, grade):
    """Create chapters and sections for the subject and grade"""
    
    # Define chapter structure
    chapter_structures = {
        'math': {
            '初一': [
                ('有理数', ['有理数的概念', '有理数的运算', '有理数的应用']),
                ('整式的加减', ['单项式', '多项式', '整式的运算']),
                ('一元一次方程', ['方程的基本概念', '解一元一次方程', '方程的应用']),
                ('几何图形初步', ['几何图形', '直线、射线、线段', '角的度量']),
            ],
            '初二': [
                ('三角形', ['三角形的性质', '全等三角形', '等腰三角形']),
                ('全等三角形', ['全等三角形的判定', '全等三角形的性质', '全等三角形的应用']),
                ('轴对称', ['轴对称的性质', '等腰三角形', '轴对称的应用']),
                ('实数', ['平方根', '立方根', '实数的概念']),
                ('一次函数', ['函数的概念', '一次函数的图象', '一次函数的应用']),
            ],
            '初三': [
                ('二次函数', ['二次函数的概念', '二次函数的图象', '二次函数的应用']),
                ('旋转', ['旋转的性质', '中心对称', '旋转的应用']),
                ('圆', ['圆的性质', '圆的方程', '圆的应用']),
                ('概率初步', ['概率的概念', '概率的计算', '概率的应用']),
            ]
        },
        'science': {
            '初一': [
                ('科学入门', ['科学探究', '测量', '科学实验方法']),
                ('观察生物', ['生物的基本特征', '细胞', '生物的分类']),
                ('人类的家园', ['地球的结构', '大气层', '水循环']),
                ('物质的特性', ['物质的状态', '密度', '物质的性质']),
            ],
            '初二': [
                ('运动和力', ['机械运动', '力的概念', '牛顿定律']),
                ('声现象', ['声音的产生', '声音的传播', '声音的特性']),
                ('物态变化', ['熔化和凝固', '汽化和液化', '升华和凝华']),
                ('光现象', ['光的传播', '光的反射', '光的折射']),
            ],
            '初三': [
                ('内能', ['分子热运动', '内能', '热机']),
                ('电流和电路', ['电流', '电路', '电阻']),
                ('电功率', ['电功', '电功率', '电能的应用']),
                ('电与磁', ['磁现象', '电磁感应', '电动机']),
            ]
        }
    }
    
    subject_key = 'math' if '数学' in subject else 'science'
    if subject_key in chapter_structures and grade in chapter_structures[subject_key]:
        chapters_data = chapter_structures[subject_key][grade]
        
        chapters = []
        for chapter_name, sections in chapters_data:
            # Create or get chapter
            chapter = Chapter.query.filter_by(
                name=chapter_name,
                subject=subject,
                grade=grade
            ).first()
            
            if not chapter:
                chapter = Chapter(
                    name=chapter_name,
                    subject=subject,
                    grade=grade
                )
                db.session.add(chapter)
                db.session.flush()  # Get ID
            
            chapters.append(chapter)
            
            # Create sections
            for section_name in sections:
                section = Section.query.filter_by(
                    name=section_name,
                    chapter_id=chapter.id
                ).first()
                
                if not section:
                    section = Section(
                        name=section_name,
                        chapter_id=chapter.id
                    )
                    db.session.add(section)
        
        db.session.commit()
        return chapters
    
    # Default single chapter if structure not defined
    chapter = Chapter.query.filter_by(
        name=f"{subject}{grade}",
        subject=subject,
        grade=grade
    ).first()
    
    if not chapter:
        chapter = Chapter(
            name=f"{subject}{grade}",
            subject=subject,
            grade=grade
        )
        db.session.add(chapter)
        db.session.flush()
        
        # Create default section
        section = Section(
            name="综合练习",
            chapter_id=chapter.id
        )
        db.session.add(section)
        db.session.commit()
    
    return [chapter]

def main():
    """Main import function"""
    app = create_app()
    
    with app.app_context():
        print("🚀 Starting UEC Questions Import")
        print("=" * 50)
        
        # Define file mappings
        file_mappings = [
            ('origin-DB-MD/UEC-math-Jr1.md', 2020, '数学', '初一'),
            ('origin-DB-MD/UEC-math-Jr2.md', 2020, '数学', '初二'),
            ('origin-DB-MD/UEC-math-Jr3.md', 2020, '数学', '初三'),
            ('origin-DB-MD/UEC-Sains-Jr1.md', 2020, '科学', '初一'),
            ('origin-DB-MD/UEC-Sains-Jr2.md', 2020, '科学', '初二'),
            ('origin-DB-MD/UEC-sains-Jr3.md', 2020, '科学', '初三'),
        ]
        
        total_imported = 0
        
        for file_path, year, subject, grade in file_mappings:
            if not os.path.exists(file_path):
                print(f"⚠️ File not found: {file_path}")
                continue
            
            # Create chapters and sections
            chapters = create_chapters_and_sections(subject, grade)
            if not chapters:
                continue
            
            # Import questions
            questions = import_questions_from_file(file_path, year, subject, grade)
            
            if questions:
                # Get first section for this subject/grade
                first_chapter = chapters[0]
                sections = Section.query.filter_by(chapter_id=first_chapter.id).all()
                if sections:
                    section = sections[0]
                    
                    for q_data in questions:
                        # Check if question already exists
                        existing = Question.query.filter_by(
                            question_text=q_data['question_text'][:100],
                            year=year,
                            section_id=section.id
                        ).first()
                        
                        if not existing:
                            # Convert choices to options format
                            options_json = ""
                            if q_data['choices']:
                                # Parse choices and convert to JSON
                                choice_list = []
                                for choice in q_data['choices'].split('\n'):
                                    if choice.strip():
                                        choice_list.append(choice.strip())
                                options_json = json.dumps(choice_list) if choice_list else ""
                            
                            question = Question(
                                question_text=q_data['question_text'],
                                question_type=q_data['question_type'],
                                options=options_json,
                                answer=q_data['correct_answer'],
                                explanation=f"这是一道{subject}{grade}的{q_data['question_type']}。",
                                year=str(q_data['year']),
                                section_id=section.id
                            )
                            db.session.add(question)
                            total_imported += 1
                    
                    print(f"✅ Imported {len(questions)} questions from {file_path}")
        
        # Commit all changes
        try:
            db.session.commit()
            print("=" * 50)
            print(f"🎉 Successfully imported {total_imported} questions total!")
            print("✅ Database updated successfully")
        except Exception as e:
            db.session.rollback()
            print(f"❌ Error saving to database: {e}")

if __name__ == '__main__':
    main()