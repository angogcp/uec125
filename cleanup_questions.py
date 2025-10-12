#!/usr/bin/env python
"""Clean up dummy/mock questions from the database"""

from app import create_app
from models import db, Question, PracticeRecord

def cleanup_dummy_questions():
    """Remove dummy/mock questions from database"""
    app = create_app()

    with app.app_context():
        # Get initial count
        initial_count = Question.query.count()
        print(f"Initial question count: {initial_count}")

        # Find questions with dummy content
        dummy_patterns = ['placeholder', 'dummy', 'test', 'mock', 'example', 'sample']

        questions_to_delete = []

        # 1. Questions with dummy patterns
        for pattern in dummy_patterns:
            dummy_questions = Question.query.filter(
                Question.question_text.ilike(f'%{pattern}%')
            ).all()
            questions_to_delete.extend(dummy_questions)
            print(f"Found {len(dummy_questions)} questions containing '{pattern}'")

        # 2. Questions with empty or very short text
        short_questions = Question.query.filter(
            (Question.question_text == '') |
            (Question.question_text.is_(None)) |
            (db.func.length(Question.question_text) < 20)
        ).all()
        questions_to_delete.extend(short_questions)
        print(f"Found {len(short_questions)} questions with empty or very short text")

        # Remove duplicates
        unique_questions = list({q.id: q for q in questions_to_delete}.values())
        print(f"Total unique dummy questions to delete: {len(unique_questions)}")

        # Show some examples before deletion
        print("\nSample dummy questions to be deleted:")
        for i, q in enumerate(unique_questions[:5], 1):
            chapter = q.get_chapter()
            subject = chapter.subject if chapter else "Unknown"
            text_preview = q.question_text[:50] if q.question_text else "Empty"
            try:
                print(f"{i}. Year: {q.year}, Subject: {subject}")
                print(f"   Text: {text_preview}...")
                print()
            except UnicodeEncodeError:
                print(f"{i}. Year: {q.year}, Subject: [encoding error]")
                print(f"   Text: [text contains special characters]")
                print()

        # Confirm deletion
        response = input(f"\nDelete {len(unique_questions)} dummy questions? (y/N): ")
        if response.lower() == 'y':
            # Delete related practice records first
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
            print(f"\nCleanup complete!")
            print(f"Deleted {len(unique_questions)} dummy questions")
            print(f"Deleted {deleted_records} related practice records")
            print(f"Final question count: {final_count}")
            print(f"Reduced from {initial_count} to {final_count} (removed {initial_count - final_count})")
        else:
            print("Deletion cancelled.")

if __name__ == "__main__":
    cleanup_dummy_questions()