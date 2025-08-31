from app.models import Contrat, Bien, Locataire, Paiement
from app import db
from datetime import datetime
from sqlalchemy import and_, or_

class ContratService:
    @staticmethod
    def get_all_contrats(agence_id):
        """Récupère tous les contrats d'une agence"""
        return Contrat.query.filter_by(agence_id=agence_id).all()
    
    @staticmethod
    def get_contrat_by_id(contrat_id, agence_id):
        """Récupère un contrat par son ID et vérifie qu'il appartient à l'agence"""
        return Contrat.query.filter_by(id=contrat_id, agence_id=agence_id).first()
    
    @staticmethod
    def create_contrat(data, agence_id):
        """Crée un nouveau contrat"""
        # Vérification que le bien existe et appartient à l'agence
        bien = Bien.query.filter_by(id=data['bien_id'], agence_id=agence_id).first()
        if not bien:
            return None, "Property not found or not associated with this agency"
            
        # Vérification que le locataire existe et appartient à l'agence
        locataire = Locataire.query.filter_by(id=data['locataire_id'], agence_id=agence_id).first()
        if not locataire:
            return None, "Tenant not found or not associated with this agency"
            
        # Vérification que le bien est disponible
        if bien.statut != 'disponible':
            return None, "Property is not available for rent"
            
        # Vérification que le numéro de contrat n'est pas déjà utilisé
        if 'numero_contrat' in data and Contrat.query.filter_by(numero_contrat=data['numero_contrat'], agence_id=agence_id).first():
            return None, "Contract number already exists"
            
        # Création du nouveau contrat
        new_contrat = Contrat(
            agence_id=agence_id,
            bien_id=data['bien_id'],
            locataire_id=data['locataire_id'],
            numero_contrat=data.get('numero_contrat'),
            date_debut=data.get('date_debut'),
            date_fin=data.get('date_fin'),
            loyer_mensuel=data.get('loyer_mensuel', bien.loyer_base),
            charges_mensuelles=data.get('charges_mensuelles', bien.charges),
            caution_versee=data.get('caution_versee', bien.caution),
            date_signature=data.get('date_signature', datetime.utcnow()),
            type_contrat=data.get('type_contrat', 'bail_habitation'),
            duree_mois=data.get('duree_mois', 12),
            statut=data.get('statut', 'en_cours'),
            conditions_particulieres=data.get('conditions_particulieres'),
            date_creation=datetime.utcnow()
        )
        
        db.session.add(new_contrat)
        
        # Mise à jour du statut du bien
        bien.statut = 'loué'
        
        db.session.commit()
        
        return new_contrat, None
    
    @staticmethod
    def update_contrat(contrat_id, data, agence_id):
        """Met à jour les informations d'un contrat"""
        contrat = ContratService.get_contrat_by_id(contrat_id, agence_id)
        
        if not contrat:
            return None, "Contract not found or not associated with this agency"
            
        # Vérification que le numéro de contrat n'est pas déjà utilisé par un autre contrat
        if 'numero_contrat' in data and data['numero_contrat']:
            existing_contrat = Contrat.query.filter_by(numero_contrat=data['numero_contrat'], agence_id=agence_id).first()
            if existing_contrat and existing_contrat.id != contrat_id:
                return None, "Contract number already exists"
            contrat.numero_contrat = data['numero_contrat']
            
        # Mise à jour des autres champs
        if 'date_debut' in data:
            contrat.date_debut = data['date_debut']
        if 'date_fin' in data:
            contrat.date_fin = data['date_fin']
        if 'loyer_mensuel' in data:
            contrat.loyer_mensuel = data['loyer_mensuel']
        if 'charges_mensuelles' in data:
            contrat.charges_mensuelles = data['charges_mensuelles']
        if 'caution_versee' in data:
            contrat.caution_versee = data['caution_versee']
        if 'date_signature' in data:
            contrat.date_signature = data['date_signature']
        if 'type_contrat' in data:
            contrat.type_contrat = data['type_contrat']
        if 'duree_mois' in data:
            contrat.duree_mois = data['duree_mois']
        if 'conditions_particulieres' in data:
            contrat.conditions_particulieres = data['conditions_particulieres']
            
        # Si le statut change, mise à jour du statut du bien
        if 'statut' in data and data['statut'] != contrat.statut:
            contrat.statut = data['statut']
            
            # Si le contrat est résilié ou terminé, le bien redevient disponible
            if data['statut'] in ['résilié', 'terminé']:
                bien = Bien.query.get(contrat.bien_id)
                if bien:
                    bien.statut = 'disponible'
            
        db.session.commit()
        
        return contrat, None
    
    @staticmethod
    def delete_contrat(contrat_id, agence_id):
        """Supprime un contrat"""
        contrat = ContratService.get_contrat_by_id(contrat_id, agence_id)
        
        if not contrat:
            return False, "Contract not found or not associated with this agency"
            
        # Vérification que le contrat n'a pas de paiements associés
        if Paiement.query.filter_by(contrat_id=contrat_id).first():
            return False, "Cannot delete contract with associated payments"
            
        # Récupération du bien pour mettre à jour son statut
        bien = Bien.query.get(contrat.bien_id)
        
        db.session.delete(contrat)
        
        # Mise à jour du statut du bien si le contrat était actif
        if contrat.statut in ['actif', 'en_cours'] and bien:
            bien.statut = 'disponible'
            
        db.session.commit()
        
        return True, None
    
    @staticmethod
    def get_contrats_by_bien(bien_id, agence_id):
        """Récupère tous les contrats d'un bien"""
        return Contrat.query.filter_by(bien_id=bien_id, agence_id=agence_id).all()
    
    @staticmethod
    def get_contrats_by_locataire(locataire_id, agence_id):
        """Récupère tous les contrats d'un locataire"""
        return Contrat.query.filter_by(locataire_id=locataire_id, agence_id=agence_id).all()
    
    @staticmethod
    def get_active_contrats(agence_id):
        """Récupère tous les contrats actifs d'une agence"""
        return Contrat.query.filter(
            and_(
                Contrat.agence_id == agence_id,
                Contrat.statut.in_(['actif', 'en_cours'])
            )
        ).all()
    
    @staticmethod
    def get_contrats_expiring_soon(agence_id, days=30):
        """Récupère tous les contrats qui expirent bientôt"""
        today = datetime.utcnow().date()
        expiry_date = today + datetime.timedelta(days=days)
        
        return Contrat.query.filter(
            and_(
                Contrat.agence_id == agence_id,
                Contrat.statut.in_(['actif', 'en_cours']),
                Contrat.date_fin <= expiry_date,
                Contrat.date_fin >= today
            )
        ).all()