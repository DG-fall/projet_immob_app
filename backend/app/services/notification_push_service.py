import logging
import json
from datetime import datetime
from app.models import Agence, User, Locataire, Bailleur, NotificationPush
from app import db
from app.services.parametre_service import ParametreService

logger = logging.getLogger(__name__)

class NotificationPushService:
    @staticmethod
    def enregistrer_token(token, type_utilisateur, utilisateur_id, agence_id):
        """Enregistre ou met à jour un token pour les notifications push
        
        Args:
            token (str): Le token du dispositif
            type_utilisateur (str): Le type d'utilisateur ('utilisateur', 'locataire', 'bailleur')
            utilisateur_id (int): L'ID de l'utilisateur
            agence_id (int): L'ID de l'agence
            
        Returns:
            tuple: (bool, str) - (succès, message)
        """
        try:
            # Vérifier que l'agence existe
            agence = Agence.query.get(agence_id)
            if not agence:
                return False, "Agence non trouvée"
            
            # Vérifier que l'utilisateur existe selon son type
            if type_utilisateur == 'utilisateur':
                utilisateur = User.query.filter_by(id=utilisateur_id, agence_id=agence_id).first()
                if not utilisateur:
                    return False, "Utilisateur non trouvé"
            elif type_utilisateur == 'locataire':
                utilisateur = Locataire.query.filter_by(id=utilisateur_id, agence_id=agence_id).first()
                if not utilisateur:
                    return False, "Locataire non trouvé"
            elif type_utilisateur == 'bailleur':
                utilisateur = Bailleur.query.filter_by(id=utilisateur_id, agence_id=agence_id).first()
                if not utilisateur:
                    return False, "Bailleur non trouvé"
            else:
                return False, "Type d'utilisateur non valide"
            
            # Vérifier si le token existe déjà pour cet utilisateur
            notification_push = NotificationPush.query.filter_by(
                token=token,
                type_utilisateur=type_utilisateur,
                utilisateur_id=utilisateur_id,
                agence_id=agence_id
            ).first()
            
            if notification_push:
                # Mettre à jour la date de dernière mise à jour
                notification_push.date_mise_a_jour = datetime.utcnow()
                db.session.commit()
                return True, "Token mis à jour"
            else:
                # Créer un nouveau token
                nouvelle_notification = NotificationPush(
                    token=token,
                    type_utilisateur=type_utilisateur,
                    utilisateur_id=utilisateur_id,
                    agence_id=agence_id,
                    date_creation=datetime.utcnow(),
                    date_mise_a_jour=datetime.utcnow(),
                    actif=True
                )
                db.session.add(nouvelle_notification)
                db.session.commit()
                return True, "Token enregistré"
        except Exception as e:
            db.session.rollback()
            logger.error(f"Erreur lors de l'enregistrement du token: {str(e)}")
            return False, f"Erreur lors de l'enregistrement du token: {str(e)}"
    
    @staticmethod
    def supprimer_token(token, type_utilisateur=None, utilisateur_id=None, agence_id=None):
        """Supprime un token pour les notifications push
        
        Args:
            token (str): Le token du dispositif
            type_utilisateur (str, optional): Le type d'utilisateur
            utilisateur_id (int, optional): L'ID de l'utilisateur
            agence_id (int, optional): L'ID de l'agence
            
        Returns:
            tuple: (bool, str) - (succès, message)
        """
        try:
            # Construire la requête de base
            query = NotificationPush.query.filter_by(token=token)
            
            # Ajouter les filtres optionnels
            if type_utilisateur:
                query = query.filter_by(type_utilisateur=type_utilisateur)
            if utilisateur_id:
                query = query.filter_by(utilisateur_id=utilisateur_id)
            if agence_id:
                query = query.filter_by(agence_id=agence_id)
            
            # Exécuter la suppression
            count = query.delete()
            db.session.commit()
            
            if count > 0:
                return True, f"{count} token(s) supprimé(s)"
            else:
                return False, "Aucun token trouvé"
        except Exception as e:
            db.session.rollback()
            logger.error(f"Erreur lors de la suppression du token: {str(e)}")
            return False, f"Erreur lors de la suppression du token: {str(e)}"
    
    @staticmethod
    def desactiver_token(token, type_utilisateur=None, utilisateur_id=None, agence_id=None):
        """Désactive un token pour les notifications push
        
        Args:
            token (str): Le token du dispositif
            type_utilisateur (str, optional): Le type d'utilisateur
            utilisateur_id (int, optional): L'ID de l'utilisateur
            agence_id (int, optional): L'ID de l'agence
            
        Returns:
            tuple: (bool, str) - (succès, message)
        """
        try:
            # Construire la requête de base
            query = NotificationPush.query.filter_by(token=token)
            
            # Ajouter les filtres optionnels
            if type_utilisateur:
                query = query.filter_by(type_utilisateur=type_utilisateur)
            if utilisateur_id:
                query = query.filter_by(utilisateur_id=utilisateur_id)
            if agence_id:
                query = query.filter_by(agence_id=agence_id)
            
            # Récupérer tous les tokens correspondants
            tokens = query.all()
            
            if not tokens:
                return False, "Aucun token trouvé"
            
            # Désactiver les tokens
            for token_obj in tokens:
                token_obj.actif = False
                token_obj.date_mise_a_jour = datetime.utcnow()
            
            db.session.commit()
            return True, f"{len(tokens)} token(s) désactivé(s)"
        except Exception as e:
            db.session.rollback()
            logger.error(f"Erreur lors de la désactivation du token: {str(e)}")
            return False, f"Erreur lors de la désactivation du token: {str(e)}"
    
    @staticmethod
    def envoyer_notification(titre, message, donnees, destinataires, agence_id):
        """Envoie une notification push à des destinataires
        
        Args:
            titre (str): Le titre de la notification
            message (str): Le message de la notification
            donnees (dict): Les données supplémentaires à envoyer
            destinataires (dict): Les destinataires de la notification
                Format: {
                    'utilisateurs': [id1, id2, ...],
                    'locataires': [id1, id2, ...],
                    'bailleurs': [id1, id2, ...],
                    'tous_utilisateurs': bool,
                    'tous_locataires': bool,
                    'tous_bailleurs': bool
                }
            agence_id (int): L'ID de l'agence
            
        Returns:
            tuple: (dict, str) - (résultats, message d'erreur)
        """
        try:
            # Vérifier que l'agence existe
            agence = Agence.query.get(agence_id)
            if not agence:
                return None, "Agence non trouvée"
            
            # Récupérer les paramètres de configuration des notifications push
            fournisseur = ParametreService.get_valeur_parametre(
                agence_id,
                'notification_push_fournisseur',
                'firebase'
            )
            
            api_key = ParametreService.get_valeur_parametre(
                agence_id,
                'notification_push_api_key',
                None
            )
            
            if not api_key:
                return None, "Clé API non configurée pour les notifications push"
            
            # Récupérer les tokens des destinataires
            tokens = []
            
            # Utilisateurs
            if destinataires.get('tous_utilisateurs', False):
                tokens_utilisateurs = NotificationPushService._get_tokens_par_type(
                    'utilisateur', None, agence_id, True
                )
                tokens.extend(tokens_utilisateurs)
            elif destinataires.get('utilisateurs', []):
                for utilisateur_id in destinataires['utilisateurs']:
                    tokens_utilisateur = NotificationPushService._get_tokens_par_type(
                        'utilisateur', utilisateur_id, agence_id, True
                    )
                    tokens.extend(tokens_utilisateur)
            
            # Locataires
            if destinataires.get('tous_locataires', False):
                tokens_locataires = NotificationPushService._get_tokens_par_type(
                    'locataire', None, agence_id, True
                )
                tokens.extend(tokens_locataires)
            elif destinataires.get('locataires', []):
                for locataire_id in destinataires['locataires']:
                    tokens_locataire = NotificationPushService._get_tokens_par_type(
                        'locataire', locataire_id, agence_id, True
                    )
                    tokens.extend(tokens_locataire)
            
            # Bailleurs
            if destinataires.get('tous_bailleurs', False):
                tokens_bailleurs = NotificationPushService._get_tokens_par_type(
                    'bailleur', None, agence_id, True
                )
                tokens.extend(tokens_bailleurs)
            elif destinataires.get('bailleurs', []):
                for bailleur_id in destinataires['bailleurs']:
                    tokens_bailleur = NotificationPushService._get_tokens_par_type(
                        'bailleur', bailleur_id, agence_id, True
                    )
                    tokens.extend(tokens_bailleur)
            
            # Supprimer les doublons
            tokens = list(set(tokens))
            
            if not tokens:
                return {'envoyees': 0, 'echecs': 0, 'tokens': 0}, "Aucun destinataire trouvé"
            
            # Envoyer les notifications selon le fournisseur
            if fournisseur == 'firebase':
                resultats = NotificationPushService._envoyer_via_firebase(
                    tokens, titre, message, donnees, api_key
                )
            elif fournisseur == 'onesignal':
                resultats = NotificationPushService._envoyer_via_onesignal(
                    tokens, titre, message, donnees, api_key
                )
            else:
                return None, f"Fournisseur de notifications push non pris en charge: {fournisseur}"
            
            return resultats, None
        except Exception as e:
            logger.error(f"Erreur lors de l'envoi des notifications push: {str(e)}")
            return None, f"Erreur lors de l'envoi des notifications push: {str(e)}"
    
    @staticmethod
    def _get_tokens_par_type(type_utilisateur, utilisateur_id=None, agence_id=None, actif_seulement=True):
        """Récupère les tokens pour un type d'utilisateur
        
        Args:
            type_utilisateur (str): Le type d'utilisateur
            utilisateur_id (int, optional): L'ID de l'utilisateur
            agence_id (int, optional): L'ID de l'agence
            actif_seulement (bool, optional): Ne récupérer que les tokens actifs
            
        Returns:
            list: Liste des tokens
        """
        try:
            # Construire la requête de base
            query = NotificationPush.query.filter_by(type_utilisateur=type_utilisateur)
            
            # Ajouter les filtres optionnels
            if utilisateur_id:
                query = query.filter_by(utilisateur_id=utilisateur_id)
            if agence_id:
                query = query.filter_by(agence_id=agence_id)
            if actif_seulement:
                query = query.filter_by(actif=True)
            
            # Exécuter la requête
            notifications = query.all()
            
            # Extraire les tokens
            return [notification.token for notification in notifications]
        except Exception as e:
            logger.error(f"Erreur lors de la récupération des tokens: {str(e)}")
            return []
    
    @staticmethod
    def _envoyer_via_firebase(tokens, titre, message, donnees, api_key):
        """Envoie des notifications via Firebase Cloud Messaging
        
        Args:
            tokens (list): Liste des tokens FCM
            titre (str): Le titre de la notification
            message (str): Le message de la notification
            donnees (dict): Les données supplémentaires
            api_key (str): La clé API Firebase
            
        Returns:
            dict: Résultats de l'envoi
        """
        try:
            import requests
            
            # Préparer les données
            payload = {
                'notification': {
                    'title': titre,
                    'body': message,
                    'sound': 'default'
                },
                'data': donnees,
                'priority': 'high'
            }
            
            # Firebase ne permet pas d'envoyer à plus de 1000 tokens à la fois
            # Diviser les tokens en groupes de 1000
            resultats = {
                'envoyees': 0,
                'echecs': 0,
                'tokens': len(tokens)
            }
            
            for i in range(0, len(tokens), 1000):
                groupe_tokens = tokens[i:i+1000]
                payload['registration_ids'] = groupe_tokens
                
                # Envoyer la requête
                response = requests.post(
                    'https://fcm.googleapis.com/fcm/send',
                    headers={
                        'Authorization': f'key={api_key}',
                        'Content-Type': 'application/json'
                    },
                    data=json.dumps(payload)
                )
                
                # Traiter la réponse
                if response.status_code == 200:
                    reponse_data = response.json()
                    resultats['envoyees'] += reponse_data.get('success', 0)
                    resultats['echecs'] += reponse_data.get('failure', 0)
                else:
                    resultats['echecs'] += len(groupe_tokens)
            
            return resultats
        except Exception as e:
            logger.error(f"Erreur lors de l'envoi via Firebase: {str(e)}")
            return {'envoyees': 0, 'echecs': len(tokens), 'tokens': len(tokens)}
    
    @staticmethod
    def _envoyer_via_onesignal(tokens, titre, message, donnees, api_key):
        """Envoie des notifications via OneSignal
        
        Args:
            tokens (list): Liste des tokens OneSignal
            titre (str): Le titre de la notification
            message (str): Le message de la notification
            donnees (dict): Les données supplémentaires
            api_key (str): La clé API OneSignal
            
        Returns:
            dict: Résultats de l'envoi
        """
        try:
            import requests
            
            # Préparer les données
            payload = {
                'app_id': api_key,
                'include_player_ids': tokens,
                'headings': {'en': titre},
                'contents': {'en': message},
                'data': donnees
            }
            
            # OneSignal ne permet pas d'envoyer à plus de 2000 tokens à la fois
            # Diviser les tokens en groupes de 2000
            resultats = {
                'envoyees': 0,
                'echecs': 0,
                'tokens': len(tokens)
            }
            
            for i in range(0, len(tokens), 2000):
                groupe_tokens = tokens[i:i+2000]
                payload['include_player_ids'] = groupe_tokens
                
                # Envoyer la requête
                response = requests.post(
                    'https://onesignal.com/api/v1/notifications',
                    headers={
                        'Content-Type': 'application/json',
                        'Authorization': f'Basic {api_key}'
                    },
                    data=json.dumps(payload)
                )
                
                # Traiter la réponse
                if response.status_code == 200:
                    reponse_data = response.json()
                    resultats['envoyees'] += reponse_data.get('successful', 0)
                    resultats['echecs'] += reponse_data.get('failed', 0)
                else:
                    resultats['echecs'] += len(groupe_tokens)
            
            return resultats
        except Exception as e:
            logger.error(f"Erreur lors de l'envoi via OneSignal: {str(e)}")
            return {'envoyees': 0, 'echecs': len(tokens), 'tokens': len(tokens)}
    
    @staticmethod
    def nettoyer_tokens_inactifs(jours_inactivite=90, agence_id=None):
        """Nettoie les tokens inactifs depuis un certain nombre de jours
        
        Args:
            jours_inactivite (int, optional): Nombre de jours d'inactivité
            agence_id (int, optional): L'ID de l'agence
            
        Returns:
            tuple: (int, str) - (nombre de tokens supprimés, message)
        """
        try:
            from datetime import timedelta
            
            # Calculer la date limite
            date_limite = datetime.utcnow() - timedelta(days=jours_inactivite)
            
            # Construire la requête de base
            query = NotificationPush.query.filter(
                NotificationPush.date_mise_a_jour < date_limite
            )
            
            # Ajouter le filtre d'agence si spécifié
            if agence_id:
                query = query.filter_by(agence_id=agence_id)
            
            # Compter et supprimer les tokens
            count = query.count()
            query.delete()
            db.session.commit()
            
            return count, f"{count} token(s) inactif(s) supprimé(s)"
        except Exception as e:
            db.session.rollback()
            logger.error(f"Erreur lors du nettoyage des tokens inactifs: {str(e)}")
            return 0, f"Erreur lors du nettoyage des tokens inactifs: {str(e)}"