#!/usr/bin/env python
"""Check current question count and analyze question data"""

from app import create_app
from models import Question

def check_questions():
    app = create_app()

    with app.app_context():
        total_count = Question.query.count()
        print(f"Current total question count: {total_count}")

        # Check by year
        years = Question.query.with_entities(Question.year).distinct().all()
        print(f"Years in database: {[y[0] for y in years]}")

        # Check by section (via section -> chapter -> subject)
        from models import Section, Chapter
        sections = Section.query.join(Chapter).with_entities(Chapter.subject).distinct().all()
        print(f"Subjects in database: {[s[0] for s in sections]}")

        # Check for potential dummy questions (look for patterns)
        dummy_patterns = ['dummy', 'test', 'mock', 'example', 'sample', 'placeholder']
        dummy_count = 0

        for pattern in dummy_patterns:
            count = Question.query.filter(Question.question_text.ilike(f'%{pattern}%')).count()
            if count > 0:
                print(f"Questions containing '{pattern}': {count}")
                dummy_count += count

        # Check questions with very short text (likely dummies)
        short_questions = Question.query.filter(
            (Question.question_text == '') |
            (Question.question_text.is_(None)) |
            (db.func.length(Question.question_text) < 20)
        ).count()
        print(f"Questions with empty or very short text: {short_questions}")

        # Check questions by section
        from models import Section, Chapter
        section_stats = db.session.query(
            Chapter.subject,
            Chapter.name,
            db.func.count(Question.id).label('question_count')
        ).join(Section).join(Question).group_by(Chapter.id).all()

        print("\nQuestions by chapter:")
        for subject, chapter_name, count in section_stats:
            print(f"  {subject} - {chapter_name}: {count} questions")

        # Show some example questions for analysis
        print("\nSample questions:")
        samples = Question.query.limit(5).all()
        for i, q in enumerate(samples, 1):
            chapter = q.get_chapter()
            subject = chapter.subject if chapter else "Unknown"
            print(f"{i}. Year: {q.year}, Subject: {subject}, Chapter: {chapter.name if chapter else 'Unknown'}")
            print(f"   Text: {q.question_text[:100]}..." if len(q.question_text) > 100 else f"   Text: {q.question_text}")
            print()

if __name__ == "__main__":
    from models import db
    check_questions()