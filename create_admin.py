# Admin User Creation Script
# Run this after starting your backend server

import requests
import json

# Backend URL
BASE_URL = "http://localhost:8000"

# Admin setup data
admin_data = {
    "admin_email": "admin@company.com",
    "admin_password": "AdminPass123", 
    "admin_first_name": "Super",
    "admin_last_name": "Admin",
    "setup_key": "admin_setup_2025"
}

def create_first_admin():
    try:
        print("Creating first admin user...")
        print(f"Email: {admin_data['admin_email']}")
        print(f"Password: {admin_data['admin_password']}")
        
        response = requests.post(
            f"{BASE_URL}/api/admin/auth/setup",
            data=admin_data,
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Admin user created successfully!")
            print(f"Admin ID: {result.get('user', {}).get('id')}")
            print(f"Email: {result.get('user', {}).get('email')}")
            print(f"Type: {result.get('user', {}).get('user_type')}")
            print("\n🎉 You can now login to admin dashboard!")
            print("1. Go to: http://localhost:5173/login")
            print("2. Click 'Admin Portal' button")
            print("3. Login with:")
            print(f"   Email: {admin_data['admin_email']}")
            print(f"   Password: {admin_data['admin_password']}")
            
        else:
            print(f"❌ Error creating admin user: {response.status_code}")
            print(f"Response: {response.text}")
            
    except requests.exceptions.ConnectionError:
        print("❌ Error: Could not connect to backend server")
        print("Make sure your backend is running on http://localhost:8000")
        print("Run: python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000")
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")

if __name__ == "__main__":
    create_first_admin()