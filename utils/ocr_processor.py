"""
OCR processing utilities for UEC125 Learning Platform
File processing with OCR conversion to Markdown
"""

import os
import tempfile
from PIL import Image
import pytesseract
import PyPDF2
from flask import current_app
import logging

def process_uploaded_file(filepath):
    """Process uploaded file and extract text using OCR"""
    try:
        # Determine file type from extension
        file_extension = os.path.splitext(filepath)[1].lower().replace('.', '')
        
        if file_extension in ['png', 'jpg', 'jpeg', 'heic']:
            return process_image_file(filepath)
        elif file_extension == 'pdf':
            return process_pdf_file(filepath)
        elif file_extension == 'txt':
            return process_text_file(filepath)
        else:
            return None
    except Exception as e:
        logging.error(f"OCR processing error: {e}")
        return None

def process_image_file(filepath):
    """Process image file with OCR"""
    try:
        # Set tesseract command path if configured
        tesseract_cmd = current_app.config.get('TESSERACT_CMD')
        if tesseract_cmd and tesseract_cmd != 'tesseract':
            pytesseract.pytesseract.tesseract_cmd = tesseract_cmd
        
        # Open and process image
        image = Image.open(filepath)
        
        # Convert to RGB if necessary
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        # Perform OCR with Chinese and English support
        text = pytesseract.image_to_string(
            image, 
            lang='chi_sim+eng',  # Chinese simplified + English
            config='--oem 3 --psm 6'  # OCR Engine Mode 3, Page Segmentation Mode 6
        )
        
        # Clean up text and convert to markdown
        return clean_and_format_text(text)
        
    except Exception as e:
        logging.error(f"Image OCR error: {e}")
        return None

def process_pdf_file(filepath):
    """Process PDF file - extract text and OCR images"""
    try:
        text_content = []
        
        with open(filepath, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            
            for page_num, page in enumerate(pdf_reader.pages):
                # Extract text content
                page_text = page.extract_text()
                
                if page_text.strip():
                    text_content.append(f"## 第 {page_num + 1} 页\n\n{page_text}")
                else:
                    # If no text found, try OCR on page image
                    # This would require additional libraries like pdf2image
                    text_content.append(f"## 第 {page_num + 1} 页\n\n*[图像内容需要OCR处理]*")
        
        combined_text = "\n\n".join(text_content)
        return clean_and_format_text(combined_text)
        
    except Exception as e:
        logging.error(f"PDF processing error: {e}")
        return None

def process_text_file(filepath):
    """Process plain text file"""
    try:
        # Try different encodings
        encodings = ['utf-8', 'gb2312', 'gbk', 'big5']
        
        for encoding in encodings:
            try:
                with open(filepath, 'r', encoding=encoding) as file:
                    content = file.read()
                    return clean_and_format_text(content)
            except UnicodeDecodeError:
                continue
        
        # If all encodings fail, try with error handling
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as file:
            content = file.read()
            return clean_and_format_text(content)
            
    except Exception as e:
        logging.error(f"Text file processing error: {e}")
        return None

def clean_and_format_text(text):
    """Clean and format extracted text into markdown"""
    if not text:
        return ""
    
    # Remove excessive whitespace
    lines = text.split('\n')
    cleaned_lines = []
    
    for line in lines:
        line = line.strip()
        if line:  # Only keep non-empty lines
            cleaned_lines.append(line)
    
    # Join lines with proper spacing
    cleaned_text = '\n\n'.join(cleaned_lines)
    
    # Basic markdown formatting
    # This could be enhanced with more sophisticated formatting rules
    formatted_text = format_as_markdown(cleaned_text)
    
    return formatted_text

def format_as_markdown(text):
    """Apply basic markdown formatting to text"""
    lines = text.split('\n\n')
    formatted_lines = []
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
        
        # Check if line looks like a question (starts with number)
        if line[0].isdigit() and ('.' in line[:5] or ')' in line[:5]):
            formatted_lines.append(f"### {line}")
        
        # Check if line looks like an option (A. B. C. etc.)
        elif len(line) > 2 and line[0].upper() in 'ABCDE' and line[1] in '.）':
            formatted_lines.append(f"- **{line[0]}**. {line[2:].strip()}")
        
        # Check if line contains mathematical expressions ($ symbols)
        elif '$' in line:
            formatted_lines.append(line)  # Keep as-is for MathJax
        
        # Regular text
        else:
            formatted_lines.append(line)
    
    return '\n\n'.join(formatted_lines)

def validate_ocr_result(text):
    """Validate OCR result quality"""
    if not text or len(text.strip()) < 10:
        return False, "OCR结果太短，可能识别失败"
    
    # Check for too many garbled characters
    garbled_chars = sum(1 for c in text if ord(c) > 127 and not is_chinese_char(c))
    if garbled_chars > len(text) * 0.3:
        return False, "识别结果包含过多乱码"
    
    return True, "OCR结果良好"

def is_chinese_char(char):
    """Check if character is Chinese"""
    return '\u4e00' <= char <= '\u9fff'

def extract_mathematical_expressions(text):
    """Extract mathematical expressions for special handling"""
    import re
    
    # Find potential mathematical expressions
    math_patterns = [
        r'\$[^$]+\$',  # LaTeX math
        r'\\[a-zA-Z]+\{[^}]*\}',  # LaTeX commands
        r'[0-9]+\s*[+\-*/=]\s*[0-9]+',  # Simple math
        r'[a-zA-Z]\s*[=]\s*[^,，。.]*',  # Equations
    ]
    
    expressions = []
    for pattern in math_patterns:
        matches = re.findall(pattern, text)
        expressions.extend(matches)
    
    return expressions

def suggest_improvements(text):
    """Suggest improvements to OCR result"""
    suggestions = []
    
    # Check for common OCR errors in Chinese/Math context
    if '．' in text:
        suggestions.append("检查是否将小数点识别为'．'，应为'.'")
    
    if text.count('(') != text.count(')'):
        suggestions.append("括号可能不匹配，请检查")
    
    if text.count('[') != text.count(']'):
        suggestions.append("方括号可能不匹配，请检查")
    
    # Check for potential mathematical symbols
    potential_math = ['α', 'β', 'γ', 'π', '∞', '√', '∑', '∫']
    for symbol in potential_math:
        if symbol in text:
            suggestions.append(f"检测到数学符号'{symbol}'，确保正确识别")
    
    return suggestions