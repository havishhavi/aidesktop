#!/usr/bin/env python3
"""Test SSO user creation directly"""
import asyncio
import sys
import os

# Add the app directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from app.services.auth_service import AuthService
from app.repositories.user_repository import UserRepository
from app.database import SessionLocal
from app.core.container import Container

async def test_sso_user_creation():
    """Test creating an SSO user directly"""
    print("🧪 Testing SSO user creation...")
    
    # Create database session
    db = SessionLocal()
    
    try:
        # Create services
        auth_service = AuthService()
        user_repo = UserRepository(db)
        
        # Test SSO data (simulating Google OAuth response)
        sso_data = {
            "email": "test.sso@example.com",
            "first_name": "Test",
            "last_name": "SSO User",
            "sso_provider": "google",
            "sso_id": "123456789"
        }
        
        print(f"Creating SSO user: {sso_data['email']}")
        
        # Try to create/authenticate SSO user
        result = await auth_service.authenticate_sso_user(sso_data, user_repo)
        
        print("✅ SSO user created/authenticated successfully!")
        print(f"   • User ID: {result['user']['id']}")
        print(f"   • Email: {result['user']['email']}")
        print(f"   • Username: {result['user']['username']}")
        print(f"   • Name: {result['user']['first_name']} {result['user']['last_name']}")
        print(f"   • Is SSO User: {result['user']['is_sso_user']}")
        print(f"   • Is Verified: {result['user']['is_verified']}")
        print(f"   • Access Token: {result['access_token'][:20]}...")
        
        return True
        
    except Exception as e:
        print(f"❌ Error creating SSO user: {e}")
        return False
    finally:
        db.close()

def main():
    try:
        success = asyncio.run(test_sso_user_creation())
        if success:
            print("\n🎉 SSO user creation test passed!")
        else:
            print("\n❌ SSO user creation test failed!")
    except Exception as e:
        print(f"❌ Test error: {e}")

if __name__ == "__main__":
    main()