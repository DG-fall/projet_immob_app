import sys
import os

# Add backend path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

from app import create_app, db
from app.models.user import User
from werkzeug.security import generate_password_hash

app = create_app('development')

with app.app_context():
    # Find admin user
    admin = User.query.filter_by(email='admin@example.com').first()
    if admin:
        # Reset password to 'admin123'
        admin.password_hash = generate_password_hash('admin123')
        db.session.commit()
        print("Admin password reset to: admin123")
        
        # Verify the user exists
        print(f"User: {admin.email}")
        print(f"Username: {admin.username}")
        print(f"Role: {admin.role}")
    else:
        print("Admin user not found")
        
    # List all users
    users = User.query.all()
    for user in users:
        print(f"User: {user.email} ({user.username})")