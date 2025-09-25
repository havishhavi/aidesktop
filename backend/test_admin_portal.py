"""
Test admin setup and login functionality
"""
import requests
import json

BASE_URL = "http://localhost:8000"

def test_admin_setup():
    """Test setting up the first admin user"""
    
    setup_data = {
        "admin_email": "admin@example.com",
        "admin_password": "AdminPass123",
        "admin_first_name": "System",
        "admin_last_name": "Administrator",
        "setup_key": "admin_setup_2025"
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/admin/auth/setup",
            data=setup_data
        )
        
        print(f"Admin Setup Response Status: {response.status_code}")
        print(f"Admin Setup Response: {response.json()}")
        
        if response.status_code == 200:
            return response.json()["access_token"]
        else:
            print("Admin setup failed")
            return None
            
    except Exception as e:
        print(f"Error testing admin setup: {str(e)}")
        return None

def test_admin_login():
    """Test admin login"""
    
    login_data = {
        "username": "admin@example.com",
        "password": "AdminPass123"
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/admin/auth/login",
            data=login_data
        )
        
        print(f"Admin Login Response Status: {response.status_code}")
        print(f"Admin Login Response: {response.json()}")
        
        if response.status_code == 200:
            return response.json()["access_token"]
        else:
            print("Admin login failed")
            return None
            
    except Exception as e:
        print(f"Error testing admin login: {str(e)}")
        return None

def test_user_login_blocked():
    """Test that admin cannot login through user portal"""
    
    login_data = {
        "username": "admin@example.com",
        "password": "AdminPass123"
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/auth/login",  # User login endpoint
            data=login_data
        )
        
        print(f"User Portal Login (Admin) Response Status: {response.status_code}")
        print(f"User Portal Login (Admin) Response: {response.json()}")
        
        # Should be 401 Unauthorized
        return response.status_code == 401
            
    except Exception as e:
        print(f"Error testing user login block: {str(e)}")
        return False

def test_admin_dashboard(access_token):
    """Test admin dashboard access"""
    
    headers = {"Authorization": f"Bearer {access_token}"}
    
    try:
        response = requests.get(
            f"{BASE_URL}/api/admin/dashboard/stats",
            headers=headers
        )
        
        print(f"Admin Dashboard Response Status: {response.status_code}")
        print(f"Admin Dashboard Response: {response.json()}")
        
        return response.status_code == 200
            
    except Exception as e:
        print(f"Error testing admin dashboard: {str(e)}")
        return False

def test_user_management(access_token):
    """Test user management functionality"""
    
    headers = {"Authorization": f"Bearer {access_token}"}
    
    try:
        response = requests.get(
            f"{BASE_URL}/api/admin/users",
            headers=headers
        )
        
        print(f"User Management Response Status: {response.status_code}")
        print(f"User Management Response: {response.json()}")
        
        return response.status_code == 200
            
    except Exception as e:
        print(f"Error testing user management: {str(e)}")
        return False

if __name__ == "__main__":
    print("🚀 Testing Admin Portal Implementation")
    print("=" * 50)
    
    # Test 1: Setup admin user
    print("\n1. Testing Admin Setup...")
    token = test_admin_setup()
    
    if not token:
        print("❌ Admin setup failed, trying login...")
        token = test_admin_login()
    
    if token:
        print("✅ Admin authentication successful!")
        
        # Test 2: Portal separation
        print("\n2. Testing Portal Separation...")
        blocked = test_user_login_blocked()
        if blocked:
            print("✅ Admin correctly blocked from user portal!")
        else:
            print("❌ Portal separation not working")
        
        # Test 3: Admin dashboard
        print("\n3. Testing Admin Dashboard...")
        dashboard_works = test_admin_dashboard(token)
        if dashboard_works:
            print("✅ Admin dashboard accessible!")
        else:
            print("❌ Admin dashboard not working")
        
        # Test 4: User management
        print("\n4. Testing User Management...")
        user_mgmt_works = test_user_management(token)
        if user_mgmt_works:
            print("✅ User management working!")
        else:
            print("❌ User management not working")
    
    else:
        print("❌ Could not authenticate admin user")
    
    print("\n🎉 Admin Portal Testing Complete!")