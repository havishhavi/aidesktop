import requests
import json

def test_admin_authentication():
    """Test the complete admin authentication flow"""
    base_url = "http://localhost:8000"
    
    print("🔐 Testing Admin Authentication Flow...")
    
    # Step 1: Login as admin
    print("\n1. Testing admin login...")
    login_data = {
        "username": "admin@company.com",
        "password": "AdminPass123"
    }
    
    try:
        response = requests.post(f"{base_url}/api/admin/auth/login", data=login_data)
        
        if response.status_code == 200:
            result = response.json()
            admin_token = result['access_token']
            
            print(f"✅ Admin login successful!")
            print(f"   User ID: {result['user']['id']}")
            print(f"   Email: {result['user']['email']}")
            print(f"   Type: {result['user']['user_type']}")
            print(f"   Token: {admin_token[:50]}...")
            
            # Step 2: Test dashboard access with the token
            print("\n2. Testing admin dashboard access...")
            headers = {"Authorization": f"Bearer {admin_token}"}
            
            dashboard_response = requests.get(f"{base_url}/api/admin/dashboard/stats", headers=headers)
            
            print(f"   Dashboard request status: {dashboard_response.status_code}")
            
            if dashboard_response.status_code == 200:
                stats = dashboard_response.json()
                print(f"✅ Dashboard access successful!")
                print(f"   Stats: {json.dumps(stats, indent=2)}")
            else:
                print(f"❌ Dashboard access failed: {dashboard_response.text}")
                
            # Step 3: Test user management access
            print("\n3. Testing user management access...")
            users_response = requests.get(f"{base_url}/api/admin/users", headers=headers)
            
            print(f"   Users request status: {users_response.status_code}")
            
            if users_response.status_code == 200:
                users = users_response.json()
                print(f"✅ User management access successful!")
                print(f"   Found {len(users)} users")
                for user in users[:3]:  # Show first 3 users
                    print(f"     - {user['email']} ({user['user_type']})")
            else:
                print(f"❌ User management access failed: {users_response.text}")
                
        else:
            print(f"❌ Admin login failed: {response.status_code}")
            print(f"   Error: {response.text}")
            
    except requests.exceptions.ConnectionError:
        print("❌ Error: Could not connect to backend server")
        print("   Make sure your backend is running on http://localhost:8000")
        
    except Exception as e:
        print(f"❌ Unexpected error: {str(e)}")

if __name__ == "__main__":
    test_admin_authentication()