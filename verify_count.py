from app import create_app
from models import Question

app = create_app()
with app.app_context():
    count = Question.query.count()
    print(f"Current question count: {count}")