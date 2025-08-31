from app.models import Bien, Contrat
from app import db
from datetime import datetime
from sqlalchemy import and_

class BienService:
    @staticmethod
    def get_all_biens(agence_id):
        """Récupère tous les biens d'une agence"""
        return Bien.query.filter_by(agence_id=agence_id).all()
    
    @staticmethod
    def get_bien_by_id(bien_id, agence_id):
        """Récupère un bien par son ID et vérifie qu'il appartient à l'agence"""
        return Bien.query.filter_by(id=bien_id, agence_id=agence_id).first()
    
    @staticmethod
    def create_bien(data, agence_id):
        """Crée un nouveau bien"""
        # Vérification que la référence n'est pas déjà utilisée dans cette agence
        if 'reference' in data and Bien.query.filter_by(reference=data['reference'], agence_id=agence_id).first():
            return None, "Reference already exists for another property in this agency"
            
        # Création du nouveau bien
        new_bien = Bien(
            agence_id=agence_id,
            bailleur_id=data['bailleur_id'],
            reference=data.get('reference'),
            type_bien=data.get('type_bien'),
            adresse=data.get('adresse'),
            quartier=data.get('quartier'),
            ville=data.get('ville'),
            surface=data.get('surface'),
            nb_pieces=data.get('nb_pieces'),
            nb_chambres=data.get('nb_chambres'),
            nb_salles_bain=data.get('nb_salles_bain'),
            equipements=data.get('equipements'),
            loyer_base=data.get('loyer_base'),
            charges=data.get('charges'),
            caution=data.get('caution'),
            statut=data.get('statut', 'disponible'),
            date_creation=datetime.utcnow(),
            description=data.get('description'),
            photos_urls=data.get('photos_urls'),
            latitude=data.get('latitude'),
            longitude=data.get('longitude')
        )
        
        db.session.add(new_bien)
        db.session.commit()
        
        return new_bien, None
    
    @staticmethod
    def update_bien(bien_id, data, agence_id):
        """Met à jour les informations d'un bien"""
        bien = BienService.get_bien_by_id(bien_id, agence_id)
        
        if not bien:
            return None, "Property not found or not associated with this agency"
            
        # Vérification que la référence n'est pas déjà utilisée par un autre bien
        if 'reference' in data and data['reference']:
            existing_bien = Bien.query.filter_by(reference=data['reference'], agence_id=agence_id).first()
            if existing_bien and existing_bien.id != bien_id:
                return None, "Reference already exists for another property in this agency"
            bien.reference = data['reference']
            
        # Mise à jour des autres champs
        if 'bailleur_id' in data:
            bien.bailleur_id = data['bailleur_id']
        if 'type_bien' in data:
            bien.type_bien = data['type_bien']
        if 'adresse' in data:
            bien.adresse = data['adresse']
        if 'quartier' in data:
            bien.quartier = data['quartier']
        if 'ville' in data:
            bien.ville = data['ville']
        if 'surface' in data:
            bien.surface = data['surface']
        if 'nb_pieces' in data:
            bien.nb_pieces = data['nb_pieces']
        if 'nb_chambres' in data:
            bien.nb_chambres = data['nb_chambres']
        if 'nb_salles_bain' in data:
            bien.nb_salles_bain = data['nb_salles_bain']
        if 'equipements' in data:
            bien.equipements = data['equipements']
        if 'loyer_base' in data:
            bien.loyer_base = data['loyer_base']
        if 'charges' in data:
            bien.charges = data['charges']
        if 'caution' in data:
            bien.caution = data['caution']
        if 'statut' in data:
            bien.statut = data['statut']
        if 'description' in data:
            bien.description = data['description']
        if 'photos_urls' in data:
            bien.photos_urls = data['photos_urls']
        if 'latitude' in data:
            bien.latitude = data['latitude']
        if 'longitude' in data:
            bien.longitude = data['longitude']
            
        db.session.commit()
        
        return bien, None
    
    @staticmethod
    def delete_bien(bien_id, agence_id):
        """Supprime un bien"""
        bien = BienService.get_bien_by_id(bien_id, agence_id)
        
        if not bien:
            return False, "Property not found or not associated with this agency"
            
        # Vérification que le bien n'a pas de contrats actifs
        active_contrat = Contrat.query.filter(
            and_(
                Contrat.bien_id == bien_id,
                Contrat.statut.in_(['actif', 'en_cours'])
            )
        ).first()
        
        if active_contrat:
            return False, "Cannot delete property with active contracts"
            
        db.session.delete(bien)
        db.session.commit()
        
        return True, None
    
    @staticmethod
    def get_biens_by_bailleur(bailleur_id, agence_id):
        """Récupère tous les biens d'un bailleur"""
        return Bien.query.filter_by(bailleur_id=bailleur_id, agence_id=agence_id).all()
    
    @staticmethod
    def get_available_biens(agence_id):
        """Récupère tous les biens disponibles d'une agence"""
        return Bien.query.filter_by(agence_id=agence_id, statut='disponible').all()
    
    @staticmethod
    def update_bien_status(bien_id, new_status, agence_id):
        """Met à jour le statut d'un bien"""
        bien = BienService.get_bien_by_id(bien_id, agence_id)
        
        if not bien:
            return False, "Property not found or not associated with this agency"
            
        bien.statut = new_status
        db.session.commit()
        
        return True, None