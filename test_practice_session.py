#!/usr/bin/env python
"""Test the practice functionality with proper login session"""

import requests
import json

def test_practice_session():
    """Test practice functionality with proper login"""
    base_url = "http://127.0.0.1:5100"

    # Create session
    session = requests.Session()

    # Login with demo user
    print("=== Logging in ===")
    login_data = {
        'identifier': 'demo',
        'password': 'Demo123456'
    }

    login_response = session.post(f"{base_url}/auth/login", data=login_data, allow_redirects=False)
    print(f"Login response status: {login_response.status_code}")

    if login_response.status_code in [302, 303]:
        # Follow redirect to dashboard
        dashboard_response = session.get(f"{base_url}/dashboard")
        print(f"Dashboard response: {dashboard_response.status_code}")

        # Now test practice page
        print("\n=== Testing practice page ===")
        practice_response = session.get(f"{base_url}/practice/")
        print(f"Practice page response: {practice_response.status_code}")

        if practice_response.status_code == 200:
            # Test count_questions API
            print("\n=== Testing count_questions API ===")
            count_response = session.post(f"{base_url}/practice/count_questions", data={
                'subjects': [],
                'grades': [],
                'years': [],
                'chapters': []
            })
            print(f"Count questions response: {count_response.status_code}")

            if count_response.status_code == 200:
                try:
                    count_data = count_response.json()
                    print(f"Count data: {count_data}")

                    if count_data.get('success') and count_data.get('count', 0) > 0:
                        print("✅ Questions found! Practice button should be enabled.")
                    else:
                        print(f"❌ No questions found: {count_data.get('count', 0)}")

                except json.JSONDecodeError:
                    print(f"❌ Invalid JSON response: {count_response.text[:200]}")
            else:
                print(f"❌ Count questions failed: {count_response.status_code}")
                print(f"Response: {count_response.text[:200]}")

            # Test get_chapters API
            print("\n=== Testing get_chapters API ===")
            chapters_response = session.post(
                f"{base_url}/practice/get_chapters",
                json={'subjects': [], 'grades': []},
                headers={'Content-Type': 'application/json'}
            )
            print(f"Get chapters response: {chapters_response.status_code}")

            if chapters_response.status_code == 200:
                try:
                    chapters_data = chapters_response.json()
                    print(f"Chapters data: {chapters_data}")
                except json.JSONDecodeError:
                    print(f"❌ Invalid JSON response: {chapters_response.text[:200]}")
            else:
                print(f"❌ Get chapters failed: {chapters_response.status_code}")
                print(f"Response: {chapters_response.text[:200]}")
        else:
            print(f"❌ Practice page failed: {practice_response.status_code}")
            print(f"Response: {practice_response.text[:200]}")
    else:
        print(f"❌ Login failed: {login_response.status_code}")
        print(f"Response: {login_response.text[:200]}")

if __name__ == "__main__":
    test_practice_session()