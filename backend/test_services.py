import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from app.models import User, Notification, NotificationPush
from app.services import AuthService, BailleurService, BienService

# Créer l'application Flask
app = create_app()

# Utiliser le contexte de l'application
with app.app_context():
    # Tester le service d'authentification
    print("\n=== Test du service d'authentification ===")
    user, access_token, refresh_token = AuthService.authenticate_user('admin', 'admin123')
    if user:
        print(f"Authentification réussie pour l'utilisateur: {user.username}")
        print(f"Token d'accès généré: {access_token[:20]}...")
    else:
        print("Échec de l'authentification. Vérifiez les identifiants.")
    
    # Tester le service des bailleurs
    print("\n=== Test du service des bailleurs ===")
    bailleurs = BailleurService.get_all_bailleurs(1)  # Agence ID 1
    print(f"Nombre de bailleurs trouvés: {len(bailleurs)}")
    
    # Tester le service des biens
    print("\n=== Test du service des biens ===")
    biens = BienService.get_all_biens(1)  # Agence ID 1
    print(f"Nombre de biens trouvés: {len(biens)}")
    
    print("\nTests terminés avec succès!")