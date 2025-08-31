from app.models import Agence
from app import db
from datetime import datetime

class AgenceService:
    @staticmethod
    def get_all_agences():
        """Récupère toutes les agences"""
        return Agence.query.all()
    
    @staticmethod
    def get_agence_by_id(agence_id):
        """Récupère une agence par son ID"""
        return Agence.query.get(agence_id)
    
    @staticmethod
    def create_agence(data):
        """Crée une nouvelle agence"""
        # Vérification que le nom n'est pas déjà utilisé
        if Agence.query.filter_by(nom=data['nom']).first():
            return None, "Agency name already exists"
            
        # Création de la nouvelle agence
        new_agence = Agence(
            nom=data['nom'],
            adresse=data.get('adresse'),
            telephone=data.get('telephone'),
            email=data.get('email'),
            site_web=data.get('site_web'),
            logo_url=data.get('logo_url'),
            date_creation=datetime.utcnow()
        )
        
        db.session.add(new_agence)
        db.session.commit()
        
        return new_agence, None
    
    @staticmethod
    def update_agence(agence_id, data):
        """Met à jour les informations d'une agence"""
        agence = Agence.query.get(agence_id)
        
        if not agence:
            return None, "Agency not found"
            
        # Vérification que le nom n'est pas déjà utilisé par une autre agence
        if 'nom' in data:
            existing_agence = Agence.query.filter_by(nom=data['nom']).first()
            if existing_agence and existing_agence.id != agence_id:
                return None, "Agency name already exists"
            agence.nom = data['nom']
            
        # Mise à jour des autres champs
        if 'adresse' in data:
            agence.adresse = data['adresse']
        if 'telephone' in data:
            agence.telephone = data['telephone']
        if 'email' in data:
            agence.email = data['email']
        if 'site_web' in data:
            agence.site_web = data['site_web']
        if 'logo_url' in data:
            agence.logo_url = data['logo_url']
            
        db.session.commit()
        
        return agence, None
    
    @staticmethod
    def delete_agence(agence_id):
        """Supprime une agence"""
        agence = Agence.query.get(agence_id)
        
        if not agence:
            return False, "Agency not found"
            
        # Vérification que l'agence n'a pas d'utilisateurs, de biens, etc.
        # Cette vérification devrait être faite au niveau de l'API
        
        db.session.delete(agence)
        db.session.commit()
        
        return True, None