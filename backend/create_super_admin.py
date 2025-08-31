from app import create_app, db
from app.models import User, Agence

app = create_app('default')

with app.app_context():
    # Vérifier l'utilisateur actuel
    current_user = User.query.filter_by(username='admin').first()
    if current_user:
        print(f"Utilisateur actuel: {current_user.username}")
        print(f"Rôle actuel: {current_user.role}")
    
    # Vérifier si superadmin existe déjà
    super_admin = User.query.filter_by(username='superadmin').first()
    if not super_admin:
        # Créer une agence pour le super admin
        agence = Agence(nom='Admin Central', pays='Sénégal')
        db.session.add(agence)
        db.session.commit()
        
        # Créer le super admin
        super_admin = User(
            username='superadmin',
            email='superadmin@example.com',
            role='SUPER_ADMIN',
            agence_id=agence.id
        )
        super_admin.set_password('superadmin123')
        db.session.add(super_admin)
        db.session.commit()
        
        print("✅ Super admin créé avec succès!")
        print("Identifiants:")
        print("  Username: superadmin")
        print("  Password: superadmin123")
        print("  Rôle: SUPER_ADMIN")
    else:
        print("ℹ️  Le super admin existe déjà:")
        print(f"  Username: {super_admin.username}")
        print(f"  Rôle: {super_admin.role}")
        print("  Password: superadmin123")