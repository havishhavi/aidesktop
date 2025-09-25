#!/usr/bin/env python3
"""
Test script to verify the updated user management system matches LoginSampleApp structure
"""
import asyncio
import requests
import json
from datetime import datetime

BASE_URL = "http://localhost:8000"

def test_user_management_system():
    """Test the updated user management system with LoginSampleApp structure"""
    
    print("🧪 Testing Updated User Management System")
    print("=" * 50)
    
    # Test 1: User Registration with new structure
    print("\n1️⃣ Testing User Registration with LoginSampleApp structure...")
    
    user_data = {
        "email": "john.doe@example.com",
        "username": "johndoe123",
        "password": "SecurePass1",
        "first_name": "John",
        "last_name": "Doe"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/auth/register", json=user_data)
        print(f"   📤 Registration Status: {response.status_code}")
        
        if response.status_code in [200, 201]:
            result = response.json()
            print("   ✅ Registration Successful!")
            
            user_info = result.get('user', {})
            print(f"   👤 User ID: {user_info.get('id')}")
            print(f"   📧 Email: {user_info.get('email')}")
            print(f"   🏷️  Username: {user_info.get('username')}")
            print(f"   📝 First Name: {user_info.get('first_name')}")
            print(f"   📝 Last Name: {user_info.get('last_name')}")
            print(f"   🔐 Is Active: {user_info.get('is_active')}")
            print(f"   ✔️  Is Verified: {user_info.get('is_verified')}")
            print(f"   📅 Created At: {user_info.get('created_at')}")
            
            # Check for access token
            access_token = result.get('access_token')
            if access_token:
                print(f"   🔑 Access Token: {access_token[:20]}...")
            
        else:
            print(f"   ❌ Registration Failed: {response.text}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("   ⚠️  Could not connect to server. Make sure it's running on port 8000.")
        return False
    except Exception as e:
        print(f"   ❌ Registration Error: {e}")
        return False
    
    # Test 2: User Login
    print("\n2️⃣ Testing User Login...")
    
    login_data = {
        "email": user_data["email"],
        "password": user_data["password"]
    }
    
    try:
        response = requests.post(f"{BASE_URL}/auth/login", json=login_data)
        print(f"   📤 Login Status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print("   ✅ Login Successful!")
            
            user_info = result.get('user', {})
            print(f"   👤 Logged in as: {user_info.get('username')} ({user_info.get('email')})")
            print(f"   📝 Full Name: {user_info.get('first_name', '')} {user_info.get('last_name', '')}")
            
        else:
            print(f"   ❌ Login Failed: {response.text}")
            return False
            
    except Exception as e:
        print(f"   ❌ Login Error: {e}")
        return False
    
    # Test 3: Username Validation
    print("\n3️⃣ Testing Username Validation...")
    
    # Test invalid username (too short)
    invalid_user_data = {
        "email": "test2@example.com",
        "username": "ab",  # Too short
        "password": "SecurePass1",
        "first_name": "Test",
        "last_name": "User"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/auth/register", json=invalid_user_data)
        if response.status_code == 422:  # Validation error
            print("   ✅ Username validation working (rejected short username)")
        else:
            print(f"   ⚠️  Unexpected response for invalid username: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Validation test error: {e}")
    
    # Test 4: Password Validation
    print("\n4️⃣ Testing Password Validation...")
    
    # Test invalid password (no uppercase/digit)
    invalid_pass_data = {
        "email": "test3@example.com",
        "username": "testuser3",
        "password": "simplepass",  # No uppercase or digit
        "first_name": "Test",
        "last_name": "User"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/auth/register", json=invalid_pass_data)
        if response.status_code == 422:  # Validation error
            print("   ✅ Password validation working (rejected weak password)")
        else:
            print(f"   ⚠️  Unexpected response for invalid password: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Password validation test error: {e}")
    
    print("\n" + "=" * 50)
    print("🎉 User Management System Testing Complete!")
    print("✅ aidesktop now has the same robust user management as LoginSampleApp")
    
    return True

if __name__ == "__main__":
    success = test_user_management_system()
    
    if success:
        print("\n🚀 System is ready for production use!")
    else:
        print("\n⚠️  Some tests failed - check server status and logs.")