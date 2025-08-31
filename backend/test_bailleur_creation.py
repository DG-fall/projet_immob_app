import requests
import json

url = "http://127.0.0.1:5000/api/bailleurs/"

login_url = "http://127.0.0.1:5000/api/auth/login"
login_data = {"username": "admin", "password": "admin123"}

try:
    login_response = requests.post(login_url, headers={"Content-Type": "application/json"}, data=json.dumps(login_data))
    login_response.raise_for_status()
    access_token = login_response.json()["access_token"]
    headers = {"Content-Type": "application/json", "Authorization": f"Bearer {access_token}"}
    print("Successfully logged in and obtained token.")
except requests.exceptions.HTTPError as errh:
    print ("Login Http Error:",errh)
    print ("Login Response Status Code:", login_response.status_code)
    print ("Login Response Body:", login_response.text)
    exit()
except Exception as e:
    print("Login failed:", e)
    exit()

headers = {"Content-Type": "application/json", "Authorization": f"Bearer {access_token}"}
data = {
    "nom": "Test Bailleur",
    "prenom": "",
    "telephone": "1234567890",
    "email": "test.bailleur@example.com",
    "adresse": "123 Test St",
    "dateNaissance": "1990-01-01",

    "profession": "Developer",
    "tauxGerance": 0.5,
    "iban": "",
    "banque": "",
    "notes": "Test notes",
    "typePersonne": "PHYSIQUE"
}

try:
    response = requests.post(url, headers=headers, data=json.dumps(data))
    response.raise_for_status() # Raise an HTTPError for bad responses (4xx or 5xx)
    print("Response Status Code:", response.status_code)
    print("Response Body:", response.json())
except requests.exceptions.HTTPError as errh:
    print ("Http Error:",errh)
    print ("Response Status Code:", response.status_code)
    print ("Response Body:", response.text)
except requests.exceptions.ConnectionError as errc:
    print ("Error Connecting:",errc)
except requests.exceptions.Timeout as errt:
    print ("Timeout Error:",errt)
except requests.exceptions.RequestException as err:
    print ("OOps: Something Else",err)