from app import create_app, db
from app.models import User

app = create_app()

with app.app_context():
    user = User.query.filter_by(username='admin').first()
    if user:
        print(f'Current role: {user.role}')
        user.role = 'SUPER_ADMIN'
        db.session.commit()
        print('Role updated to SUPER_ADMIN')
    else:
        print('User admin not found')