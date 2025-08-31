import requests
import json

# Test the login endpoint
try:
    response = requests.post(
        'http://localhost:8082/api/auth/login',
        json={"username": "admin", "password": "admin123"},
        headers={"Content-Type": "application/json"}
    )
    
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.text}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"Login successful!")
        print(f"Access Token: {data.get('access_token', 'No token')[:20]}...")
        print(f"User: {data.get('user', {}).get('username')}")
    else:
        print("Login failed")
        
except Exception as e:
    print(f"Error: {e}")
    print("Make sure the backend is running on localhost:5000")