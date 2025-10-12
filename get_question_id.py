from app import create_app
from models import db, Question

app = create_app()

with app.app_context():
    question = Question.query.first()
    if question:
        print(question.id)
    else:
        print("No questions found")