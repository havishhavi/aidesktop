#!/usr/bin/env python3
"""Test LoginSampleApp compatibility"""
import requests

BASE_URL = "http://localhost:8000"

def test_registration():
    import random
    user_data = {
        "email": f"test{random.randint(1000,9999)}@example.com",
        "username": f"testuser{random.randint(1000,9999)}",
        "password": "SecurePass1",
        "first_name": "Test",
        "last_name": "User"
    }
    
    response = requests.post(f"{BASE_URL}/api/auth/register", json=user_data)
    print(f"Registration: {response.status_code}")
    if response.status_code == 201:
        result = response.json()
        user = result['user']
        print(f"✅ User created: {user.get('username', 'N/A')} ({user.get('email', 'N/A')})")
        print(f"   Name: {user.get('first_name', 'N/A')} {user.get('last_name', 'N/A')}")
        print(f"   Active: {user.get('is_active', 'N/A')}, Verified: {user.get('is_verified', 'N/A')}")
        print(f"   Response: {result}")  # Debug: show full response
        return True
    else:
        print(f"❌ Error: {response.text}")
        return False

if __name__ == "__main__":
    print("🧪 Testing LoginSampleApp compatibility...")
    test_registration()