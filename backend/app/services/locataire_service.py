from app.models import Locataire, Contrat
from app import db
from datetime import datetime
from sqlalchemy import and_

class LocataireService:
    @staticmethod
    def get_all_locataires(agence_id):
        """Récupère tous les locataires d'une agence"""
        return Locataire.query.filter_by(agence_id=agence_id).all()
    
    @staticmethod
    def get_locataire_by_id(locataire_id, agence_id):
        """Récupère un locataire par son ID et vérifie qu'il appartient à l'agence"""
        return Locataire.query.filter_by(id=locataire_id, agence_id=agence_id).first()
    
    @staticmethod
    def create_locataire(data, agence_id):
        """Crée un nouveau locataire"""
        # Vérification que l'email n'est pas déjà utilisé dans cette agence
        if data.get('email') and Locataire.query.filter_by(email=data['email'], agence_id=agence_id).first():
            return None, "Email already exists for another tenant in this agency"
            
        # Création du nouveau locataire
        new_locataire = Locataire(
            agence_id=agence_id,
            nom=data['nom'],
            prenom=data.get('prenom'),
            telephone=data.get('telephone'),
            email=data.get('email'),
            adresse_precedente=data.get('adresse_precedente'),
            profession=data.get('profession'),
            employeur=data.get('employeur'),
            salaire=data.get('salaire'),
            date_naissance=data.get('date_naissance'),
            lieu_naissance=data.get('lieu_naissance'),
            numero_cni=data.get('numero_cni'),
            date_creation=datetime.utcnow(),
            statut=data.get('statut', 'actif'),
            notes=data.get('notes'),
            contact_urgence_nom=data.get('contact_urgence_nom'),
            contact_urgence_telephone=data.get('contact_urgence_telephone')
        )
        
        db.session.add(new_locataire)
        db.session.commit()
        
        return new_locataire, None
    
    @staticmethod
    def update_locataire(locataire_id, data, agence_id):
        """Met à jour les informations d'un locataire"""
        locataire = LocataireService.get_locataire_by_id(locataire_id, agence_id)
        
        if not locataire:
            return None, "Tenant not found or not associated with this agency"
            
        # Vérification que l'email n'est pas déjà utilisé par un autre locataire
        if 'email' in data and data['email']:
            existing_locataire = Locataire.query.filter_by(email=data['email'], agence_id=agence_id).first()
            if existing_locataire and existing_locataire.id != locataire_id:
                return None, "Email already exists for another tenant in this agency"
            locataire.email = data['email']
            
        # Mise à jour des autres champs
        if 'nom' in data:
            locataire.nom = data['nom']
        if 'prenom' in data:
            locataire.prenom = data['prenom']
        if 'telephone' in data:
            locataire.telephone = data['telephone']
        if 'adresse_precedente' in data:
            locataire.adresse_precedente = data['adresse_precedente']
        if 'profession' in data:
            locataire.profession = data['profession']
        if 'employeur' in data:
            locataire.employeur = data['employeur']
        if 'salaire' in data:
            locataire.salaire = data['salaire']
        if 'date_naissance' in data:
            locataire.date_naissance = data['date_naissance']
        if 'lieu_naissance' in data:
            locataire.lieu_naissance = data['lieu_naissance']
        if 'numero_cni' in data:
            locataire.numero_cni = data['numero_cni']
        if 'statut' in data:
            locataire.statut = data['statut']
        if 'notes' in data:
            locataire.notes = data['notes']
        if 'contact_urgence_nom' in data:
            locataire.contact_urgence_nom = data['contact_urgence_nom']
        if 'contact_urgence_telephone' in data:
            locataire.contact_urgence_telephone = data['contact_urgence_telephone']
            
        db.session.commit()
        
        return locataire, None
    
    @staticmethod
    def delete_locataire(locataire_id, agence_id):
        """Supprime un locataire"""
        locataire = LocataireService.get_locataire_by_id(locataire_id, agence_id)
        
        if not locataire:
            return False, "Tenant not found or not associated with this agency"
            
        # Vérification que le locataire n'a pas de contrats actifs
        active_contrat = Contrat.query.filter(
            and_(
                Contrat.locataire_id == locataire_id,
                Contrat.statut.in_(['actif', 'en_cours'])
            )
        ).first()
        
        if active_contrat:
            return False, "Cannot delete tenant with active contracts"
            
        db.session.delete(locataire)
        db.session.commit()
        
        return True, None
    
    @staticmethod
    def get_locataire_contrats(locataire_id, agence_id):
        """Récupère tous les contrats d'un locataire"""
        locataire = LocataireService.get_locataire_by_id(locataire_id, agence_id)
        
        if not locataire:
            return None, "Tenant not found or not associated with this agency"
            
        return locataire.contrats, None