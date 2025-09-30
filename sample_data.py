#!/usr/bin/env python
"""
Sample data for UEC125 Learning Platform
Creates sample questions, chapters, and sections for testing
"""

from app import create_app, db
from models import User, Chapter, Section, Question, UserSettings
import json

def create_sample_data():
    app = create_app()
    
    with app.app_context():
        print("🌱 Creating sample data for UEC125...")
        
        # Clear existing data (except users)
        Question.query.delete()
        Section.query.delete()
        Chapter.query.delete()
        
        # Create sample chapters
        chapters_data = [
            {
                'name': '整数运算',
                'subject': '数学',
                'grade': '初一上',
                'description': '整数的加减乘除运算基础'
            },
            {
                'name': '有理数',
                'subject': '数学', 
                'grade': '初一上',
                'description': '有理数的概念和运算'
            },
            {
                'name': '方程与不等式',
                'subject': '数学',
                'grade': '初一下',
                'description': '一元一次方程和不等式'
            },
            {
                'name': '物理量与测量',
                'subject': '科学',
                'grade': '初一上',
                'description': '基本物理量的测量和单位'
            },
            {
                'name': '力与运动',
                'subject': '科学',
                'grade': '初一下',
                'description': '力的概念和物体运动规律'
            }
        ]
        
        chapters = []
        for ch_data in chapters_data:
            chapter = Chapter(
                name=ch_data['name'],
                subject=ch_data['subject'],
                grade=ch_data['grade']
            )
            chapters.append(chapter)
            db.session.add(chapter)
        
        db.session.flush()  # Get chapter IDs
        
        # Create sample sections
        sections_data = [
            # 数学 - 整数运算
            {'name': '正负整数', 'chapter_name': '整数运算'},
            {'name': '加法运算', 'chapter_name': '整数运算'},
            {'name': '减法运算', 'chapter_name': '整数运算'},
            {'name': '乘除运算', 'chapter_name': '整数运算'},
            
            # 数学 - 有理数
            {'name': '有理数概念', 'chapter_name': '有理数'},
            {'name': '有理数运算', 'chapter_name': '有理数'},
            {'name': '有理数应用', 'chapter_name': '有理数'},
            
            # 数学 - 方程与不等式
            {'name': '一元一次方程', 'chapter_name': '方程与不等式'},
            {'name': '方程应用', 'chapter_name': '方程与不等式'},
            {'name': '不等式基础', 'chapter_name': '方程与不等式'},
            
            # 科学 - 物理量与测量
            {'name': '长度测量', 'chapter_name': '物理量与测量'},
            {'name': '质量测量', 'chapter_name': '物理量与测量'},
            {'name': '时间测量', 'chapter_name': '物理量与测量'},
            
            # 科学 - 力与运动
            {'name': '力的概念', 'chapter_name': '力与运动'},
            {'name': '运动和静止', 'chapter_name': '力与运动'},
            {'name': '速度和加速度', 'chapter_name': '力与运动'}
        ]
        
        sections = []
        for sec_data in sections_data:
            chapter = next(ch for ch in chapters if ch.name == sec_data['chapter_name'])
            section = Section(
                name=sec_data['name'],
                chapter_id=chapter.id
            )
            sections.append(section)
            db.session.add(section)
        
        db.session.flush()  # Get section IDs
        
        # Create sample questions
        questions_data = [
            # 数学 - 整数运算
            {
                'question_text': '计算：(-3) + 5 = ?',
                'options': ['2', '-2', '8', '-8'],
                'correct_answer': '2',
                'explanation': '负数加正数，可以看作正数减去负数的绝对值：5 - 3 = 2',
                'section_name': '加法运算',
                'question_type': '选择题',
                'difficulty': '容易',
                'year': 2024
            },
            {
                'question_text': '如果 x - 7 = 3，那么 x = ?',
                'options': ['10', '4', '-4', '-10'],
                'correct_answer': '10',
                'explanation': '方程两边同时加7：x - 7 + 7 = 3 + 7，所以 x = 10',
                'section_name': '一元一次方程',
                'question_type': '选择题',
                'difficulty': '中等',
                'year': 2024
            },
            {
                'question_text': '计算：|-5| × 3 = ?',
                'options': ['15', '-15', '8', '-8'],
                'correct_answer': '15',
                'explanation': '|-5| = 5，所以 5 × 3 = 15',
                'section_name': '正负整数',
                'question_type': '选择题',
                'difficulty': '容易',
                'year': 2024
            },
            {
                'question_text': '测量一本书的厚度，最适合使用的工具是？',
                'options': ['直尺', '卷尺', '游标卡尺', '秒表'],
                'correct_answer': '游标卡尺',
                'explanation': '书的厚度通常在几毫米到几厘米之间，游标卡尺精度高，最适合测量',
                'section_name': '长度测量',
                'question_type': '选择题',
                'difficulty': '中等',
                'year': 2024
            },
            {
                'question_text': '一个物体在水平面上匀速直线运动，它受到的摩擦力与推力的关系是？',
                'options': ['推力大于摩擦力', '推力小于摩擦力', '推力等于摩擦力', '无法确定'],
                'correct_answer': '推力等于摩擦力',
                'explanation': '匀速直线运动说明物体受到的合力为零，所以推力等于摩擦力',
                'section_name': '力的概念',
                'question_type': '选择题',
                'difficulty': '中等',
                'year': 2024
            },
            {
                'question_text': '计算：2/3 + 1/4 = ?',
                'options': ['3/7', '8/12 + 3/12 = 11/12', '5/6', '11/12'],
                'correct_answer': '11/12',
                'explanation': '通分：2/3 = 8/12，1/4 = 3/12，所以 8/12 + 3/12 = 11/12',
                'section_name': '有理数运算',
                'question_type': '选择题',
                'difficulty': '中等',
                'year': 2024
            },
            {
                'question_text': '解不等式：3x + 2 > 11',
                'options': ['x > 3', 'x < 3', 'x > 13/3', 'x < 13/3'],
                'correct_answer': 'x > 3',
                'explanation': '3x + 2 > 11，移项得 3x > 9，两边除以3得 x > 3',
                'section_name': '不等式基础',
                'question_type': '选择题',
                'difficulty': '中等',
                'year': 2024
            },
            {
                'question_text': '小明从家到学校用了15分钟，走了900米，他的平均速度是多少？',
                'options': ['1 m/s', '60 m/s', '0.5 m/s', '2 m/s'],
                'correct_answer': '1 m/s',
                'explanation': '速度 = 距离 ÷ 时间 = 900米 ÷ (15×60)秒 = 900 ÷ 900 = 1 m/s',
                'section_name': '速度和加速度',
                'question_type': '选择题',
                'difficulty': '中等',
                'year': 2024
            }
        ]
        
        for q_data in questions_data:
            section = next(sec for sec in sections if sec.name == q_data['section_name'])
            question = Question(
                question_text=q_data['question_text'],
                options=json.dumps(q_data['options'], ensure_ascii=False),
                answer=q_data['correct_answer'],
                explanation=q_data['explanation'],
                section_id=section.id,
                question_type=q_data['question_type'],
                year=str(q_data['year'])
            )
            db.session.add(question)
        
        db.session.commit()
        
        print(f"✅ Created {len(chapters)} chapters")
        print(f"✅ Created {len(sections)} sections") 
        print(f"✅ Created {len(questions_data)} questions")
        print("🎉 Sample data creation completed!")
        
        # Print summary
        print("\n📊 Data Summary:")
        for chapter in chapters:
            sections_count = Section.query.filter_by(chapter_id=chapter.id).count()
            questions_count = db.session.query(Question).join(Section).filter(Section.chapter_id == chapter.id).count()
            print(f"  📚 {chapter.subject} - {chapter.name} ({chapter.grade}): {sections_count} sections, {questions_count} questions")

if __name__ == '__main__':
    create_sample_data()