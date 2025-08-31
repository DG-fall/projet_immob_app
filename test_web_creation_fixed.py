import requests
import json

# Simuler la création d'un bailleur comme le fait le frontend
# URL de base
base_url = "http://localhost:5000/api"

# D'abord, obtenir un token valide
login_url = f"{base_url}/auth/login"
login_data = {
    "username": "admin",  # Using username instead of email
    "password": "admin123"
}

try:
    print("Tentative de connexion...")
    login_response = requests.post(login_url, json=login_data)
    print(f"Statut de connexion: {login_response.status_code}")
    
    if login_response.status_code == 200:
        login_result = login_response.json()
        token = login_result.get('access_token')
        print(f"Token obtenu: {token[:20]}...")
        
        # Maintenant créer un bailleur
        create_url = f"{base_url}/bailleurs/"
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }
        
        bailleur_data = {
            "nom": "Test Web",
            "prenom": "Bailleur",
            "email": "testweb@example.com",
            "telephone": "0123456789",
            "adresse": "123 Test Street",
            "taux_gerance": 10.50,
            "statut": "ACTIF",
            "notes": "Test création via web"
        }
        
        print("\nTentative de création du bailleur...")
        print("Données envoyées:", json.dumps(bailleur_data, indent=2))
        
        create_response = requests.post(create_url, json=bailleur_data, headers=headers)
        print(f"\nStatut de création: {create_response.status_code}")
        
        if create_response.status_code == 201:
            result = create_response.json()
            print("Bailleur créé avec succès:", json.dumps(result, indent=2))
        else:
            print("Erreur lors de la création:")
            print("Statut:", create_response.status_code)
            print("Réponse:", create_response.text)
            
    else:
        print("Erreur de connexion:", login_response.text)
        
except Exception as e:
    print("Erreur:", str(e))