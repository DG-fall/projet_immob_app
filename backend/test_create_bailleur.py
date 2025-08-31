import os
import sys
import requests
import json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from app.models import User

def test_create_bailleur():
    app = create_app('development')
    
    with app.app_context():
        # Obtenir un utilisateur valide
        user = User.query.first()
        if not user:
            print("❌ Aucun utilisateur trouvé")
            return
        
        print(f"✓ Utilisateur trouvé: {user.email}, Agence: {user.agence_id}")
        
        # Se connecter pour obtenir un token
        login_data = {
            "username": user.email,
            "password": "admin123"  # Mot de passe par défaut
        }
        
        try:
            login_response = requests.post(
                'http://localhost:5000/api/auth/login',
                json=login_data,
                headers={'Content-Type': 'application/json'}
            )
            
            if login_response.status_code == 200:
                token = login_response.json().get('access_token')
                print(f"✓ Token obtenu: {token[:20]}...")
                
                # Créer un bailleur
                bailleur_data = {
                    "nom": "Test",
                    "prenom": "Bailleur",
                    "email": "test.bailleur@example.com",
                    "telephone": "0123456789",
                    "taux_gerance": 10.50,
                    "adresse": "123 Test Street",
                    "statut": "ACTIF"
                }
                
                create_response = requests.post(
                    'http://localhost:5000/api/bailleurs/',
                    json=bailleur_data,
                    headers={
                        'Content-Type': 'application/json',
                        'Authorization': f'Bearer {token}'
                    }
                )
                
                print(f"✓ Statut: {create_response.status_code}")
                print(f"✓ Réponse: {create_response.text}")
                
                if create_response.status_code == 201:
                    print("✅ Bailleur créé avec succès")
                else:
                    print(f"❌ Erreur: {create_response.status_code} - {create_response.text}")
                    
            else:
                print(f"❌ Erreur de connexion: {login_response.status_code} - {login_response.text}")
                
        except Exception as e:
            print(f"❌ Erreur: {str(e)}")

if __name__ == "__main__":
    test_create_bailleur()