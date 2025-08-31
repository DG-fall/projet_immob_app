from app.models import PretBailleur, Bailleur
from app import db
from datetime import datetime

class PretBailleurService:
    @staticmethod
    def get_all_prets(agence_id):
        """Récupère tous les prêts d'une agence"""
        return PretBailleur.query.filter_by(agence_id=agence_id).all()
    
    @staticmethod
    def get_pret_by_id(pret_id, agence_id):
        """Récupère un prêt par son ID et vérifie qu'il appartient à l'agence"""
        return PretBailleur.query.filter_by(id=pret_id, agence_id=agence_id).first()
    
    @staticmethod
    def create_pret(data, agence_id):
        """Crée un nouveau prêt"""
        # Vérification que le bailleur existe et appartient à l'agence
        bailleur = Bailleur.query.filter_by(id=data['bailleur_id'], agence_id=agence_id).first()
        if not bailleur:
            return None, "Landlord not found or not associated with this agency"
            
        # Création du nouveau prêt
        new_pret = PretBailleur(
            agence_id=agence_id,
            bailleur_id=data['bailleur_id'],
            montant_initial=data['montant_initial'],
            montant_restant=data['montant_initial'],  # Au début, le montant restant est égal au montant initial
            date_pret=data.get('date_pret', datetime.utcnow()),
            taux_interet=data.get('taux_interet', 0),
            duree_mois=data.get('duree_mois', 12),
            montant_mensuel=data.get('montant_mensuel'),
            statut=data.get('statut', 'actif'),
            date_creation=datetime.utcnow()
        )
        
        db.session.add(new_pret)
        db.session.commit()
        
        return new_pret, None
    
    @staticmethod
    def update_pret(pret_id, data, agence_id):
        """Met à jour les informations d'un prêt"""
        pret = PretBailleurService.get_pret_by_id(pret_id, agence_id)
        
        if not pret:
            return None, "Loan not found or not associated with this agency"
            
        # Mise à jour des champs
        if 'montant_initial' in data:
            pret.montant_initial = data['montant_initial']
        if 'montant_restant' in data:
            pret.montant_restant = data['montant_restant']
        if 'date_pret' in data:
            pret.date_pret = data['date_pret']
        if 'taux_interet' in data:
            pret.taux_interet = data['taux_interet']
        if 'duree_mois' in data:
            pret.duree_mois = data['duree_mois']
        if 'montant_mensuel' in data:
            pret.montant_mensuel = data['montant_mensuel']
        if 'statut' in data:
            pret.statut = data['statut']
            
        db.session.commit()
        
        return pret, None
    
    @staticmethod
    def delete_pret(pret_id, agence_id):
        """Supprime un prêt"""
        pret = PretBailleurService.get_pret_by_id(pret_id, agence_id)
        
        if not pret:
            return False, "Loan not found or not associated with this agency"
            
        db.session.delete(pret)
        db.session.commit()
        
        return True, None
    
    @staticmethod
    def get_prets_by_bailleur(bailleur_id, agence_id):
        """Récupère tous les prêts d'un bailleur"""
        return PretBailleur.query.filter_by(bailleur_id=bailleur_id, agence_id=agence_id).all()
    
    @staticmethod
    def effectuer_remboursement(pret_id, montant, agence_id):
        """Effectue un remboursement sur un prêt"""
        pret = PretBailleurService.get_pret_by_id(pret_id, agence_id)
        
        if not pret:
            return None, "Loan not found or not associated with this agency"
            
        if pret.statut != 'actif':
            return None, "Cannot make payment on inactive loan"
            
        # Mise à jour du montant restant
        pret.montant_restant -= montant
        
        # Si le montant restant est inférieur ou égal à zéro, le prêt est remboursé
        if pret.montant_restant <= 0:
            pret.montant_restant = 0
            pret.statut = 'remboursé'
            
        db.session.commit()
        
        return pret, None