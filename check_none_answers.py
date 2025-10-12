from app import create_app
from models import db, Question
app = create_app()
with app.app_context():
    total = Question.query.count()
    none_count = Question.query.filter(Question.answer.is_(None)).count()
    print(f"Total questions: {total}")
    print(f"Questions with answer None: {none_count}")