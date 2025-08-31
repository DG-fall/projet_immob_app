from app.models import Parametre
from app import db
from datetime import datetime

class ParametreService:
    @staticmethod
    def get_all_parametres(agence_id):
        """Récupère tous les paramètres d'une agence"""
        return Parametre.query.filter_by(agence_id=agence_id).all()
    
    @staticmethod
    def get_parametre_by_cle(cle, agence_id):
        """Récupère un paramètre par sa clé et vérifie qu'il appartient à l'agence"""
        return Parametre.query.filter_by(cle=cle, agence_id=agence_id).first()
    
    @staticmethod
    def get_valeur_parametre(cle, agence_id, defaut=None):
        """Récupère la valeur d'un paramètre par sa clé"""
        parametre = ParametreService.get_parametre_by_cle(cle, agence_id)
        
        if not parametre:
            return defaut
            
        return parametre.valeur
    
    @staticmethod
    def set_parametre(cle, valeur, description, agence_id):
        """Définit ou met à jour un paramètre"""
        parametre = ParametreService.get_parametre_by_cle(cle, agence_id)
        
        if parametre:
            # Mise à jour du paramètre existant
            parametre.valeur = valeur
            parametre.description = description
            parametre.date_modification = datetime.utcnow()
        else:
            # Création d'un nouveau paramètre
            parametre = Parametre(
                agence_id=agence_id,
                cle=cle,
                valeur=valeur,
                description=description,
                date_creation=datetime.utcnow(),
                date_modification=datetime.utcnow()
            )
            db.session.add(parametre)
            
        db.session.commit()
        
        return parametre
    
    @staticmethod
    def delete_parametre(cle, agence_id):
        """Supprime un paramètre"""
        parametre = ParametreService.get_parametre_by_cle(cle, agence_id)
        
        if not parametre:
            return False, "Parameter not found or not associated with this agency"
            
        db.session.delete(parametre)
        db.session.commit()
        
        return True, None
    
    @staticmethod
    def get_parametres_by_categorie(categorie, agence_id):
        """Récupère tous les paramètres d'une catégorie"""
        return Parametre.query.filter_by(categorie=categorie, agence_id=agence_id).all()
    
    @staticmethod
    def initialiser_parametres_par_defaut(agence_id):
        """Initialise les paramètres par défaut pour une nouvelle agence"""
        parametres_defaut = [
            {
                'cle': 'taux_commission',
                'valeur': '8',
                'description': 'Taux de commission de l\'agence en pourcentage',
                'categorie': 'finance'
            },
            {
                'cle': 'delai_paiement',
                'valeur': '5',
                'description': 'Délai de paiement en jours avant relance',
                'categorie': 'finance'
            },
            {
                'cle': 'taux_penalite',
                'valeur': '10',
                'description': 'Taux de pénalité pour retard de paiement en pourcentage',
                'categorie': 'finance'
            },
            {
                'cle': 'alerte_contrat_expiration',
                'valeur': '30',
                'description': 'Nombre de jours avant expiration du contrat pour alerte',
                'categorie': 'notification'
            },
            {
                'cle': 'alerte_paiement_retard',
                'valeur': 'true',
                'description': 'Activer les alertes pour les paiements en retard',
                'categorie': 'notification'
            },
            {
                'cle': 'devise',
                'valeur': 'EUR',
                'description': 'Devise utilisée par l\'agence',
                'categorie': 'general'
            },
            {
                'cle': 'format_date',
                'valeur': 'DD/MM/YYYY',
                'description': 'Format d\'affichage des dates',
                'categorie': 'general'
            },
            {
                'cle': 'logo_url',
                'valeur': '',
                'description': 'URL du logo de l\'agence',
                'categorie': 'apparence'
            },
            {
                'cle': 'couleur_primaire',
                'valeur': '#3498db',
                'description': 'Couleur primaire du thème',
                'categorie': 'apparence'
            },
            {
                'cle': 'couleur_secondaire',
                'valeur': '#2ecc71',
                'description': 'Couleur secondaire du thème',
                'categorie': 'apparence'
            }
        ]
        
        for param in parametres_defaut:
            ParametreService.set_parametre(
                cle=param['cle'],
                valeur=param['valeur'],
                description=param['description'],
                agence_id=agence_id
            )
            
        return True