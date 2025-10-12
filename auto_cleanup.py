#!/usr/bin/env python
"""Auto-cleanup dummy questions without user interaction"""

from app import create_app
from models import db, Question, PracticeRecord

def auto_cleanup():
    """Remove dummy questions automatically"""
    app = create_app()

    with app.app_context():
        initial_count = Question.query.count()
        print(f"Initial question count: {initial_count}")

        # Find dummy questions
        dummy_patterns = ['placeholder', 'dummy', 'test', 'mock', 'example', 'sample']
        questions_to_delete = []

        for pattern in dummy_patterns:
            dummy_questions = Question.query.filter(
                Question.question_text.ilike(f'%{pattern}%')
            ).all()
            questions_to_delete.extend(dummy_questions)

        short_questions = Question.query.filter(
            (Question.question_text == '') |
            (Question.question_text.is_(None)) |
            (db.func.length(Question.question_text) < 20)
        ).all()
        questions_to_delete.extend(short_questions)

        # Remove duplicates
        unique_questions = list({q.id: q for q in questions_to_delete}.values())
        print(f"Found {len(unique_questions)} dummy questions to delete")

        # Delete practice records
        deleted_records = 0
        for q in unique_questions:
            records = PracticeRecord.query.filter_by(question_id=q.id).all()
            for record in records:
                db.session.delete(record)
                deleted_records += 1

        # Delete questions
        for q in unique_questions:
            db.session.delete(q)

        db.session.commit()

        final_count = Question.query.count()
        print(f"Cleanup complete!")
        print(f"Deleted {len(unique_questions)} dummy questions")
        print(f"Deleted {deleted_records} practice records")
        print(f"Final question count: {final_count}")
        print(f"Removed {initial_count - final_count} questions")

if __name__ == "__main__":
    auto_cleanup()