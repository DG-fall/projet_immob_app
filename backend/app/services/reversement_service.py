from app.models import Reversement, Bailleur, Bien, Contrat, Paiement, Depense
from app import db
from datetime import datetime
from sqlalchemy import and_, func

class ReversementService:
    @staticmethod
    def get_all_reversements(agence_id):
        """Récupère tous les reversements d'une agence"""
        return Reversement.query.filter_by(agence_id=agence_id).all()
    
    @staticmethod
    def get_reversement_by_id(reversement_id, agence_id):
        """Récupère un reversement par son ID et vérifie qu'il appartient à l'agence"""
        return Reversement.query.filter_by(id=reversement_id, agence_id=agence_id).first()
    
    @staticmethod
    def calculate_montant_reversement(bailleur_id, agence_id, periode_debut, periode_fin):
        """Calcule le montant à reverser à un bailleur sur une période donnée"""
        # Vérification que le bailleur existe et appartient à l'agence
        bailleur = Bailleur.query.filter_by(id=bailleur_id, agence_id=agence_id).first()
        if not bailleur:
            return None, "Landlord not found or not associated with this agency"
            
        # Récupération des biens du bailleur
        biens = Bien.query.filter_by(bailleur_id=bailleur_id, agence_id=agence_id).all()
        if not biens:
            return None, "No properties found for this landlord"
            
        # Liste des IDs des biens
        bien_ids = [bien.id for bien in biens]
        
        # Récupération des contrats actifs pour ces biens
        contrats = Contrat.query.filter(
            and_(
                Contrat.bien_id.in_(bien_ids),
                Contrat.agence_id == agence_id,
                Contrat.statut.in_(['actif', 'en_cours'])
            )
        ).all()
        
        # Liste des IDs des contrats
        contrat_ids = [contrat.id for contrat in contrats]
        
        # Calcul des loyers perçus sur la période
        loyers = db.session.query(func.sum(Paiement.montant)).filter(
            and_(
                Paiement.contrat_id.in_(contrat_ids),
                Paiement.agence_id == agence_id,
                Paiement.date_paiement >= periode_debut,
                Paiement.date_paiement <= periode_fin,
                Paiement.statut == 'validé'
            )
        ).scalar() or 0
        
        # Calcul des dépenses imputables au bailleur sur la période
        depenses = db.session.query(func.sum(Depense.montant)).filter(
            and_(
                Depense.bien_id.in_(bien_ids),
                Depense.agence_id == agence_id,
                Depense.date_depense >= periode_debut,
                Depense.date_depense <= periode_fin,
                Depense.statut == 'validée',
                Depense.imputable_bailleur == True
            )
        ).scalar() or 0
        
        # Calcul des frais de gestion (commission de l'agence)
        taux_commission = bailleur.taux_commission or 0.08  # 8% par défaut
        frais_gerance = loyers * taux_commission
        
        # Calcul du montant net à reverser
        montant_net = loyers - frais_gerance - depenses
        
        return {
            'montant_loyers': loyers,
            'montant_frais_gerance': frais_gerance,
            'montant_depenses': depenses,
            'montant_net': montant_net
        }, None
    
    @staticmethod
    def create_reversement(data, agence_id):
        """Crée un nouveau reversement"""
        # Vérification que le bailleur existe et appartient à l'agence
        bailleur = Bailleur.query.filter_by(id=data['bailleur_id'], agence_id=agence_id).first()
        if not bailleur:
            return None, "Landlord not found or not associated with this agency"
            
        # Création du nouveau reversement
        new_reversement = Reversement(
            agence_id=agence_id,
            bailleur_id=data['bailleur_id'],
            periode_debut=data['periode_debut'],
            periode_fin=data['periode_fin'],
            montant_loyers=data['montant_loyers'],
            montant_frais_gerance=data['montant_frais_gerance'],
            montant_depenses=data['montant_depenses'],
            montant_remboursement_pret=data.get('montant_remboursement_pret', 0),
            montant_net=data['montant_net'],
            date_reversement=data.get('date_reversement', datetime.utcnow()),
            mode_reversement=data.get('mode_reversement', 'virement'),
            reference_virement=data.get('reference_virement'),
            statut=data.get('statut', 'en_attente'),
            date_creation=datetime.utcnow(),
            notes=data.get('notes')
        )
        
        db.session.add(new_reversement)
        db.session.commit()
        
        return new_reversement, None
    
    @staticmethod
    def update_reversement(reversement_id, data, agence_id):
        """Met à jour les informations d'un reversement"""
        reversement = ReversementService.get_reversement_by_id(reversement_id, agence_id)
        
        if not reversement:
            return None, "Remittance not found or not associated with this agency"
            
        # Mise à jour des champs
        if 'periode_debut' in data:
            reversement.periode_debut = data['periode_debut']
        if 'periode_fin' in data:
            reversement.periode_fin = data['periode_fin']
        if 'montant_loyers' in data:
            reversement.montant_loyers = data['montant_loyers']
        if 'montant_frais_gerance' in data:
            reversement.montant_frais_gerance = data['montant_frais_gerance']
        if 'montant_depenses' in data:
            reversement.montant_depenses = data['montant_depenses']
        if 'montant_remboursement_pret' in data:
            reversement.montant_remboursement_pret = data['montant_remboursement_pret']
        if 'montant_net' in data:
            reversement.montant_net = data['montant_net']
        if 'date_reversement' in data:
            reversement.date_reversement = data['date_reversement']
        if 'mode_reversement' in data:
            reversement.mode_reversement = data['mode_reversement']
        if 'reference_virement' in data:
            reversement.reference_virement = data['reference_virement']
        if 'statut' in data:
            reversement.statut = data['statut']
        if 'notes' in data:
            reversement.notes = data['notes']
            
        db.session.commit()
        
        return reversement, None
    
    @staticmethod
    def delete_reversement(reversement_id, agence_id):
        """Supprime un reversement"""
        reversement = ReversementService.get_reversement_by_id(reversement_id, agence_id)
        
        if not reversement:
            return False, "Remittance not found or not associated with this agency"
            
        db.session.delete(reversement)
        db.session.commit()
        
        return True, None
    
    @staticmethod
    def get_reversements_by_bailleur(bailleur_id, agence_id):
        """Récupère tous les reversements d'un bailleur"""
        return Reversement.query.filter_by(bailleur_id=bailleur_id, agence_id=agence_id).all()
    
    @staticmethod
    def get_reversements_by_period(agence_id, start_date, end_date):
        """Récupère tous les reversements d'une agence sur une période donnée"""
        return Reversement.query.filter(
            Reversement.agence_id == agence_id,
            Reversement.date_reversement >= start_date,
            Reversement.date_reversement <= end_date
        ).all()