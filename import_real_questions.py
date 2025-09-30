#!/usr/bin/env python
"""
Import real UEC questions from markdown files
Loads all math and science questions with proper structure
"""

import os
import re
import json
from app import create_app, db
from models import User, Chapter, Section, Question, UserSettings

def parse_markdown_questions(file_path):
    """Parse questions from a markdown file"""
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    questions = []
    current_chapter = None
    current_section = None
    current_grade = None
    current_subject = None
    
    # Determine subject from filename
    if 'math' in file_path.lower():
        current_subject = '数学'
    elif 'sains' in file_path.lower():
        current_subject = '科学'
    
    lines = content.split('\n')
    i = 0
    
    while i < len(lines):
        line = lines[i].strip()
        
        # Grade detection (e.g., # 初一上)
        if line.startswith('# ') and any(grade in line for grade in ['初一', '初二', '初三']):
            current_grade = line.replace('# ', '').strip()
            
        # Chapter detection (e.g., # 第1章 完整数)
        elif line.startswith('# 第') and '章' in line:
            current_chapter = line.replace('# ', '').strip()
            
        # Section detection (e.g., ### [1.2] 完整数的四则运算)
        elif line.startswith('###') or (line.startswith('# [') and ']' in line):
            current_section = line.replace('###', '').replace('# ', '').strip()
            # Remove section numbering like [1.2]
            current_section = re.sub(r'^\[[\d.]+\]\s*', '', current_section)
        
        # Question detection
        elif re.match(r'^\d+\.\s', line):
            question_text = line
            options = []
            answer = None
            year = None
            question_type = '选择题'  # default
            
            # Look ahead to collect full question
            j = i + 1
            while j < len(lines) and not re.match(r'^\d+\.\s', lines[j]) and not lines[j].startswith('#'):
                next_line = lines[j].strip()
                
                # Skip empty lines and separators
                if not next_line or next_line == '---':
                    j += 1
                    continue
                
                # Extract year information
                if re.search(r'\[(\d{4})\s*年', next_line):
                    year_match = re.search(r'\[(\d{4})\s*年', next_line)
                    year = year_match.group(1)
                    j += 1
                    continue
                
                # Options (A, B, C, D, E)
                if re.match(r'^[A-E]\.\s', next_line):
                    options.append(next_line)
                else:
                    # Continue question text
                    question_text += '\n' + next_line
                
                j += 1
            
            # Determine question type
            if not options:
                question_type = '作答题'
            
            # Store question
            if current_chapter and current_section and current_grade and current_subject:
                questions.append({
                    'chapter': current_chapter,
                    'section': current_section,
                    'grade': current_grade,
                    'subject': current_subject,
                    'question_text': question_text.strip(),
                    'options': options,
                    'question_type': question_type,
                    'year': year or '2020',  # default year
                    'answer': '',  # Will be filled manually later
                    'explanation': ''
                })
            
            i = j - 1
        
        i += 1
    
    return questions

def import_questions_to_db():
    """Import all questions from markdown files to database"""
    app = create_app()
    
    with app.app_context():
        print("🚀 Starting real UEC questions import...")
        
        # Clear existing data
        print("🧹 Clearing existing questions...")
        Question.query.delete()
        Section.query.delete()
        Chapter.query.delete()
        db.session.commit()
        
        # Process all markdown files
        md_files = [
            'origin-DB-MD/UEC-math-Jr1.md',
            'origin-DB-MD/UEC-math-Jr2.md', 
            'origin-DB-MD/UEC-math-Jr3.md',
            'origin-DB-MD/UEC-Sains-Jr1.md',
            'origin-DB-MD/UEC-Sains-Jr2.md',
            'origin-DB-MD/UEC-sains-Jr3.md'
        ]
        
        all_questions = []
        
        for md_file in md_files:
            if os.path.exists(md_file):
                print(f"📚 Processing {md_file}...")
                questions = parse_markdown_questions(md_file)
                all_questions.extend(questions)
                print(f"   Found {len(questions)} questions")
        
        print(f"📊 Total questions parsed: {len(all_questions)}")
        
        # Create chapters and sections
        chapters_dict = {}
        sections_dict = {}
        
        for q in all_questions:
            # Create chapter if not exists
            chapter_key = f"{q['subject']}_{q['grade']}_{q['chapter']}"
            if chapter_key not in chapters_dict:
                chapter = Chapter(
                    name=q['chapter'],
                    subject=q['subject'],
                    grade=q['grade']
                )
                db.session.add(chapter)
                chapters_dict[chapter_key] = chapter
                print(f"📁 Created chapter: {q['chapter']} ({q['subject']} - {q['grade']})")
        
        db.session.flush()  # Get chapter IDs
        
        # Create sections
        for q in all_questions:
            chapter_key = f"{q['subject']}_{q['grade']}_{q['chapter']}"
            section_key = f"{chapter_key}_{q['section']}"
            
            if section_key not in sections_dict:
                section = Section(
                    name=q['section'],
                    chapter_id=chapters_dict[chapter_key].id
                )
                db.session.add(section)
                sections_dict[section_key] = section
                print(f"📄 Created section: {q['section']}")
        
        db.session.flush()  # Get section IDs
        
        # Create questions
        question_count = 0
        for q in all_questions:
            chapter_key = f"{q['subject']}_{q['grade']}_{q['chapter']}"
            section_key = f"{chapter_key}_{q['section']}"
            
            question = Question(
                section_id=sections_dict[section_key].id,
                question_type=q['question_type'],
                year=q['year'],
                question_text=q['question_text'],
                options=json.dumps(q['options'], ensure_ascii=False) if q['options'] else None,
                answer=q['answer'],
                explanation=q['explanation']
            )
            db.session.add(question)
            question_count += 1
        
        db.session.commit()
        
        print(f"✅ Successfully imported {question_count} questions!")
        print(f"📚 Chapters created: {len(chapters_dict)}")
        print(f"📄 Sections created: {len(sections_dict)}")
        
        # Print summary by subject and grade
        print("\n📊 Import Summary:")
        for subject in ['数学', '科学']:
            for grade in ['初一上', '初二上', '初三上']:
                count = Question.query.join(Section).join(Chapter).filter(
                    Chapter.subject == subject,
                    Chapter.grade == grade
                ).count()
                if count > 0:
                    print(f"   {subject} {grade}: {count} questions")

if __name__ == '__main__':
    import_questions_to_db()