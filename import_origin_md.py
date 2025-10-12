#!/usr/bin/env python
"""Import origin MD files into fresh database"""

import os
import re
import json
from datetime import datetime
from app import create_app
from models import db, Chapter, Section, Question

class MDImporter:
    def __init__(self):
        self.app = create_app()
        self.current_chapter = None
        self.current_section = None
        self.current_grade = None
        self.current_subject = None
        self.question_number = 0

    def reset_database(self):
        """Create fresh database"""
        with self.app.app_context():
            # Drop all tables
            db.drop_all()
            # Recreate all tables
            db.create_all()
            print("Fresh database created successfully")

    def parse_grade_from_filename(self, filename):
        """Extract grade and subject from filename"""
        # Extract grade: Jr1, Jr2, Jr3
        if 'Jr1' in filename:
            grade = '初一上'
        elif 'Jr2' in filename:
            grade = '初二上'
        elif 'Jr3' in filename:
            grade = '初三上'
        else:
            grade = '未知'

        # Extract subject: math, sains
        if 'math' in filename:
            subject = '数学'
        elif 'sains' in filename or 'Sains' in filename:
            subject = '科学'
        else:
            subject = '未知'

        return grade, subject

    def create_chapter_if_needed(self, chapter_name):
        """Create chapter if it doesn't exist"""
        with self.app.app_context():
            existing_chapter = Chapter.query.filter_by(
                grade=self.current_grade,
                subject=self.current_subject,
                name=chapter_name
            ).first()

            if existing_chapter:
                self.current_chapter = existing_chapter
            else:
                new_chapter = Chapter(
                    grade=self.current_grade,
                    subject=self.current_subject,
                    name=chapter_name
                )
                db.session.add(new_chapter)
                db.session.commit()
                self.current_chapter = new_chapter
                print(f"Created chapter: {chapter_name}")

    def create_section_if_needed(self, section_name):
        """Create section if it doesn't exist"""
        if not self.current_chapter:
            return

        with self.app.app_context():
            existing_section = Section.query.filter_by(
                chapter_id=self.current_chapter.id,
                name=section_name
            ).first()

            if existing_section:
                self.current_section = existing_section
            else:
                new_section = Section(
                    chapter_id=self.current_chapter.id,
                    name=section_name
                )
                db.session.add(new_section)
                db.session.commit()
                self.current_section = new_section

    def extract_year_from_text(self, text):
        """Extract year from question text"""
        year_match = re.search(r'(\d{4})\s*年', text)
        if year_match:
            return year_match.group(1)
        return "2020"  # Default year

    def extract_options(self, text_lines, start_idx):
        """Extract multiple choice options"""
        options = []
        i = start_idx
        current_option = None

        while i < len(text_lines):
            line = text_lines[i].strip()

            # Check if it's an option line (starts with A., B., C., etc.)
            if re.match(r'^[A-E]\.', line):
                if current_option:
                    options.append(current_option)
                current_option = line
            elif re.match(r'^[A-E]\s', line) and not current_option:
                # Option without dot
                current_option = line
            elif current_option and line and not line.startswith('---') and not re.match(r'^\d+\.', line):
                # Continuation of current option
                current_option += ' ' + line
            else:
                # End of options
                if current_option:
                    options.append(current_option)
                break
            i += 1

        return options, i

    def process_question(self, question_text, question_type):
        """Process a single question"""
        if not self.current_section:
            print(f"Warning: No section found for question: {question_text[:50]}...")
            return

        with self.app.app_context():
            # Extract year from question
            year = self.extract_year_from_text(question_text)

            # Parse options for multiple choice questions
            options = []
            answer = None

            if question_type == '选择题':
                lines = question_text.split('\n')
                text_lines = []

                # Extract question text and options
                for line in lines:
                    line = line.strip()
                    if line and not line.startswith('---'):
                        text_lines.append(line)

                # Try to find options
                if len(text_lines) > 1:
                    # Look for option patterns
                    option_start_idx = 0
                    for i, line in enumerate(text_lines):
                        if re.match(r'^[A-E]\.', line) or re.match(r'^[A-E]\s', line):
                            option_start_idx = i
                            break

                    if option_start_idx > 0:
                        # Question text is everything before options
                        question_part = '\n'.join(text_lines[:option_start_idx])
                        options_part, _ = self.extract_options(text_lines, option_start_idx)

                        if options_part:
                            options = json.dumps(options_part, ensure_ascii=False)
                            question_text = question_part

            # Create question
            new_question = Question(
                section_id=self.current_section.id,
                question_type=question_type,
                year=year,
                question_text=question_text,
                options=options,
                answer=answer,
                explanation=None
            )

            db.session.add(new_question)
            db.session.commit()

    def parse_md_file(self, file_path):
        """Parse a single MD file"""
        print(f"Processing file: {file_path}")

        # Extract grade and subject from filename
        filename = os.path.basename(file_path)
        self.current_grade, self.current_subject = self.parse_grade_from_filename(filename)
        try:
            print(f"Grade: {self.current_grade}, Subject: {self.current_subject}")
        except UnicodeEncodeError:
            print(f"Grade: {self.current_grade}, Subject: [encoding error]")

        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()

        lines = content.split('\n')
        i = 0

        while i < len(lines):
            line = lines[i].strip()

            # Chapter header (第X章)
            if line.startswith('第') and '章' in line:
                chapter_name = line
                self.create_chapter_if_needed(chapter_name)
                print(f"Chapter: {chapter_name}")

            # Section header ([X.X] or Chapter)
            elif (line.startswith('[') and ']' in line) or line.startswith('第') and '章' not in line:
                section_name = line
                self.create_section_if_needed(section_name)
                print(f"  Section: {section_name}")

            # Question type header
            elif line in ['(选择题)', '# (选择题)', '（选择题）', '# (作答题)', '（作答题）']:
                if '选择' in line:
                    question_type = '选择题'
                else:
                    question_type = '作答题'
                print(f"    Question type: {question_type}")

            # Question starts with number
            elif re.match(r'^\d+\.', line):
                question_text = line
                i += 1

                # Collect the rest of the question
                while i < len(lines):
                    next_line = lines[i].strip()
                    if next_line == '---' or (next_line and re.match(r'^\d+\.', next_line)):
                        break
                    if next_line:
                        question_text += '\n' + next_line
                    i += 1

                self.process_question(question_text, question_type)
                self.question_number += 1

            i += 1

    def import_all_files(self):
        """Import all MD files"""
        md_files = [
            'origin-DB-MD/UEC-math-Jr1.md',
            'origin-DB-MD/UEC-math-Jr2.md',
            'origin-DB-MD/UEC-math-Jr3.md',
            'origin-DB-MD/UEC-Sains-Jr1.md',
            'origin-DB-MD/UEC-Sains-Jr2.md',
            'origin-DB-MD/UEC-sains-Jr3.md'
        ]

        for md_file in md_files:
            if os.path.exists(md_file):
                self.parse_md_file(md_file)
            else:
                print(f"File not found: {md_file}")

    def run_import(self):
        """Run the complete import process"""
        print("Starting MD import process...")

        # Reset database
        self.reset_database()

        # Import all files
        self.import_all_files()

        # Show results
        with self.app.app_context():
            chapter_count = Chapter.query.count()
            section_count = Section.query.count()
            question_count = Question.query.count()

            print(f"\nImport complete!")
            print(f"Chapters: {chapter_count}")
            print(f"Sections: {section_count}")
            print(f"Questions: {question_count}")

            # Show breakdown by subject
            print("\nBy subject:")
            subjects = db.session.query(Chapter.subject, db.func.count(Question.id).label('count'))\
                .join(Section).join(Question).group_by(Chapter.subject).all()

            for subject, count in subjects:
                print(f"  {subject}: {count} questions")

if __name__ == "__main__":
    importer = MDImporter()
    importer.run_import()