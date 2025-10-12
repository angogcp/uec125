#!/usr/bin/env python
"""Test the count_questions API endpoint"""

import requests
import json

def test_count_api():
    """Test the count_questions endpoint with different filters"""
    base_url = "http://127.0.0.1:5100"

    # Test with no filters (should return all questions)
    print("Testing count_questions with no filters...")

    session = requests.Session()

    # First login to get session
    login_data = {
        'identifier': 'demo',
        'password': 'Demo123456'
    }

    login_response = session.post(f"{base_url}/auth/login", data=login_data)
    print(f"Login response status: {login_response.status_code}")

    if login_response.status_code == 200:
        # Test count_questions with no filters
        count_response = session.post(f"{base_url}/practice/count_questions", data={})
        print(f"Count response status: {count_response.status_code}")

        if count_response.status_code == 200:
            result = count_response.json()
            print(f"Questions available: {result}")
        else:
            print(f"Error response: {count_response.text}")

        # Test with specific filters
        filter_data = {
            'subjects': ['数学'],
            'grades': ['初一上']
        }
        count_response2 = session.post(f"{base_url}/practice/count_questions", data=filter_data)
        print(f"Filtered count response: {count_response2.json()}")
    else:
        print("Login failed")

if __name__ == "__main__":
    test_count_api()