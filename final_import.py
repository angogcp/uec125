#!/usr/bin/env python
"""Final MD import with better parsing"""

import os
import re
import json
from app import create_app
from models import db, Chapter, Section, Question

def final_import():
    """Import all origin MD files with better parsing"""
    app = create_app()

    with app.app_context():
        # Clear existing data
        db.drop_all()
        db.create_all()
        print("Database reset complete")

        # Define files to import
        files = [
            ('origin-DB-MD/UEC-math-Jr1.md', '初一上', '数学'),
            ('origin-DB-MD/UEC-math-Jr2.md', '初二上', '数学'),
            ('origin-DB-MD/UEC-math-Jr3.md', '初三上', '数学'),
            ('origin-DB-MD/UEC-Sains-Jr1.md', '初一上', '科学'),
            ('origin-DB-MD/UEC-Sains-Jr2.md', '初二上', '科学'),
            ('origin-DB-MD/UEC-sains-Jr3.md', '初三上', '科学'),
        ]

        for file_path, grade, subject in files:
            if os.path.exists(file_path):
                print(f"Processing: {file_path}")
                import_file(file_path, grade, subject)

        # Final count
        chapter_count = Chapter.query.count()
        section_count = Section.query.count()
        question_count = Question.query.count()

        print(f"\nFinal Import Summary:")
        print(f"Chapters: {chapter_count}")
        print(f"Sections: {section_count}")
        print(f"Total Questions: {question_count}")

def import_file(file_path, grade, subject):
    """Import a single MD file"""
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # Split by questions more accurately
    # Look for numbered questions as split points
    questions = re.split(r'\n(?=\d+\.)', content)

    current_chapter = None
    current_section = None
    question_type = '选择题'
    question_count = 0

    app = create_app()
    with app.app_context():
        for question_block in questions:
            if not question_block.strip():
                continue

            lines = question_block.strip().split('\n')
            first_line = lines[0].strip()

            # Check for chapter headers
            if first_line.startswith('#') and ('第' in first_line and '章' in first_line):
                chapter_name = first_line.replace('#', '').strip()
                current_chapter = create_chapter(chapter_name, grade, subject)
                continue

            # Check for section headers
            if first_line.startswith('#') and ('[' in first_line and ']' in first_line):
                section_name = first_line.replace('#', '').strip()
                if current_chapter:
                    current_section = create_section(section_name, current_chapter.id)
                continue

            # Check for question type
            if '选择题' in first_line:
                question_type = '选择题'
                continue
            elif '作答题' in first_line:
                question_type = '作答题'
                continue

            # Check if this is a question (starts with number)
            if re.match(r'^\d+\.', first_line) and current_section:
                # Extract year from question
                year_match = re.search(r'(\d{4})\s*年', question_block)
                year = year_match.group(1) if year_match else "2020"

                # Clean question text
                question_text = first_line
                for line in lines[1:]:
                    if line.strip() and not line.strip().startswith('---'):
                        question_text += '\n' + line.strip()

                # Extract options for multiple choice
                options = None
                if question_type == '选择题':
                    option_lines = []
                    for line in lines:
                        line = line.strip()
                        if re.match(r'^[A-E]\.', line):
                            option_lines.append(line)
                        elif re.match(r'^[A-E]\s', line) and not re.match(r'^\d+\.', line):
                            option_lines.append(line)

                    if option_lines:
                        options = json.dumps(option_lines, ensure_ascii=False)

                # Create question
                question = Question(
                    section_id=current_section.id,
                    question_type=question_type,
                    year=year,
                    question_text=question_text,
                    options=options,
                    answer=None,
                    explanation=None
                )
                db.session.add(question)
                db.session.commit()
                question_count += 1

                if question_count % 20 == 0:
                    print(f"  Processed {question_count} questions...")

        print(f"  Added {question_count} questions from {os.path.basename(file_path)}")

def create_chapter(name, grade, subject):
    """Create or get chapter"""
    chapter = Chapter.query.filter_by(
        grade=grade, subject=subject, name=name
    ).first()
    if not chapter:
        chapter = Chapter(grade=grade, subject=subject, name=name)
        db.session.add(chapter)
        db.session.commit()
    return chapter

def create_section(name, chapter_id):
    """Create or get section"""
    section = Section.query.filter_by(
        chapter_id=chapter_id, name=name
    ).first()
    if not section:
        section = Section(chapter_id=chapter_id, name=name)
        db.session.add(section)
        db.session.commit()
    return section

if __name__ == "__main__":
    final_import()