#!/usr/bin/env python3
"""Test script to verify the name fields functionality"""
import asyncio
import requests
import json

BASE_URL = "http://localhost:8000"

async def test_name_fields():
    print("Testing name fields functionality...")
    
    # Test 1: Register user with first_name and last_name
    print("\n1. Testing registration with first_name and last_name:")
    
    user_data = {
        "username": "test_user_1",
        "email": "test1@example.com",
        "password": "password123",
        "first_name": "John",
        "last_name": "Doe"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/auth/register", json=user_data)
        print(f"Registration response status: {response.status_code}")
        
        if response.status_code == 200 or response.status_code == 201:
            result = response.json()
            print(f"Registration successful:")
            print(f"- User ID: {result.get('user', {}).get('id')}")
            print(f"- Username: {result.get('user', {}).get('username')}")
            print(f"- Email: {result.get('user', {}).get('email')}")
            print(f"- First Name: {result.get('user', {}).get('first_name')}")
            print(f"- Last Name: {result.get('user', {}).get('last_name')}")
            print(f"- Full Name: {result.get('user', {}).get('full_name')}")
        else:
            print(f"Registration failed: {response.text}")
            
    except Exception as e:
        print(f"Error during registration: {e}")
    
    # Test 2: Register user with full_name (should be split)
    print("\n2. Testing registration with full_name:")
    
    user_data_2 = {
        "username": "test_user_2",
        "email": "test2@example.com",
        "password": "password123",
        "full_name": "Jane Smith"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/auth/register", json=user_data_2)
        print(f"Registration response status: {response.status_code}")
        
        if response.status_code == 200 or response.status_code == 201:
            result = response.json()
            print(f"Registration successful:")
            print(f"- User ID: {result.get('user', {}).get('id')}")
            print(f"- Username: {result.get('user', {}).get('username')}")
            print(f"- Email: {result.get('user', {}).get('email')}")
            print(f"- First Name: {result.get('user', {}).get('first_name')}")
            print(f"- Last Name: {result.get('user', {}).get('last_name')}")
            print(f"- Full Name: {result.get('user', {}).get('full_name')}")
        else:
            print(f"Registration failed: {response.text}")
            
    except Exception as e:
        print(f"Error during registration: {e}")

if __name__ == "__main__":
    asyncio.run(test_name_fields())