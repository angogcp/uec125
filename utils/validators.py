"""
Validation utilities for UEC125 Learning Platform
"""

import re

def validate_email(email):
    """Validate email format"""
    if not email:
        return False
    
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_username(username):
    """Validate username format"""
    if not username:
        return False
    
    # 3-20 characters, alphanumeric and underscore only
    if len(username) < 3 or len(username) > 20:
        return False
    
    pattern = r'^[a-zA-Z0-9_]+$'
    return re.match(pattern, username) is not None

def validate_password(password):
    """Validate password strength"""
    if not password:
        return False
    
    # At least 8 characters
    if len(password) < 8:
        return False
    
    # Must contain at least one uppercase letter
    if not re.search(r'[A-Z]', password):
        return False
    
    # Must contain at least one lowercase letter
    if not re.search(r'[a-z]', password):
        return False
    
    # Must contain at least one digit
    if not re.search(r'\d', password):
        return False
    
    return True

def validate_grade(grade):
    """Validate grade format"""
    valid_grades = [
        '初一上', '初一下', '初二上', '初二下', '初三上', '初三下',
        '高一上', '高一下', '高二上', '高二下', '高三上', '高三下'
    ]
    return grade in valid_grades

def validate_file_upload(filename, file_size, max_size=10485760):  # 10MB default
    """Validate file upload"""
    if not filename:
        return False, "文件名不能为空"
    
    # Check file extension
    allowed_extensions = {'png', 'jpg', 'jpeg', 'pdf', 'txt'}
    file_ext = filename.rsplit('.', 1)[1].lower() if '.' in filename else ''
    
    if file_ext not in allowed_extensions:
        return False, f"不支持的文件格式。支持的格式：{', '.join(allowed_extensions)}"
    
    # Check file size
    if file_size > max_size:
        max_size_mb = max_size / (1024 * 1024)
        return False, f"文件大小不能超过 {max_size_mb:.1f}MB"
    
    return True, "文件验证通过"

def sanitize_filename(filename):
    """Sanitize filename for safe storage"""
    # Remove or replace dangerous characters
    filename = re.sub(r'[^\w\s-.]', '', filename)
    filename = re.sub(r'[-\s]+', '-', filename)
    return filename.strip('.-')

def validate_search_query(query):
    """Validate search query"""
    if not query:
        return False
    
    # Remove extra whitespace
    query = query.strip()
    
    # Must be at least 2 characters
    if len(query) < 2:
        return False
    
    # Must not be too long
    if len(query) > 100:
        return False
    
    return True