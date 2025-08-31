import sys
import os

# Ajouter le chemin du backend
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

from app import create_app, db
from app.models.user import User
from werkzeug.security import generate_password_hash

app = create_app('development')

with app.app_context():
    # Vérifier si l'utilisateur admin existe
    admin_user = User.query.filter_by(email='admin@example.com').first()
    
    if admin_user:
        print(f"Utilisateur admin trouvé:")
        print(f"Email: {admin_user.email}")
        print(f"Username: {admin_user.username}")
        print(f"Mot de passe hashé: {admin_user.password_hash[:20]}...")
        
        # Réinitialiser le mot de passe
        new_password = "admin123"
        admin_user.password_hash = generate_password_hash(new_password)
        db.session.commit()
        
        print(f"Mot de passe réinitialisé à: {new_password}")
    else:
        print("Utilisateur admin@example.com non trouvé")
        
    # Lister tous les utilisateurs
    all_users = User.query.all()
    print(f"\nTous les utilisateurs ({len(all_users)}):")
    for user in all_users:
        print(f"- {user.email} ({user.username})")