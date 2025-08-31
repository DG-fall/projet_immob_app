from app.models import EtatLieux, Contrat
from app import db
from datetime import datetime

class EtatLieuxService:
    @staticmethod
    def get_all_etats_lieux(agence_id):
        """Récupère tous les états des lieux d'une agence"""
        return EtatLieux.query.filter_by(agence_id=agence_id).all()
    
    @staticmethod
    def get_etat_lieux_by_id(etat_lieux_id, agence_id):
        """Récupère un état des lieux par son ID et vérifie qu'il appartient à l'agence"""
        return EtatLieux.query.filter_by(id=etat_lieux_id, agence_id=agence_id).first()
    
    @staticmethod
    def create_etat_lieux(data, agence_id):
        """Crée un nouvel état des lieux"""
        # Vérification que le contrat existe et appartient à l'agence
        contrat = Contrat.query.filter_by(id=data['contrat_id'], agence_id=agence_id).first()
        if not contrat:
            return None, "Contract not found or not associated with this agency"
            
        # Création du nouvel état des lieux
        new_etat_lieux = EtatLieux(
            agence_id=agence_id,
            contrat_id=data['contrat_id'],
            type_etat=data['type_etat'],  # 'entree' ou 'sortie'
            date_etat=data.get('date_etat', datetime.utcnow()),
            observations=data.get('observations'),
            photos_urls=data.get('photos_urls'),
            signature_locataire=data.get('signature_locataire'),
            signature_bailleur=data.get('signature_bailleur'),
            date_creation=datetime.utcnow()
        )
        
        db.session.add(new_etat_lieux)
        db.session.commit()
        
        return new_etat_lieux, None
    
    @staticmethod
    def update_etat_lieux(etat_lieux_id, data, agence_id):
        """Met à jour les informations d'un état des lieux"""
        etat_lieux = EtatLieuxService.get_etat_lieux_by_id(etat_lieux_id, agence_id)
        
        if not etat_lieux:
            return None, "Inventory report not found or not associated with this agency"
            
        # Mise à jour des champs
        if 'type_etat' in data:
            etat_lieux.type_etat = data['type_etat']
        if 'date_etat' in data:
            etat_lieux.date_etat = data['date_etat']
        if 'observations' in data:
            etat_lieux.observations = data['observations']
        if 'photos_urls' in data:
            etat_lieux.photos_urls = data['photos_urls']
        if 'signature_locataire' in data:
            etat_lieux.signature_locataire = data['signature_locataire']
        if 'signature_bailleur' in data:
            etat_lieux.signature_bailleur = data['signature_bailleur']
            
        db.session.commit()
        
        return etat_lieux, None
    
    @staticmethod
    def delete_etat_lieux(etat_lieux_id, agence_id):
        """Supprime un état des lieux"""
        etat_lieux = EtatLieuxService.get_etat_lieux_by_id(etat_lieux_id, agence_id)
        
        if not etat_lieux:
            return False, "Inventory report not found or not associated with this agency"
            
        db.session.delete(etat_lieux)
        db.session.commit()
        
        return True, None
    
    @staticmethod
    def get_etats_lieux_by_contrat(contrat_id, agence_id):
        """Récupère tous les états des lieux d'un contrat"""
        return EtatLieux.query.filter_by(contrat_id=contrat_id, agence_id=agence_id).all()
    
    @staticmethod
    def get_etat_lieux_entree(contrat_id, agence_id):
        """Récupère l'état des lieux d'entrée d'un contrat"""
        return EtatLieux.query.filter_by(contrat_id=contrat_id, agence_id=agence_id, type_etat='entree').first()
    
    @staticmethod
    def get_etat_lieux_sortie(contrat_id, agence_id):
        """Récupère l'état des lieux de sortie d'un contrat"""
        return EtatLieux.query.filter_by(contrat_id=contrat_id, agence_id=agence_id, type_etat='sortie').first()