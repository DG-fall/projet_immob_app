import requests
import json
import logging
from datetime import datetime
from app.models import Agence, Parametre, IntegrationAPI
from app import db
from app.services.parametre_service import ParametreService

logger = logging.getLogger(__name__)

class IntegrationService:
    @staticmethod
    def get_all_integrations(agence_id):
        """Récupère toutes les intégrations API configurées pour une agence"""
        return IntegrationAPI.query.filter_by(agence_id=agence_id).all()
    
    @staticmethod
    def get_integration_by_id(integration_id, agence_id):
        """Récupère une intégration API par son ID"""
        return IntegrationAPI.query.filter_by(id=integration_id, agence_id=agence_id).first()
    
    @staticmethod
    def create_integration(agence_id, nom, type_api, url_base, cle_api, secret_api=None, 
                          parametres_additionnels=None, actif=True):
        """Crée une nouvelle intégration API"""
        try:
            # Vérifier que l'agence existe
            agence = Agence.query.get(agence_id)
            if not agence:
                return None, "Agence non trouvée"
            
            # Créer l'intégration
            integration = IntegrationAPI(
                agence_id=agence_id,
                nom=nom,
                type_api=type_api,
                url_base=url_base,
                cle_api=cle_api,
                secret_api=secret_api,
                parametres_additionnels=json.dumps(parametres_additionnels) if parametres_additionnels else None,
                actif=actif,
                date_creation=datetime.utcnow()
            )
            
            db.session.add(integration)
            db.session.commit()
            
            return integration, None
        except Exception as e:
            db.session.rollback()
            logger.error(f"Erreur lors de la création de l'intégration API: {str(e)}")
            return None, f"Erreur lors de la création de l'intégration: {str(e)}"
    
    @staticmethod
    def update_integration(integration_id, agence_id, nom=None, type_api=None, url_base=None, 
                          cle_api=None, secret_api=None, parametres_additionnels=None, actif=None):
        """Met à jour une intégration API existante"""
        try:
            # Récupérer l'intégration
            integration = IntegrationService.get_integration_by_id(integration_id, agence_id)
            if not integration:
                return None, "Intégration non trouvée"
            
            # Mettre à jour les champs
            if nom is not None:
                integration.nom = nom
            if type_api is not None:
                integration.type_api = type_api
            if url_base is not None:
                integration.url_base = url_base
            if cle_api is not None:
                integration.cle_api = cle_api
            if secret_api is not None:
                integration.secret_api = secret_api
            if parametres_additionnels is not None:
                integration.parametres_additionnels = json.dumps(parametres_additionnels)
            if actif is not None:
                integration.actif = actif
            
            integration.date_modification = datetime.utcnow()
            
            db.session.commit()
            
            return integration, None
        except Exception as e:
            db.session.rollback()
            logger.error(f"Erreur lors de la mise à jour de l'intégration API: {str(e)}")
            return None, f"Erreur lors de la mise à jour de l'intégration: {str(e)}"
    
    @staticmethod
    def delete_integration(integration_id, agence_id):
        """Supprime une intégration API"""
        try:
            # Récupérer l'intégration
            integration = IntegrationService.get_integration_by_id(integration_id, agence_id)
            if not integration:
                return False, "Intégration non trouvée"
            
            db.session.delete(integration)
            db.session.commit()
            
            return True, None
        except Exception as e:
            db.session.rollback()
            logger.error(f"Erreur lors de la suppression de l'intégration API: {str(e)}")
            return False, f"Erreur lors de la suppression de l'intégration: {str(e)}"
    
    @staticmethod
    def execute_api_request(integration_id, agence_id, endpoint, method='GET', data=None, params=None, headers=None):
        """Exécute une requête vers une API externe"""
        try:
            # Récupérer l'intégration
            integration = IntegrationService.get_integration_by_id(integration_id, agence_id)
            if not integration:
                return None, "Intégration non trouvée"
            
            # Vérifier que l'intégration est active
            if not integration.actif:
                return None, "Cette intégration est désactivée"
            
            # Préparer l'URL
            url = f"{integration.url_base.rstrip('/')}/{endpoint.lstrip('/')}"
            
            # Préparer les headers
            request_headers = headers or {}
            request_headers['Content-Type'] = 'application/json'
            
            # Ajouter la clé API selon le type d'API
            if integration.type_api == 'header':
                request_headers['X-API-Key'] = integration.cle_api
            elif integration.type_api == 'bearer':
                request_headers['Authorization'] = f"Bearer {integration.cle_api}"
            elif integration.type_api == 'basic':
                # Pour l'authentification Basic, on utiliserait requests.auth.HTTPBasicAuth
                # mais pour simplifier, on ne l'implémente pas ici
                pass
            
            # Ajouter les paramètres additionnels
            request_params = params or {}
            if integration.parametres_additionnels:
                additional_params = json.loads(integration.parametres_additionnels)
                request_params.update(additional_params)
            
            # Si le type d'API est 'query', ajouter la clé API aux paramètres
            if integration.type_api == 'query':
                request_params['api_key'] = integration.cle_api
            
            # Exécuter la requête
            response = None
            if method.upper() == 'GET':
                response = requests.get(url, params=request_params, headers=request_headers)
            elif method.upper() == 'POST':
                response = requests.post(url, json=data, params=request_params, headers=request_headers)
            elif method.upper() == 'PUT':
                response = requests.put(url, json=data, params=request_params, headers=request_headers)
            elif method.upper() == 'DELETE':
                response = requests.delete(url, params=request_params, headers=request_headers)
            else:
                return None, f"Méthode HTTP non prise en charge: {method}"
            
            # Vérifier la réponse
            if response.status_code >= 200 and response.status_code < 300:
                try:
                    return response.json(), None
                except ValueError:
                    return response.text, None
            else:
                error_message = f"Erreur API ({response.status_code}): {response.text}"
                logger.error(error_message)
                return None, error_message
            
        except requests.exceptions.RequestException as e:
            error_message = f"Erreur de connexion à l'API: {str(e)}"
            logger.error(error_message)
            return None, error_message
        except Exception as e:
            error_message = f"Erreur lors de l'exécution de la requête API: {str(e)}"
            logger.error(error_message)
            return None, error_message
    
    @staticmethod
    def sync_with_external_system(agence_id, type_systeme, entite=None, action=None, donnees=None):
        """Synchronise des données avec un système externe"""
        try:
            # Récupérer l'intégration correspondant au type de système
            integration = IntegrationAPI.query.filter_by(
                agence_id=agence_id,
                type_api=type_systeme,
                actif=True
            ).first()
            
            if not integration:
                return False, f"Aucune intégration active trouvée pour le système {type_systeme}"
            
            # Déterminer l'endpoint et la méthode en fonction de l'entité et de l'action
            endpoint = f"{entite}" if entite else ""
            method = 'GET'
            
            if action == 'create':
                method = 'POST'
            elif action == 'update':
                method = 'PUT'
            elif action == 'delete':
                method = 'DELETE'
            
            # Exécuter la requête API
            result, error = IntegrationService.execute_api_request(
                integration.id,
                agence_id,
                endpoint,
                method=method,
                data=donnees
            )
            
            if error:
                return False, error
            
            return True, result
            
        except Exception as e:
            error_message = f"Erreur lors de la synchronisation avec le système externe: {str(e)}"
            logger.error(error_message)
            return False, error_message
    
    @staticmethod
    def get_property_listings(agence_id, source='internal', params=None):
        """Récupère les annonces immobilières depuis une source externe ou interne"""
        try:
            if source == 'internal':
                # Utiliser les données internes (biens disponibles)
                from app.services.bien_service import BienService
                biens, _ = BienService.get_biens_disponibles(agence_id)
                return biens, None
            else:
                # Récupérer l'intégration pour la source spécifiée
                integration = IntegrationAPI.query.filter_by(
                    agence_id=agence_id,
                    nom=source,
                    actif=True
                ).first()
                
                if not integration:
                    return None, f"Aucune intégration active trouvée pour la source {source}"
                
                # Exécuter la requête API
                result, error = IntegrationService.execute_api_request(
                    integration.id,
                    agence_id,
                    "listings",
                    params=params
                )
                
                if error:
                    return None, error
                
                return result, None
                
        except Exception as e:
            error_message = f"Erreur lors de la récupération des annonces immobilières: {str(e)}"
            logger.error(error_message)
            return None, error_message
    
    @staticmethod
    def publish_property(agence_id, bien_id, platforms=None):
        """Publie une annonce immobilière sur des plateformes externes"""
        try:
            # Récupérer les informations du bien
            from app.services.bien_service import BienService
            bien, error = BienService.get_bien_by_id(bien_id, agence_id)
            
            if error:
                return False, error
            
            # Si aucune plateforme n'est spécifiée, utiliser toutes les intégrations actives
            if not platforms:
                integrations = IntegrationAPI.query.filter_by(
                    agence_id=agence_id,
                    actif=True
                ).all()
            else:
                # Sinon, récupérer les intégrations spécifiées
                integrations = IntegrationAPI.query.filter(
                    IntegrationAPI.agence_id == agence_id,
                    IntegrationAPI.actif == True,
                    IntegrationAPI.nom.in_(platforms)
                ).all()
            
            if not integrations:
                return False, "Aucune intégration active trouvée"
            
            # Préparer les données du bien pour la publication
            property_data = {
                'title': bien.titre,
                'description': bien.description,
                'type': bien.type,
                'price': bien.prix,
                'area': bien.surface,
                'rooms': bien.nombre_pieces,
                'bedrooms': bien.nombre_chambres,
                'bathrooms': bien.nombre_salles_bain,
                'address': {
                    'street': bien.adresse,
                    'city': bien.ville,
                    'postal_code': bien.code_postal,
                    'country': bien.pays
                },
                'features': json.loads(bien.caracteristiques) if bien.caracteristiques else [],
                'status': 'available' if bien.disponible else 'unavailable',
                'created_at': bien.date_creation.isoformat() if bien.date_creation else None,
                'updated_at': bien.date_modification.isoformat() if bien.date_modification else None
            }
            
            # Publier sur chaque plateforme
            results = []
            for integration in integrations:
                result, error = IntegrationService.execute_api_request(
                    integration.id,
                    agence_id,
                    "properties",
                    method='POST',
                    data=property_data
                )
                
                results.append({
                    'platform': integration.nom,
                    'success': error is None,
                    'result': result,
                    'error': error
                })
            
            # Vérifier si au moins une publication a réussi
            success = any(r['success'] for r in results)
            
            return success, results
            
        except Exception as e:
            error_message = f"Erreur lors de la publication de l'annonce immobilière: {str(e)}"
            logger.error(error_message)
            return False, error_message
    
    @staticmethod
    def get_market_data(agence_id, location=None, property_type=None):
        """Récupère des données de marché immobilier depuis une API externe"""
        try:
            # Récupérer l'intégration pour les données de marché
            integration = IntegrationAPI.query.filter_by(
                agence_id=agence_id,
                type_api='market_data',
                actif=True
            ).first()
            
            if not integration:
                return None, "Aucune intégration active trouvée pour les données de marché"
            
            # Préparer les paramètres
            params = {}
            if location:
                params['location'] = location
            if property_type:
                params['property_type'] = property_type
            
            # Exécuter la requête API
            result, error = IntegrationService.execute_api_request(
                integration.id,
                agence_id,
                "market/data",
                params=params
            )
            
            if error:
                return None, error
            
            return result, None
            
        except Exception as e:
            error_message = f"Erreur lors de la récupération des données de marché: {str(e)}"
            logger.error(error_message)
            return None, error_message
    
    @staticmethod
    def send_email_via_api(agence_id, destinataire, sujet, contenu, pieces_jointes=None):
        """Envoie un email via une API d'emailing"""
        try:
            # Récupérer l'intégration pour l'emailing
            integration = IntegrationAPI.query.filter_by(
                agence_id=agence_id,
                type_api='email',
                actif=True
            ).first()
            
            if not integration:
                return False, "Aucune intégration active trouvée pour l'envoi d'emails"
            
            # Préparer les données de l'email
            email_data = {
                'to': destinataire,
                'subject': sujet,
                'content': contenu,
                'attachments': pieces_jointes
            }
            
            # Récupérer l'adresse email de l'expéditeur depuis les paramètres
            email_expediteur = ParametreService.get_valeur_parametre(
                agence_id,
                'email_expediteur',
                'contact@agence.com'
            )
            
            email_data['from'] = email_expediteur
            
            # Exécuter la requête API
            result, error = IntegrationService.execute_api_request(
                integration.id,
                agence_id,
                "send",
                method='POST',
                data=email_data
            )
            
            if error:
                return False, error
            
            return True, result
            
        except Exception as e:
            error_message = f"Erreur lors de l'envoi de l'email: {str(e)}"
            logger.error(error_message)
            return False, error_message
    
    @staticmethod
    def send_sms_notification(agence_id, numero_telephone, message):
        """Envoie une notification SMS via une API"""
        try:
            # Récupérer l'intégration pour les SMS
            integration = IntegrationAPI.query.filter_by(
                agence_id=agence_id,
                type_api='sms',
                actif=True
            ).first()
            
            if not integration:
                return False, "Aucune intégration active trouvée pour l'envoi de SMS"
            
            # Préparer les données du SMS
            sms_data = {
                'to': numero_telephone,
                'message': message
            }
            
            # Récupérer le numéro d'expéditeur depuis les paramètres
            numero_expediteur = ParametreService.get_valeur_parametre(
                agence_id,
                'numero_expediteur_sms',
                None
            )
            
            if numero_expediteur:
                sms_data['from'] = numero_expediteur
            
            # Exécuter la requête API
            result, error = IntegrationService.execute_api_request(
                integration.id,
                agence_id,
                "sms/send",
                method='POST',
                data=sms_data
            )
            
            if error:
                return False, error
            
            return True, result
            
        except Exception as e:
            error_message = f"Erreur lors de l'envoi du SMS: {str(e)}"
            logger.error(error_message)
            return False, error_message