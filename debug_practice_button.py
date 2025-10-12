#!/usr/bin/env python
"""Debug the practice button issue"""

import requests
import json

def debug_practice_issue():
    """Debug the practice button issue"""
    base_url = "http://127.0.0.1:5100"

    session = requests.Session()

    # Login
    login_data = {
        'identifier': 'demo',
        'password': 'Demo123456'
    }

    login_response = session.post(f"{base_url}/auth/login", data=login_data)
    print(f"Login response: {login_response.status_code}")

    if login_response.status_code == 200:
        # Test 1: No filters (empty form data)
        print("\n=== Test 1: No filters ===")
        response1 = session.post(f"{base_url}/practice/count_questions", data={})
        print(f"Response: {response1.status_code}")
        print(f"Data: {response1.json()}")

        # Test 2: With empty arrays
        print("\n=== Test 2: Empty arrays ===")
        response2 = session.post(f"{base_url}/practice/count_questions", data={
            'subjects': [],
            'grades': [],
            'years': [],
            'chapters': []
        })
        print(f"Response: {response2.status_code}")
        print(f"Data: {response2.json()}")

        # Test 3: With specific filters
        print("\n=== Test 3: Specific filters ===")
        response3 = session.post(f"{base_url}/practice/count_questions", data={
            'subjects': '数学',
            'grades': '初一上'
        })
        print(f"Response: {response3.status_code}")
        print(f"Data: {response3.json()}")

        # Test 4: Check practice page HTML
        print("\n=== Test 4: Practice page HTML ===")
        page_response = session.get(f"{base_url}/practice/")
        print(f"Page status: {page_response.status_code}")

        # Look for the startPracticeBtn
        if 'startPracticeBtn' in page_response.text:
            print("✅ Found startPracticeBtn in HTML")
            if 'disabled' in page_response.text:
                print("❌ Button is disabled in HTML")
            else:
                print("✅ Button is not disabled in HTML")
        else:
            print("❌ startPracticeBtn not found in HTML")

        # Look for practice.js
        if 'practice.js' in page_response.text:
            print("✅ practice.js is loaded")
        else:
            print("❌ practice.js not loaded")

if __name__ == "__main__":
    debug_practice_issue()