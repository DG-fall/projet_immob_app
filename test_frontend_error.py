import requests
import json

# Test exact same data as frontend sends
base_url = "http://localhost:5000/api"

# Login first
login_url = f"{base_url}/auth/login"
login_data = {
    "username": "admin",
    "password": "admin123"
}

login_response = requests.post(login_url, json=login_data)
token = login_response.json().get('access_token')

# Test with invalid data to trigger 400 error
headers = {
    "Authorization": f"Bearer {token}",
    "Content-Type": "application/json"
}

# Test 1: Missing required field (nom)
invalid_data = {
    "prenom": "Bailleur",
    "email": "invalid@example.com",
    "telephone": "0123456789",
    "adresse": "123 Test Street",
    "taux_gerance": 10.50,
    "statut": "ACTIF",
    "notes": "Test"
}

print("Testing with missing 'nom' field...")
response = requests.post(f"{base_url}/bailleurs/", json=invalid_data, headers=headers)
print(f"Status: {response.status_code}")
print(f"Response: {response.text}")

# Test 2: Invalid email format
invalid_email_data = {
    "nom": "Test",
    "prenom": "Bailleur",
    "email": "invalid-email",
    "telephone": "0123456789",
    "adresse": "123 Test Street",
    "taux_gerance": 10.50,
    "statut": "ACTIF",
    "notes": "Test"
}

print("\nTesting with invalid email format...")
response2 = requests.post(f"{base_url}/bailleurs/", json=invalid_email_data, headers=headers)
print(f"Status: {response2.status_code}")
print(f"Response: {response2.text}")

# Test 3: Duplicate email
duplicate_data = {
    "nom": "Test",
    "prenom": "Bailleur",
    "email": "testweb@example.com",  # Already exists
    "telephone": "0123456789",
    "adresse": "123 Test Street",
    "taux_gerance": 10.50,
    "statut": "ACTIF",
    "notes": "Test"
}

print("\nTesting with duplicate email...")
response3 = requests.post(f"{base_url}/bailleurs/", json=duplicate_data, headers=headers)
print(f"Status: {response3.status_code}")
print(f"Response: {response3.text}")