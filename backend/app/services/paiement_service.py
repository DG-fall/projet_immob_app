from app.models import Paiement, Contrat
from app import db
from datetime import datetime
import uuid

class PaiementService:
    @staticmethod
    def get_all_paiements(agence_id):
        """Récupère tous les paiements d'une agence"""
        return Paiement.query.filter_by(agence_id=agence_id).all()
    
    @staticmethod
    def get_paiement_by_id(paiement_id, agence_id):
        """Récupère un paiement par son ID et vérifie qu'il appartient à l'agence"""
        return Paiement.query.filter_by(id=paiement_id, agence_id=agence_id).first()
    
    @staticmethod
    def create_paiement(data, agence_id):
        """Crée un nouveau paiement"""
        # Vérification que le contrat existe et appartient à l'agence
        contrat = Contrat.query.filter_by(id=data['contrat_id'], agence_id=agence_id).first()
        if not contrat:
            return None, "Contract not found or not associated with this agency"
            
        # Vérification que le contrat est actif
        if contrat.statut not in ['actif', 'en_cours']:
            return None, "Cannot add payment to inactive contract"
            
        # Génération d'un numéro de quittance si demandé
        numero_quittance = None
        if data.get('quittance_generee', False):
            numero_quittance = f"Q-{uuid.uuid4().hex[:8].upper()}"
            
        # Création du nouveau paiement
        new_paiement = Paiement(
            agence_id=agence_id,
            contrat_id=data['contrat_id'],
            montant=data['montant'],
            date_paiement=data.get('date_paiement', datetime.utcnow()),
            periode_debut=data.get('periode_debut'),
            periode_fin=data.get('periode_fin'),
            mode_paiement=data.get('mode_paiement', 'espèces'),
            reference_transaction=data.get('reference_transaction'),
            statut=data.get('statut', 'validé'),
            date_creation=datetime.utcnow(),
            notes=data.get('notes'),
            quittance_generee=data.get('quittance_generee', False),
            numero_quittance=numero_quittance
        )
        
        db.session.add(new_paiement)
        db.session.commit()
        
        return new_paiement, None
    
    @staticmethod
    def update_paiement(paiement_id, data, agence_id):
        """Met à jour les informations d'un paiement"""
        paiement = PaiementService.get_paiement_by_id(paiement_id, agence_id)
        
        if not paiement:
            return None, "Payment not found or not associated with this agency"
            
        # Mise à jour des champs
        if 'montant' in data:
            paiement.montant = data['montant']
        if 'date_paiement' in data:
            paiement.date_paiement = data['date_paiement']
        if 'periode_debut' in data:
            paiement.periode_debut = data['periode_debut']
        if 'periode_fin' in data:
            paiement.periode_fin = data['periode_fin']
        if 'mode_paiement' in data:
            paiement.mode_paiement = data['mode_paiement']
        if 'reference_transaction' in data:
            paiement.reference_transaction = data['reference_transaction']
        if 'statut' in data:
            paiement.statut = data['statut']
        if 'notes' in data:
            paiement.notes = data['notes']
            
        # Génération d'une quittance si demandé et pas déjà générée
        if 'quittance_generee' in data and data['quittance_generee'] and not paiement.quittance_generee:
            paiement.quittance_generee = True
            paiement.numero_quittance = f"Q-{uuid.uuid4().hex[:8].upper()}"
            
        db.session.commit()
        
        return paiement, None
    
    @staticmethod
    def delete_paiement(paiement_id, agence_id):
        """Supprime un paiement"""
        paiement = PaiementService.get_paiement_by_id(paiement_id, agence_id)
        
        if not paiement:
            return False, "Payment not found or not associated with this agency"
            
        db.session.delete(paiement)
        db.session.commit()
        
        return True, None
    
    @staticmethod
    def get_paiements_by_contrat(contrat_id, agence_id):
        """Récupère tous les paiements d'un contrat"""
        return Paiement.query.filter_by(contrat_id=contrat_id, agence_id=agence_id).all()
    
    @staticmethod
    def generate_quittance(paiement_id, agence_id):
        """Génère une quittance pour un paiement"""
        paiement = PaiementService.get_paiement_by_id(paiement_id, agence_id)
        
        if not paiement:
            return None, "Payment not found or not associated with this agency"
            
        if paiement.quittance_generee and paiement.numero_quittance:
            return paiement, "Quittance already generated"
            
        paiement.quittance_generee = True
        paiement.numero_quittance = f"Q-{uuid.uuid4().hex[:8].upper()}"
        
        db.session.commit()
        
        return paiement, None
    
    @staticmethod
    def get_paiements_by_period(agence_id, start_date, end_date):
        """Récupère tous les paiements d'une agence sur une période donnée"""
        return Paiement.query.filter(
            Paiement.agence_id == agence_id,
            Paiement.date_paiement >= start_date,
            Paiement.date_paiement <= end_date
        ).all()