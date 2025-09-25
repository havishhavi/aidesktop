#!/usr/bin/env python3
"""
Test SSO functionality
"""
import requests
import sys

BASE_URL = "http://localhost:8000"

def test_sso_endpoints():
    """Test SSO endpoints are accessible"""
    print("🔍 Testing SSO endpoints...")
    
    # Test Google login redirect
    try:
        response = requests.get(f"{BASE_URL}/api/auth/login/google", allow_redirects=False)
        print(f"Google login endpoint: {response.status_code}")
        
        if response.status_code == 302:  # Redirect to Google
            print("✅ Google login redirect working")
            location = response.headers.get('location')
            if location and 'accounts.google.com' in location:
                print(f"✅ Redirecting to Google: {location[:100]}...")
                return True
            else:
                print(f"❌ Unexpected redirect: {location}")
                return False
        else:
            print(f"❌ Expected 302 redirect, got {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ Could not connect to server. Make sure it's running on port 8000.")
        return False
    except Exception as e:
        print(f"❌ Error testing SSO: {e}")
        return False

def check_server_health():
    """Check if server is running"""
    try:
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code == 200:
            print("✅ Server is healthy")
            return True
        else:
            print(f"❌ Server health check failed: {response.status_code}")
            return False
    except:
        print("❌ Server is not responding")
        return False

def main():
    print("🧪 Testing SSO Configuration")
    print("=" * 40)
    
    # Check server health first
    if not check_server_health():
        print("\n❌ Server is not running. Please start the server first.")
        sys.exit(1)
    
    # Test SSO endpoints
    if test_sso_endpoints():
        print("\n🎉 SSO configuration looks good!")
        print("To test full SSO flow:")
        print(f"1. Open: {BASE_URL}/api/auth/login/google")
        print("2. Complete Google OAuth")
        print("3. Check if you get redirected to frontend with token")
    else:
        print("\n❌ SSO configuration has issues")

if __name__ == "__main__":
    main()