"""
AI helper utilities for UEC125 Learning Platform
Integration with Deepseek API for intelligent tutoring
"""

import os
import requests
import json
from flask import current_app
import logging

def get_ai_feedback(question_text, student_answer, correct_answer=None):
    """Get AI feedback on student answer using Deepseek API"""
    try:
        api_key = current_app.config.get('DEEPSEEK_API_KEY')
        api_url = current_app.config.get('DEEPSEEK_API_URL')
        
        if not api_key or not api_url:
            return None
        
        # Prepare prompt for AI analysis
        prompt = create_analysis_prompt(question_text, student_answer, correct_answer)
        
        # Make API request
        headers = {
            'Authorization': f'Bearer {api_key}',
            'Content-Type': 'application/json'
        }
        
        data = {
            'model': 'deepseek-chat',
            'messages': [
                {
                    'role': 'system',
                    'content': '你是一个专业的数学和科学教师，擅长分析学生答案并提供建设性反馈。'
                },
                {
                    'role': 'user',
                    'content': prompt
                }
            ],
            'temperature': 0.7,
            'max_tokens': 500
        }
        
        response = requests.post(f"{api_url}/chat/completions", 
                               headers=headers, 
                               json=data,
                               timeout=30)
        
        if response.status_code == 200:
            result = response.json()
            feedback = result.get('choices', [{}])[0].get('message', {}).get('content', '')
            return parse_ai_feedback(feedback)
        else:
            logging.error(f"Deepseek API error: {response.status_code}")
            return None
            
    except Exception as e:
        logging.error(f"AI feedback error: {e}")
        return None

def create_analysis_prompt(question_text, student_answer, correct_answer=None):
    """Create prompt for AI analysis"""
    prompt = f"""请分析以下学生答案：

题目：
{question_text}

学生答案：
{student_answer}"""
    
    if correct_answer:
        prompt += f"""

标准答案：
{correct_answer}"""
    
    prompt += """

请提供：
1. 答案是否正确 (是/否/部分正确)
2. 分数评估 (0-100分)
3. 详细分析 (指出正确和错误的地方)
4. 改进建议 (如何改进答案)
5. 相关知识点 (涉及的概念)

请以JSON格式回复：
{
    "is_correct": "是/否/部分正确",
    "score": 85,
    "analysis": "详细分析内容",
    "suggestions": "改进建议",
    "concepts": ["相关概念1", "相关概念2"]
}"""
    
    return prompt

def parse_ai_feedback(feedback_text):
    """Parse AI feedback response"""
    try:
        # Try to extract JSON from response
        start_idx = feedback_text.find('{')
        end_idx = feedback_text.rfind('}') + 1
        
        if start_idx != -1 and end_idx != -1:
            json_str = feedback_text[start_idx:end_idx]
            feedback_data = json.loads(json_str)
            
            return {
                'is_correct': feedback_data.get('is_correct', '需要检查'),
                'score': feedback_data.get('score', 0),
                'analysis': feedback_data.get('analysis', '无法分析'),
                'suggestions': feedback_data.get('suggestions', ''),
                'concepts': feedback_data.get('concepts', [])
            }
        else:
            # Fallback: return raw text
            return {
                'is_correct': '需要检查',
                'score': 0,
                'analysis': feedback_text,
                'suggestions': '',
                'concepts': []
            }
            
    except Exception as e:
        logging.error(f"AI feedback parsing error: {e}")
        return {
            'is_correct': '需要检查',
            'score': 0,
            'analysis': '分析出现错误',
            'suggestions': '',
            'concepts': []
        }

def get_step_by_step_solution(question_text):
    """Get step-by-step solution from AI"""
    try:
        api_key = current_app.config.get('DEEPSEEK_API_KEY')
        api_url = current_app.config.get('DEEPSEEK_API_URL')
        
        if not api_key or not api_url:
            return None
        
        prompt = f"""请为以下题目提供详细的逐步解答：

题目：
{question_text}

要求：
1. 将解题过程分解为清晰的步骤
2. 每一步都要有详细说明
3. 突出关键概念和公式
4. 使用适当的数学符号

请以结构化格式回复，包含：
- 解题思路
- 详细步骤
- 最终答案
- 相关知识点"""

        headers = {
            'Authorization': f'Bearer {api_key}',
            'Content-Type': 'application/json'
        }
        
        data = {
            'model': 'deepseek-chat',
            'messages': [
                {
                    'role': 'system',
                    'content': '你是一个经验丰富的数学教师，擅长提供清晰的逐步解答。'
                },
                {
                    'role': 'user',
                    'content': prompt
                }
            ],
            'temperature': 0.3,
            'max_tokens': 800
        }
        
        response = requests.post(f"{api_url}/chat/completions", 
                               headers=headers, 
                               json=data,
                               timeout=30)
        
        if response.status_code == 200:
            result = response.json()
            return result.get('choices', [{}])[0].get('message', {}).get('content', '')
        else:
            return None
            
    except Exception as e:
        logging.error(f"AI solution error: {e}")
        return None

def get_similar_questions(question_text, difficulty_level='same'):
    """Get similar questions from AI"""
    try:
        api_key = current_app.config.get('DEEPSEEK_API_KEY')
        api_url = current_app.config.get('DEEPSEEK_API_URL')
        
        if not api_key or not api_url:
            return []
        
        difficulty_instruction = {
            'easier': '请生成难度较低的类似题目',
            'same': '请生成相同难度的类似题目',
            'harder': '请生成难度较高的类似题目'
        }.get(difficulty_level, '请生成相同难度的类似题目')
        
        prompt = f"""基于以下题目，{difficulty_instruction}：

原题目：
{question_text}

要求：
1. 生成3-5个类似题目
2. 保持相同的知识点和题型
3. 提供答案
4. 每个题目都要有所变化

请以JSON数组格式回复：
[
    {{
        "question": "题目内容",
        "options": ["A选项", "B选项", "C选项", "D选项"],
        "answer": "A",
        "explanation": "解释"
    }}
]"""

        headers = {
            'Authorization': f'Bearer {api_key}',
            'Content-Type': 'application/json'
        }
        
        data = {
            'model': 'deepseek-chat',
            'messages': [
                {
                    'role': 'system',
                    'content': '你是一个专业的题目生成器，能够创建高质量的练习题。'
                },
                {
                    'role': 'user',
                    'content': prompt
                }
            ],
            'temperature': 0.8,
            'max_tokens': 1000
        }
        
        response = requests.post(f"{api_url}/chat/completions", 
                               headers=headers, 
                               json=data,
                               timeout=30)
        
        if response.status_code == 200:
            result = response.json()
            content = result.get('choices', [{}])[0].get('message', {}).get('content', '')
            
            # Parse JSON response
            try:
                start_idx = content.find('[')
                end_idx = content.rfind(']') + 1
                if start_idx != -1 and end_idx != -1:
                    json_str = content[start_idx:end_idx]
                    questions = json.loads(json_str)
                    return questions
            except:
                pass
        
        return []
            
    except Exception as e:
        logging.error(f"AI similar questions error: {e}")
        return []

def get_concept_explanation(concept):
    """Get explanation for a mathematical/scientific concept"""
    try:
        api_key = current_app.config.get('DEEPSEEK_API_KEY')
        api_url = current_app.config.get('DEEPSEEK_API_URL')
        
        if not api_key or not api_url:
            return None
        
        prompt = f"""请详细解释以下概念：

概念：{concept}

要求：
1. 清晰的定义
2. 重要性和应用场景
3. 相关公式或定理
4. 实际例子
5. 常见误区
6. 学习建议

请用学生容易理解的语言解释。"""

        headers = {
            'Authorization': f'Bearer {api_key}',
            'Content-Type': 'application/json'
        }
        
        data = {
            'model': 'deepseek-chat',
            'messages': [
                {
                    'role': 'system',
                    'content': '你是一个优秀的教师，擅长用简单易懂的方式解释复杂概念。'
                },
                {
                    'role': 'user',
                    'content': prompt
                }
            ],
            'temperature': 0.5,
            'max_tokens': 600
        }
        
        response = requests.post(f"{api_url}/chat/completions", 
                               headers=headers, 
                               json=data,
                               timeout=30)
        
        if response.status_code == 200:
            result = response.json()
            return result.get('choices', [{}])[0].get('message', {}).get('content', '')
        else:
            return None
            
    except Exception as e:
        logging.error(f"AI concept explanation error: {e}")
        return None