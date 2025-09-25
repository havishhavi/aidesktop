import requests
import json

def test_complete_auth_flow():
    """Test all authentication methods with consistent token format"""
    base_url = "http://localhost:8000"
    
    print("🔧 Testing Complete Authentication Flow...")
    print("="*60)
    
    # Test 1: Regular User Registration and Login
    print("\n1️⃣  TESTING REGULAR USER FLOW")
    print("-" * 40)
    
    # Register a new user
    register_data = {
        "email": "testuser2@example.com",
        "username": "testuser2", 
        "password": "TestPass123",
        "first_name": "Test",
        "last_name": "User"
    }
    
    try:
        print("   📝 Registering new user...")
        response = requests.post(f"{base_url}/api/auth/register", json=register_data)
        if response.status_code == 201:
            user_info = response.json()
            print(f"   ✅ Registration successful: {user_info['email']}")
        else:
            print(f"   ⚠️  Registration response: {response.status_code}")
            
        # Login the user
        print("   🔐 Logging in user...")
        login_data = {
            "email": "testuser2@example.com",
            "password": "TestPass123"
        }
        
        response = requests.post(f"{base_url}/api/auth/login", json=login_data)
        if response.status_code == 200:
            result = response.json()
            user_token = result['access_token']
            print(f"   ✅ User login successful!")
            print(f"      Token: {user_token[:50]}...")
            
            # Test accessing user profile
            print("   👤 Testing profile access...")
            headers = {"Authorization": f"Bearer {user_token}"}
            response = requests.get(f"{base_url}/api/users/me", headers=headers)
            
            if response.status_code == 200:
                profile = response.json()
                print(f"   ✅ Profile access successful!")
                print(f"      User: {profile['email']} ({profile['user_type']})")
            else:
                print(f"   ❌ Profile access failed: {response.status_code}")
                print(f"      Error: {response.text}")
                
            # Test that user CANNOT access admin endpoints
            print("   🚫 Testing admin endpoint access (should fail)...")
            response = requests.get(f"{base_url}/api/admin/dashboard/stats", headers=headers)
            
            if response.status_code == 403:
                print(f"   ✅ Admin access properly blocked!")
            elif response.status_code == 401:
                print(f"   ⚠️  Got 401 instead of 403, but access blocked")
            else:
                print(f"   ❌ Unexpected response: {response.status_code}")
                
        else:
            print(f"   ❌ User login failed: {response.status_code}")
            print(f"      Error: {response.text}")
            
    except Exception as e:
        print(f"   ❌ Regular user test failed: {str(e)}")
    
    # Test 2: Admin Login Flow
    print("\n2️⃣  TESTING ADMIN USER FLOW")
    print("-" * 40)
    
    try:
        print("   🔐 Logging in as admin...")
        admin_login = {
            "username": "admin@company.com",
            "password": "AdminPass123"
        }
        
        response = requests.post(f"{base_url}/api/admin/auth/login", data=admin_login)
        if response.status_code == 200:
            result = response.json()
            admin_token = result['access_token']
            print(f"   ✅ Admin login successful!")
            print(f"      User: {result['user']['email']}")
            print(f"      Type: {result['user']['user_type']}")
            
            # Test admin dashboard access
            print("   📊 Testing admin dashboard...")
            headers = {"Authorization": f"Bearer {admin_token}"}
            response = requests.get(f"{base_url}/api/admin/dashboard/stats", headers=headers)
            
            if response.status_code == 200:
                stats = response.json()
                print(f"   ✅ Admin dashboard access successful!")
                print(f"      Total users: {stats['users']['total']}")
                print(f"      Admin users: {stats['users']['admins']}")
            else:
                print(f"   ❌ Admin dashboard failed: {response.status_code}")
                print(f"      Error: {response.text}")
                
            # Test user management access
            print("   👥 Testing user management...")
            response = requests.get(f"{base_url}/api/admin/users", headers=headers)
            
            if response.status_code == 200:
                users = response.json()
                print(f"   ✅ User management access successful!")
                print(f"      Found {len(users)} users")
            else:
                print(f"   ❌ User management failed: {response.status_code}")
                
        else:
            print(f"   ❌ Admin login failed: {response.status_code}")
            print(f"      Error: {response.text}")
            
    except Exception as e:
        print(f"   ❌ Admin test failed: {str(e)}")
    
    # Test 3: Cross-Portal Access Prevention
    print("\n3️⃣  TESTING PORTAL SEPARATION")
    print("-" * 40)
    
    try:
        # Try admin user on regular login
        print("   🚫 Testing admin user on regular login (should fail)...")
        admin_regular_login = {
            "email": "admin@company.com",
            "password": "AdminPass123"
        }
        
        response = requests.post(f"{base_url}/api/auth/login", json=admin_regular_login)
        if response.status_code == 401:
            print(f"   ✅ Admin blocked from regular login!")
            print(f"      Message: {response.json().get('detail', 'No message')}")
        else:
            print(f"   ⚠️  Unexpected response: {response.status_code}")
            
        # Try regular user on admin login (if we have one)
        print("   🚫 Testing regular user on admin login (should fail)...")
        user_admin_login = {
            "username": "testuser2@example.com",
            "password": "TestPass123"
        }
        
        response = requests.post(f"{base_url}/api/admin/auth/login", data=user_admin_login)
        if response.status_code == 401:
            print(f"   ✅ Regular user blocked from admin login!")
            print(f"      Message: {response.json().get('detail', 'No message')}")
        else:
            print(f"   ⚠️  Unexpected response: {response.status_code}")
            
    except Exception as e:
        print(f"   ❌ Portal separation test failed: {str(e)}")
    
    print("\n" + "="*60)
    print("🎯 AUTHENTICATION FLOW TEST COMPLETE!")
    print("="*60)

if __name__ == "__main__":
    test_complete_auth_flow()