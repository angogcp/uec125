#!/usr/bin/env python
"""Simple MD import with minimal output"""

import os
import re
import json
from app import create_app
from models import db, Chapter, Section, Question

def import_origin_files():
    """Import all origin MD files"""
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

        total_questions = 0

        for file_path, grade, subject in files:
            if not os.path.exists(file_path):
                print(f"File not found: {file_path}")
                continue

            print(f"Processing: {file_path}")
            questions_added = process_file(file_path, grade, subject, app)
            total_questions += questions_added
            print(f"Added {questions_added} questions")

        # Final count
        chapter_count = Chapter.query.count()
        section_count = Section.query.count()
        question_count = Question.query.count()

        print(f"\nImport Summary:")
        print(f"Chapters: {chapter_count}")
        print(f"Sections: {section_count}")
        print(f"Total Questions: {question_count}")

def process_file(file_path, grade, subject, app):
    """Process a single MD file"""
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    lines = content.split('\n')
    current_chapter = None
    current_section = None
    question_count = 0

    with app.app_context():
        i = 0
        while i < len(lines):
            line = lines[i].strip()

            # Chapter detection
            if line.startswith('第') and '章' in line:
                # Create chapter
                chapter = Chapter.query.filter_by(
                    grade=grade, subject=subject, name=line
                ).first()
                if not chapter:
                    chapter = Chapter(grade=grade, subject=subject, name=line)
                    db.session.add(chapter)
                    db.session.commit()
                current_chapter = chapter
                print("  Chapter found")

            # Section detection
            elif (line.startswith('[') and ']' in line) or (line.startswith('第') and '章' not in line and len(line) < 50):
                if current_chapter:
                    section = Section.query.filter_by(
                        chapter_id=current_chapter.id, name=line
                    ).first()
                    if not section:
                        section = Section(chapter_id=current_chapter.id, name=line)
                        db.session.add(section)
                        db.session.commit()
                    current_section = section

            # Question type detection
            elif '选择题' in line:
                question_type = '选择题'
            elif '作答题' in line:
                question_type = '作答题'
            else:
                question_type = None

            # Question detection
            if re.match(r'^\d+\.', line) and current_section:
                # Extract question
                question_text = line
                i += 1

                # Collect multi-line question
                while i < len(lines):
                    next_line = lines[i].strip()
                    if next_line == '---' or (next_line and re.match(r'^\d+\.', next_line)):
                        break
                    if next_line:
                        question_text += '\n' + next_line
                    i += 1

                # Extract year
                year_match = re.search(r'(\d{4})\s*年', question_text)
                year = year_match.group(1) if year_match else "2020"

                # Process options for multiple choice
                options = None
                if question_type == '选择题':
                    # Simple option extraction
                    option_lines = []
                    lines_list = question_text.split('\n')
                    for qline in lines_list:
                        if re.match(r'^[A-E]\.', qline.strip()):
                            option_lines.append(qline.strip())

                    if option_lines:
                        options = json.dumps(option_lines, ensure_ascii=False)

                # Create question
                question = Question(
                    section_id=current_section.id,
                    question_type=question_type or '选择题',
                    year=year,
                    question_text=question_text,
                    options=options,
                    answer=None,
                    explanation=None
                )
                db.session.add(question)
                db.session.commit()
                question_count += 1

                if question_count % 10 == 0:
                    print(f"    Processed {question_count} questions...")

            i += 1

    return question_count

if __name__ == "__main__":
    import_origin_files()