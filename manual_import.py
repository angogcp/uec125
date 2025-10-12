#!/usr/bin/env python
"""Manual import by reading and inserting specific questions"""

import os
import re
import json
from app import create_app
from models import db, Chapter, Section, Question

def manual_import():
    """Manually import questions from MD files"""
    app = create_app()

    with app.app_context():
        # Clear database
        db.drop_all()
        db.create_all()

        # Create basic structure first
        print("Creating basic structure...")

        # Math Junior 1
        math_chapter1 = Chapter(grade='初一上', subject='数学', name='第1章 完整数')
        db.session.add(math_chapter1)
        db.session.commit()

        math_section1 = Section(chapter_id=math_chapter1.id, name='[1.2] 完整数的四则运算')
        math_section2 = Section(chapter_id=math_chapter1.id, name='[1.4]应用问题')
        db.session.add(math_section1)
        db.session.add(math_section2)
        db.session.commit()

        # Science Junior 1
        science_chapter1 = Chapter(grade='初一上', subject='科学', name='第一章 认识科学')
        db.session.add(science_chapter1)
        db.session.commit()

        science_section1 = Section(chapter_id=science_chapter1.id, name='[1.5]科学探究的过程')
        db.session.add(science_section1)
        db.session.commit()

        print("Adding math questions...")

        # Add specific math questions from UEC-math-Jr1.md
        math_questions = [
            {
                'section': math_section1.id,
                'type': '选择题',
                'year': '2011',
                'text': '计算 $[81 + 9 + (210 - 49 \\div 7)] \\div 20$。\n   A. 52\n   B. 112\n   C. 183\n   D. 212\n   E. 232\n   [2011 年第 1 题]',
                'options': json.dumps(['A. 52', 'B. 112', 'C. 183', 'D. 212', 'E. 232'], ensure_ascii=False)
            },
            {
                'section': math_section1.id,
                'type': '选择题',
                'year': '2013',
                'text': '$154 - 56 \\div 7 + 7 \\times 2 =$？\n   A. 14\n   B. 24\n   C. 28\n   D. 132\n   E. 160\n   [2013 年第 1 题]',
                'options': json.dumps(['A. 14', 'B. 24', 'C. 28', 'D. 132', 'E. 160'], ensure_ascii=False)
            }
        ]

        for q_data in math_questions:
            question = Question(
                section_id=q_data['section'],
                question_type=q_data['type'],
                year=q_data['year'],
                question_text=q_data['text'],
                options=q_data['options'],
                answer=None,
                explanation=None
            )
            db.session.add(question)

        print("Adding science questions...")

        # Add specific science questions from UEC-Sains-Jr1.md
        science_questions = [
            {
                'section': science_section1.id,
                'type': '选择题',
                'year': '2017',
                'text': '科学探究是我们进行科学研究时常用的方法。以下哪项是科学探究过程的第一个步骤？\n   A. 设计探究方法\n   B. 设定探究问题\n   C. 进行探究活动\n   D. 选择适当仪器\n   [2017年 第1题]',
                'options': json.dumps(['A. 设计探究方法', 'B. 设定探究问题', 'C. 进行探究活动', 'D. 选择适当仪器'], ensure_ascii=False)
            },
            {
                'section': science_section1.id,
                'type': '选择题',
                'year': '2020',
                'text': '小威为了探究某个问题提出了一个假说并设计了一个实验，但其实验结果与假说不符合。小威该如何处理最为合适？\n   A. 修改假说，重复实验\n   B. 修改实验过程，使与假说相符\n   C. 修改实验数据，使与假说相符\n   D. 重复实验，依实验结果再下结论\n   [2020年 第1题]',
                'options': json.dumps(['A. 修改假说，重复实验', 'B. 修改实验过程，使与假说相符', 'C. 修改实验数据，使与假说相符', 'D. 重复实验，依实验结果再下结论'], ensure_ascii=False)
            }
        ]

        for q_data in science_questions:
            question = Question(
                section_id=q_data['section'],
                question_type=q_data['type'],
                year=q_data['year'],
                question_text=q_data['text'],
                options=q_data['options'],
                answer=None,
                explanation=None
            )
            db.session.add(question)

        db.session.commit()

        # Check results
        chapter_count = Chapter.query.count()
        section_count = Section.query.count()
        question_count = Question.query.count()

        print(f"\nManual Import Results:")
        print(f"Chapters: {chapter_count}")
        print(f"Sections: {section_count}")
        print(f"Questions: {question_count}")

if __name__ == "__main__":
    manual_import()