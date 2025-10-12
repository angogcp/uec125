#!/usr/bin/env python
"""Import all questions from origin MD files with better parsing"""

import os
import re
import json
from app import create_app
from models import db, Chapter, Section, Question

def extract_questions_from_md(content):
    """Extract all questions from MD content"""
    questions = []

    # Split content by lines
    lines = content.split('\n')

    i = 0
    while i < len(lines):
        line = lines[i].strip()

        # Look for numbered questions (1., 2., etc.)
        if re.match(r'^\d+\.', line):
            question = {
                'text': line,
                'type': '选择题',  # default
                'year': '2020',
                'options': []
            }

            # Continue reading the question
            i += 1
            while i < len(lines):
                next_line = lines[i].strip()

                # Stop at next question or separator
                if re.match(r'^\d+\.', next_line) or next_line == '---':
                    break

                # Extract year if found
                year_match = re.search(r'(\d{4})\s*年', next_line)
                if year_match:
                    question['year'] = year_match.group(1)

                # Extract options (A., B., C., etc.)
                if re.match(r'^[A-E]\.', next_line):
                    question['options'].append(next_line)

                # Add to question text
                if next_line:
                    question['text'] += '\n' + next_line

                i += 1

            # Convert options to JSON if any
            if question['options']:
                question['options'] = json.dumps(question['options'], ensure_ascii=False)
            else:
                question['options'] = None

            questions.append(question)
        else:
            i += 1

    return questions

def import_all_questions():
    """Import all questions from MD files"""
    app = create_app()

    with app.app_context():
        print("Starting comprehensive question import...")

        # Define files to import with their metadata
        files_config = [
            ('origin-DB-MD/UEC-math-Jr1.md', '初一上', '数学'),
            ('origin-DB-MD/UEC-math-Jr2.md', '初二上', '数学'),
            ('origin-DB-MD/UEC-math-Jr3.md', '初三上', '数学'),
            ('origin-DB-MD/UEC-Sains-Jr1.md', '初一上', '科学'),
            ('origin-DB-MD/UEC-Sains-Jr2.md', '初二上', '科学'),
            ('origin-DB-MD/UEC-sains-Jr3.md', '初三上', '科学'),
        ]

        total_questions = 0

        for file_path, grade, subject in files_config:
            if not os.path.exists(file_path):
                print(f"File not found: {file_path}")
                continue

            print(f"\nProcessing: {file_path}")

            # Read file content
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()

            # Create chapter for this file
            chapter_name = f"{subject} {grade}"
            existing_chapter = Chapter.query.filter_by(
                grade=grade, subject=subject, name=chapter_name
            ).first()

            if not existing_chapter:
                chapter = Chapter(grade=grade, subject=subject, name=chapter_name)
                db.session.add(chapter)
                db.session.commit()
                print("Created chapter successfully")
            else:
                chapter = existing_chapter

            # Create a default section
            section_name = f"{subject} 题库"
            existing_section = Section.query.filter_by(
                chapter_id=chapter.id, name=section_name
            ).first()

            if not existing_section:
                section = Section(chapter_id=chapter.id, name=section_name)
                db.session.add(section)
                db.session.commit()
                print("Created section successfully")
            else:
                section = existing_section

            # Extract questions from MD content
            questions = extract_questions_from_md(content)
            print(f"Found {len(questions)} questions in file")

            # Add questions to database
            for q_data in questions:
                question = Question(
                    section_id=section.id,
                    question_type=q_data['type'],
                    year=q_data['year'],
                    question_text=q_data['text'],
                    options=q_data['options'],
                    answer=None,
                    explanation=None
                )
                db.session.add(question)
                total_questions += 1

            # Commit after each file
            db.session.commit()
            print(f"Added {len(questions)} questions from {os.path.basename(file_path)}")

        # Final summary
        chapter_count = Chapter.query.count()
        section_count = Section.query.count()
        question_count = Question.query.count()

        print(f"\n=== Import Summary ===")
        print(f"Total Chapters: {chapter_count}")
        print(f"Total Sections: {section_count}")
        print(f"Total Questions: {question_count}")
        print(f"Questions processed: {total_questions}")

        # Show breakdown by subject (simplified)
        print(f"\nQuestions imported successfully!")
        print(f"Refresh the page to see all {question_count} questions.")

if __name__ == "__main__":
    import_all_questions()