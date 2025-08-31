import requests
import json

# Configuration
BASE_URL = 'http://localhost:5000'
LOGIN_URL = f'{BASE_URL}/api/auth/login'
CONTRATS_URL = f'{BASE_URL}/api/contrats/'

# Credentials (use your admin credentials)
credentials = {
    'username': 'admin',
    'password': 'admin123'
}

# Login to get token
login_response = requests.post(LOGIN_URL, json=credentials)
print('Login Status:', login_response.status_code)
print('Login Response:', login_response.text)

if login_response.status_code == 200:
    token = login_response.json().get('access_token')
    headers = {
        'Authorization': f'Bearer {token}',
        'Content-Type': 'application/json'
    }

    # Get contrats
    contrats_response = requests.get(CONTRATS_URL, headers=headers)
    print('Contrats Status:', contrats_response.status_code)
    print('Contrats Response:', json.dumps(contrats_response.json(), indent=2))
else:
    print('Login failed')