from app.models import Depense, Bien
from app import db
from datetime import datetime

class DepenseService:
    @staticmethod
    def get_all_depenses(agence_id):
        """Récupère toutes les dépenses d'une agence"""
        return Depense.query.filter_by(agence_id=agence_id).all()
    
    @staticmethod
    def get_depense_by_id(depense_id, agence_id):
        """Récupère une dépense par son ID et vérifie qu'elle appartient à l'agence"""
        return Depense.query.filter_by(id=depense_id, agence_id=agence_id).first()
    
    @staticmethod
    def create_depense(data, agence_id):
        """Crée une nouvelle dépense"""
        # Vérification que le bien existe et appartient à l'agence
        if 'bien_id' in data and data['bien_id']:
            bien = Bien.query.filter_by(id=data['bien_id'], agence_id=agence_id).first()
            if not bien:
                return None, "Property not found or not associated with this agency"
                
        # Création de la nouvelle dépense
        new_depense = Depense(
            agence_id=agence_id,
            bien_id=data.get('bien_id'),
            montant=data['montant'],
            date_depense=data.get('date_depense', datetime.utcnow()),
            type_depense=data.get('type_depense'),
            description=data.get('description'),
            fournisseur=data.get('fournisseur'),
            numero_facture=data.get('numero_facture'),
            statut=data.get('statut', 'validée'),
            date_creation=datetime.utcnow(),
            justificatif_url=data.get('justificatif_url'),
            imputable_bailleur=data.get('imputable_bailleur', False)
        )
        
        db.session.add(new_depense)
        db.session.commit()
        
        return new_depense, None
    
    @staticmethod
    def update_depense(depense_id, data, agence_id):
        """Met à jour les informations d'une dépense"""
        depense = DepenseService.get_depense_by_id(depense_id, agence_id)
        
        if not depense:
            return None, "Expense not found or not associated with this agency"
            
        # Vérification que le bien existe et appartient à l'agence si on change le bien
        if 'bien_id' in data and data['bien_id'] and data['bien_id'] != depense.bien_id:
            bien = Bien.query.filter_by(id=data['bien_id'], agence_id=agence_id).first()
            if not bien:
                return None, "Property not found or not associated with this agency"
            depense.bien_id = data['bien_id']
            
        # Mise à jour des autres champs
        if 'montant' in data:
            depense.montant = data['montant']
        if 'date_depense' in data:
            depense.date_depense = data['date_depense']
        if 'type_depense' in data:
            depense.type_depense = data['type_depense']
        if 'description' in data:
            depense.description = data['description']
        if 'fournisseur' in data:
            depense.fournisseur = data['fournisseur']
        if 'numero_facture' in data:
            depense.numero_facture = data['numero_facture']
        if 'statut' in data:
            depense.statut = data['statut']
        if 'justificatif_url' in data:
            depense.justificatif_url = data['justificatif_url']
        if 'imputable_bailleur' in data:
            depense.imputable_bailleur = data['imputable_bailleur']
            
        db.session.commit()
        
        return depense, None
    
    @staticmethod
    def delete_depense(depense_id, agence_id):
        """Supprime une dépense"""
        depense = DepenseService.get_depense_by_id(depense_id, agence_id)
        
        if not depense:
            return False, "Expense not found or not associated with this agency"
            
        db.session.delete(depense)
        db.session.commit()
        
        return True, None
    
    @staticmethod
    def get_depenses_by_bien(bien_id, agence_id):
        """Récupère toutes les dépenses d'un bien"""
        return Depense.query.filter_by(bien_id=bien_id, agence_id=agence_id).all()
    
    @staticmethod
    def get_depenses_by_period(agence_id, start_date, end_date):
        """Récupère toutes les dépenses d'une agence sur une période donnée"""
        return Depense.query.filter(
            Depense.agence_id == agence_id,
            Depense.date_depense >= start_date,
            Depense.date_depense <= end_date
        ).all()
    
    @staticmethod
    def get_depenses_by_type(agence_id, type_depense):
        """Récupère toutes les dépenses d'une agence par type"""
        return Depense.query.filter_by(agence_id=agence_id, type_depense=type_depense).all()