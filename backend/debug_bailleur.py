import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from app.models import User, Bailleur

def debug_bailleur_creation():
    app = create_app('development')
    
    with app.app_context():
        try:
            # Obtenir un utilisateur valide
            user = User.query.first()
            if not user:
                print("❌ Aucun utilisateur trouvé")
                return
            
            print(f"✓ Utilisateur trouvé: {user.email}, Agence: {user.agence_id}")
            
            # Créer un bailleur directement
            new_bailleur = Bailleur(
                nom="Test",
                prenom="Bailleur",
                telephone="0123456789",
                email="test.bailleur@example.com",
                adresse="123 Test Street",
                taux_gerance=10.50,
                statut="ACTIF",
                agence_id=user.agence_id
            )
            
            db.session.add(new_bailleur)
            db.session.commit()
            
            print("✅ Bailleur créé avec succès!")
            print(f"✓ ID: {new_bailleur.id}")
            print(f"✓ Nom: {new_bailleur.nom} {new_bailleur.prenom}")
            
            # Vérifier tous les bailleurs
            bailleurs = Bailleur.query.all()
            print(f"✓ Total bailleurs: {len(bailleurs)}")
            
        except Exception as e:
            print(f"❌ Erreur lors de la création: {str(e)}")
            print(f"❌ Type d'erreur: {type(e).__name__}")
            db.session.rollback()

if __name__ == "__main__":
    debug_bailleur_creation()