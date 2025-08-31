from app.models import User
from app import db
from datetime import datetime
from flask_jwt_extended import create_access_token, create_refresh_token

class AuthService:
    @staticmethod
    def authenticate_user(username, password):
        """Authentifie un utilisateur et retourne les tokens JWT"""
        user = User.query.filter_by(username=username).first()
        
        if not user or not user.check_password(password):
            return None, None, None
            
        if not user.is_active:
            return None, None, None
            
        # Mise à jour de la date de dernière connexion
        user.last_login = datetime.utcnow()
        db.session.commit()
        
        # Création des tokens
        access_token = create_access_token(identity=user.id)
        refresh_token = create_refresh_token(identity=user.id)
        
        return user, access_token, refresh_token
    
    @staticmethod
    def create_user(data, created_by_user_id=None):
        """Crée un nouvel utilisateur"""
        # Vérification que l'utilisateur n'existe pas déjà
        if User.query.filter_by(username=data['username']).first():
            return None, "Username already exists"
            
        if User.query.filter_by(email=data['email']).first():
            return None, "Email already exists"
            
        # Création du nouvel utilisateur
        new_user = User(
            username=data['username'],
            email=data['email'],
            nom=data.get('nom'),
            prenom=data.get('prenom'),
            telephone=data.get('telephone'),
            role=data['role'],
            agence_id=data['agence_id'],
            is_active=data.get('is_active', True)
        )
        new_user.set_password(data['password'])
        
        db.session.add(new_user)
        db.session.commit()
        
        return new_user, None
    
    @staticmethod
    def change_password(user_id, old_password, new_password):
        """Change le mot de passe d'un utilisateur"""
        user = User.query.get(user_id)
        
        if not user:
            return False, "User not found"
            
        if not user.check_password(old_password):
            return False, "Incorrect old password"
            
        user.set_password(new_password)
        db.session.commit()
        
        return True, None
    
    @staticmethod
    def get_user_by_id(user_id):
        """Récupère un utilisateur par son ID"""
        return User.query.get(user_id)
    
    @staticmethod
    def update_user(user_id, data):
        """Met à jour les informations d'un utilisateur"""
        user = User.query.get(user_id)
        
        if not user:
            return None, "User not found"
            
        # Mise à jour des champs de l'utilisateur
        if 'email' in data:
            # Vérification que l'email n'est pas déjà utilisé par un autre utilisateur
            existing_user = User.query.filter_by(email=data['email']).first()
            if existing_user and existing_user.id != user_id:
                return None, "Email already exists"
            user.email = data['email']
            
        if 'nom' in data:
            user.nom = data['nom']
        if 'prenom' in data:
            user.prenom = data['prenom']
        if 'telephone' in data:
            user.telephone = data['telephone']
        if 'role' in data:
            user.role = data['role']
        if 'is_active' in data:
            user.is_active = data['is_active']
            
        db.session.commit()
        
        return user, None