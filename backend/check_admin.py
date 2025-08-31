from app import db, create_app
from app.models import User, Agence

app = create_app()

with app.app_context():
    # Check if admin user exists
    admin = User.query.filter_by(username='admin').first()
    if admin:
        print(f"Admin user found: {admin.username} ({admin.email})")
        print(f"Active: {admin.is_active}")
        print(f"Role: {admin.role}")
    else:
        print("Admin user not found")
        
        # Check if any agency exists
        agency = Agence.query.first()
        if not agency:
            print("Creating default agency...")
            agency = Agence(
                nom="Agence Principale",
                adresse="123 Rue Principale",
                telephone="0123456789",
                email="contact@agence.com",
                siret="12345678901234"
            )
            db.session.add(agency)
            db.session.commit()
            print(f"Default agency created with ID: {agency.id}")
        
        # Create admin user
        print("Creating admin user...")
        admin = User(
            username='admin',
            email='admin@example.com',
            nom='Admin',
            prenom='System',
            role='ADMIN',
            is_active=True,
            agence_id=agency.id
        )
        admin.set_password('admin123')
        db.session.add(admin)
        db.session.commit()
        print("Admin user created successfully!")
        print("Username: admin")
        print("Password: admin123")
        print("Agency ID:", agency.id)