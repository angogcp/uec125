"""
Security utilities for UEC125 Learning Platform
Token generation, verification, and security helpers
"""

import os
import jwt
import secrets
from datetime import datetime, timedelta
from flask import current_app

def generate_token(data, token_type, expires_hours=24):
    """Generate a secure token for email verification, password reset, etc."""
    payload = {
        'data': data,
        'type': token_type,
        'exp': datetime.utcnow() + timedelta(hours=expires_hours),
        'iat': datetime.utcnow()
    }
    
    secret_key = current_app.config['SECRET_KEY']
    return jwt.encode(payload, secret_key, algorithm='HS256')

def verify_token(token, expected_type):
    """Verify and decode a token"""
    try:
        secret_key = current_app.config['SECRET_KEY']
        payload = jwt.decode(token, secret_key, algorithms=['HS256'])
        
        # Check token type
        if payload.get('type') != expected_type:
            return None
        
        return payload.get('data')
    
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None

def generate_session_id():
    """Generate a secure session ID"""
    return secrets.token_hex(32)

def generate_csrf_token():
    """Generate CSRF token"""
    return secrets.token_hex(16)

def hash_file_content(content):
    """Generate hash for file content verification"""
    import hashlib
    return hashlib.sha256(content.encode('utf-8')).hexdigest()

def is_safe_redirect_url(target):
    """Check if redirect URL is safe (prevent open redirect attacks)"""
    if not target:
        return False
    
    # Simple check - only allow relative URLs or same domain
    if target.startswith('//') or target.startswith('http://') or target.startswith('https://'):
        return False
    
    return target.startswith('/')

def rate_limit_key(identifier, action):
    """Generate rate limiting key"""
    return f"rate_limit:{action}:{identifier}"

def generate_api_key():
    """Generate API key for internal services"""
    return secrets.token_urlsafe(32)

def mask_sensitive_data(data, fields_to_mask=None):
    """Mask sensitive data for logging"""
    if fields_to_mask is None:
        fields_to_mask = ['password', 'email', 'phone', 'api_key', 'token']
    
    if isinstance(data, dict):
        masked = {}
        for key, value in data.items():
            if any(field in key.lower() for field in fields_to_mask):
                masked[key] = '*' * len(str(value)) if value else None
            else:
                masked[key] = mask_sensitive_data(value, fields_to_mask)
        return masked
    elif isinstance(data, list):
        return [mask_sensitive_data(item, fields_to_mask) for item in data]
    else:
        return data