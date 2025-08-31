from app.models import Penalite, Contrat
from app import db
from datetime import datetime

class PenaliteService:
    @staticmethod
    def get_all_penalites(agence_id):
        """Récupère toutes les pénalités d'une agence"""
        return Penalite.query.filter_by(agence_id=agence_id).all()
    
    @staticmethod
    def get_penalite_by_id(penalite_id, agence_id):
        """Récupère une pénalité par son ID et vérifie qu'elle appartient à l'agence"""
        return Penalite.query.filter_by(id=penalite_id, agence_id=agence_id).first()
    
    @staticmethod
    def create_penalite(data, agence_id):
        """Crée une nouvelle pénalité"""
        # Vérification que le contrat existe et appartient à l'agence
        contrat = Contrat.query.filter_by(id=data['contrat_id'], agence_id=agence_id).first()
        if not contrat:
            return None, "Contract not found or not associated with this agency"
            
        # Création de la nouvelle pénalité
        new_penalite = Penalite(
            agence_id=agence_id,
            contrat_id=data['contrat_id'],
            type_penalite=data['type_penalite'],
            montant=data['montant'],
            date_application=data.get('date_application', datetime.utcnow()),
            description=data.get('description'),
            statut=data.get('statut', 'en_attente'),
            date_creation=datetime.utcnow()
        )
        
        db.session.add(new_penalite)
        db.session.commit()
        
        return new_penalite, None
    
    @staticmethod
    def update_penalite(penalite_id, data, agence_id):
        """Met à jour les informations d'une pénalité"""
        penalite = PenaliteService.get_penalite_by_id(penalite_id, agence_id)
        
        if not penalite:
            return None, "Penalty not found or not associated with this agency"
            
        # Mise à jour des champs
        if 'type_penalite' in data:
            penalite.type_penalite = data['type_penalite']
        if 'montant' in data:
            penalite.montant = data['montant']
        if 'date_application' in data:
            penalite.date_application = data['date_application']
        if 'description' in data:
            penalite.description = data['description']
        if 'statut' in data:
            penalite.statut = data['statut']
            
        db.session.commit()
        
        return penalite, None
    
    @staticmethod
    def delete_penalite(penalite_id, agence_id):
        """Supprime une pénalité"""
        penalite = PenaliteService.get_penalite_by_id(penalite_id, agence_id)
        
        if not penalite:
            return False, "Penalty not found or not associated with this agency"
            
        db.session.delete(penalite)
        db.session.commit()
        
        return True, None
    
    @staticmethod
    def get_penalites_by_contrat(contrat_id, agence_id):
        """Récupère toutes les pénalités d'un contrat"""
        return Penalite.query.filter_by(contrat_id=contrat_id, agence_id=agence_id).all()
    
    @staticmethod
    def get_penalites_by_statut(statut, agence_id):
        """Récupère toutes les pénalités d'une agence par statut"""
        return Penalite.query.filter_by(statut=statut, agence_id=agence_id).all()