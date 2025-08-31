import requests

url = 'http://localhost:5000/api/auth/login'
data = {'email': 'admin@example.com', 'password': 'admin123'}
headers = {'Origin': 'http://localhost:8082', 'Content-Type': 'application/json'}
response = requests.post(url, json=data, headers=headers)
print('Status:', response.status_code)
print('Headers:')
for k, v in response.headers.items():
    print(f'{k}: {v}')
print('Body:', response.text)