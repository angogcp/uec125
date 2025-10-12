from app import create_app
from models import db, Question, Chapter, Section

app = create_app()

with app.app_context():
    total = Question.query.count()
    print(f"Total questions: {total}")
    
    distinct_grades = [g[0] for g in Question.query.join(Section).join(Chapter).with_entities(Chapter.grade).distinct().all()]
    print(f"Distinct grades: {distinct_grades}")
    
    distinct_subjects = [s[0] for s in Question.query.join(Section).join(Chapter).with_entities(Chapter.subject).distinct().all()]
    print(f"Distinct subjects: {distinct_subjects}")
    
    distinct_years = [y[0] for y in Question.query.with_entities(Question.year).distinct().all()]
    print(f"Distinct years: {distinct_years}")
    
    for grade in distinct_grades:
        count = Question.query.join(Section).join(Chapter).filter(Chapter.grade == grade).count()
        print(f"Questions in {grade}: {count}")
    
    for subject in distinct_subjects:
        count = Question.query.join(Section).join(Chapter).filter(Chapter.subject == subject).count()
        print(f"Questions in {subject}: {count}")