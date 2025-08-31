import requests
import json

# Test de l'API pour vérifier les données
base_url = "http://localhost:5000"

print("=== Test de connexion au backend ===")
try:
    # Test 1: Vérifier si le serveur est accessible
    response = requests.get(f"{base_url}/api/agences", params={
        "page": 1,
        "limit": 10,
        "sortBy": "nom",
        "sortOrder": "asc"
    })
    
    print(f"Status code: {response.status_code}")
    print(f"Content-Type: {response.headers.get('content-type', 'N/A')}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"\n=== Structure de la réponse ===")
        print(f"Total enregistrements: {data.get('total', 'N/A')}")
        print(f"Page actuelle: {data.get('page', 'N/A')}")
        print(f"Nombre de pages: {data.get('totalPages', 'N/A')}")
        
        if 'data' in data and data['data']:
            print(f"\n=== Première agence ===")
            first_agence = data['data'][0]
            print(f"ID: {first_agence.get('id', 'N/A')}")
            print(f"Nom: {first_agence.get('nom', 'N/A')}")
            print(f"Email: {first_agence.get('email', 'N/A')}")
            print(f"Ville: {first_agence.get('ville', 'N/A')}")
            
            # Vérifier si ce sont des données fictives
            mock_names = ['Immobilier Dakar Premium', 'Sénégal Habitat']
            if first_agence.get('nom') in mock_names:
                print("\n⚠️  ATTENTION: Ces données semblent être des données fictives!")
            else:
                print("\n✅ Ces données semblent être des données réelles de la base de données")
        else:
            print("\n❌ Aucune donnée trouvée")
    else:
        print(f"\n❌ Erreur: {response.status_code}")
        print(response.text)

except Exception as e:
    print(f"❌ Erreur de connexion: {e}")
    print("\nAssurez-vous que le serveur backend est en cours d'exécution sur localhost:5000")