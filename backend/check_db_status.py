import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from app.models import User, Bailleur

app = create_app('development')

def check_database():
    with app.app_context():
        try:
            # Créer les tables si elles n'existent pas
            db.create_all()
            print("✓ Tables créées avec succès")
            
            # Vérifier les utilisateurs
            users = User.query.all()
            print(f"✓ Nombre d'utilisateurs: {len(users)}")
            
            if users:
                for user in users:
                    print(f"  - User: {user.email}, Agence: {user.agence_id}")
            
            # Vérifier les bailleurs
            bailleurs = Bailleur.query.all()
            print(f"✓ Nombre de bailleurs: {len(bailleurs)}")
            
            if bailleurs:
                for bailleur in bailleurs:
                    print(f"  - Bailleur: {bailleur.prenom} {bailleur.nom}, Agence: {bailleur.agence_id}")
            
            return True
            
        except Exception as e:
            print(f"✗ Erreur: {str(e)}")
            return False

if __name__ == "__main__":
    check_database()