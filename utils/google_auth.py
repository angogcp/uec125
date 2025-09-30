"""
Google OAuth utilities for UEC125 Learning Platform
"""

import os
import requests
from urllib.parse import urlencode
from flask import current_app, url_for, session
import secrets

def get_google_auth_url():
    """Generate Google OAuth authorization URL"""
    client_id = current_app.config['GOOGLE_CLIENT_ID']
    redirect_uri = url_for('auth.google_callback', _external=True)
    
    # Generate state parameter for security
    state = secrets.token_urlsafe(32)
    session['oauth_state'] = state
    
    params = {
        'client_id': client_id,
        'redirect_uri': redirect_uri,
        'scope': 'openid email profile',
        'response_type': 'code',
        'state': state,
        'access_type': 'offline',
        'prompt': 'consent'
    }
    
    auth_url = 'https://accounts.google.com/o/oauth2/auth?' + urlencode(params)
    return auth_url

def handle_google_callback(code):
    """Handle Google OAuth callback and get user info"""
    if not code:
        return None
    
    # Verify state parameter
    state = session.pop('oauth_state', None)
    if not state:
        return None
    
    try:
        # Exchange code for access token
        token_url = 'https://oauth2.googleapis.com/token'
        token_data = {
            'client_id': current_app.config['GOOGLE_CLIENT_ID'],
            'client_secret': current_app.config['GOOGLE_CLIENT_SECRET'],
            'code': code,
            'grant_type': 'authorization_code',
            'redirect_uri': url_for('auth.google_callback', _external=True)
        }
        
        token_response = requests.post(token_url, data=token_data)
        token_response.raise_for_status()
        tokens = token_response.json()
        
        access_token = tokens.get('access_token')
        if not access_token:
            return None
        
        # Get user info from Google
        user_info_url = 'https://www.googleapis.com/oauth2/v2/userinfo'
        headers = {'Authorization': f'Bearer {access_token}'}
        
        user_response = requests.get(user_info_url, headers=headers)
        user_response.raise_for_status()
        user_info = user_response.json()
        
        return user_info
        
    except Exception as e:
        print(f"Google OAuth error: {e}")
        return None

def revoke_google_token(access_token):
    """Revoke Google access token"""
    try:
        revoke_url = f'https://oauth2.googleapis.com/revoke?token={access_token}'
        response = requests.post(revoke_url)
        return response.status_code == 200
    except Exception:
        return False