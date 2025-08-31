import requests
import json

# Test the login endpoint directly
try:
    url = "http://localhost:5000/api/auth/login"
    headers = {"Content-Type": "application/json"}
    data = {"username": "admin", "password": "admin123"}
    
    response = requests.post(url, headers=headers, json=data)
    
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.text}")
    
    if response.status_code == 200:
        result = response.json()
        print(f"Login successful! Token: {result.get('access_token', 'No token')[:20]}...")
    else:
        print(f"Login failed with status {response.status_code}")
        
except requests.exceptions.ConnectionError as e:
    print(f"Connection error: {e}")
    print("Backend server might not be running on localhost:5000")
except Exception as e:
    print(f"Error: {e}")