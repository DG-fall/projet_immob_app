import requests

url = 'http://localhost:5000/api/auth/login'
response = requests.options(url)
with open('cors_headers.txt', 'w', encoding='utf-8') as f:
    f.write(f'Status: {response.status_code}\n')
    f.write('Headers:\n')
    for k, v in response.headers.items():
        f.write(f'{k}: {v}\n')