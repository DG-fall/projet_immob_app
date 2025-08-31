from app.models import Bailleur, Bien
from app import db
from datetime import datetime

class BailleurService:
    @staticmethod
    def get_all_bailleurs(agence_id):
        """Récupère tous les bailleurs d'une agence"""
        return Bailleur.query.filter_by(agence_id=agence_id).all()
    
    @staticmethod
    def get_bailleur_by_id(bailleur_id, agence_id):
        """Récupère un bailleur par son ID et vérifie qu'il appartient à l'agence"""
        return Bailleur.query.filter_by(id=bailleur_id, agence_id=agence_id).first()
    
    @staticmethod
    def create_bailleur(data, agence_id):
        """Crée un nouveau bailleur"""
        # Vérification que l'email n'est pas déjà utilisé dans cette agence
        if data.get('email') and Bailleur.query.filter_by(email=data['email'], agence_id=agence_id).first():
            return None, "Email already exists for another landlord in this agency"
            
        # Création du nouveau bailleur
        new_bailleur = Bailleur(
            agence_id=agence_id,
            nom=data['nom'],
            prenom=data.get('prenom'),
            telephone=data.get('telephone'),
            email=data.get('email'),
            adresse=data.get('adresse'),
            date_naissance=datetime.strptime(data['dateNaissance'], '%Y-%m-%d').date() if data.get('dateNaissance') else None,
            profession=data.get('profession'),
            taux_gerance=float(str(data.get('tauxGerance', 0)).replace(',', '.')), # Convert to float, handle comma decimal
            iban=data.get('iban'),
            banque=data.get('banque'),
            notes=data.get('notes'),
            type_personne=data.get('typePersonne', 'PHYSIQUE') # Default to PHYSIQUE if not provided
        )
        
        db.session.add(new_bailleur)
        db.session.commit()
        
        return new_bailleur, None
    
    @staticmethod
    def update_bailleur(bailleur_id, data, agence_id):
        """Met à jour les informations d'un bailleur"""
        bailleur = BailleurService.get_bailleur_by_id(bailleur_id, agence_id)
        
        if not bailleur:
            return None, "Landlord not found or not associated with this agency"
            
        # Vérification que l'email n'est pas déjà utilisé par un autre bailleur
        if 'email' in data and data['email']:
            existing_bailleur = Bailleur.query.filter_by(email=data['email'], agence_id=agence_id).first()
            if existing_bailleur and existing_bailleur.id != bailleur_id:
                return None, "Email already exists for another landlord in this agency"
            bailleur.email = data['email']
            
        # Mise à jour des autres champs
        if 'nom' in data:
            bailleur.nom = data['nom']
        if 'prenom' in data:
            bailleur.prenom = data['prenom']
        if 'telephone' in data:
            bailleur.telephone = data['telephone']
        if 'adresse' in data:
            bailleur.adresse = data['adresse']
        if 'type_bailleur' in data:
            bailleur.type_bailleur = data['type_bailleur']
        if 'iban' in data:
            bailleur.iban = data['iban']
        if 'bic' in data:
            bailleur.bic = data['bic']
        if 'taux_commission' in data:
            bailleur.taux_commission = data['taux_commission']
            
        db.session.commit()
        
        return bailleur, None
    
    @staticmethod
    def delete_bailleur(bailleur_id, agence_id):
        """Supprime un bailleur"""
        bailleur = BailleurService.get_bailleur_by_id(bailleur_id, agence_id)
        
        if not bailleur:
            return False, "Landlord not found or not associated with this agency"
            
        # Vérification que le bailleur n'a pas de biens associés
        if Bien.query.filter_by(bailleur_id=bailleur_id).first():
            return False, "Cannot delete landlord with associated properties"
            
        db.session.delete(bailleur)
        db.session.commit()
        
        return True, None
    
    @staticmethod
    def get_bailleur_biens(bailleur_id, agence_id):
        """Récupère tous les biens d'un bailleur"""
        bailleur = BailleurService.get_bailleur_by_id(bailleur_id, agence_id)
        
        if not bailleur:
            return None, "Landlord not found or not associated with this agency"
            
        return bailleur.biens, None