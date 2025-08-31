import logging
import json
import hmac
import hashlib
import base64
from datetime import datetime
from app.models import Agence, Webhook, WebhookLog
from app import db
from app.services.parametre_service import ParametreService
import requests

logger = logging.getLogger(__name__)

class WebhookService:
    @staticmethod
    def get_all_webhooks(agence_id):
        """Récupère tous les webhooks configurés pour une agence"""
        try:
            webhooks = Webhook.query.filter_by(agence_id=agence_id).all()
            return webhooks, None
        except Exception as e:
            logger.error(f"Erreur lors de la récupération des webhooks: {str(e)}")
            return None, f"Erreur lors de la récupération des webhooks: {str(e)}"
    
    @staticmethod
    def get_webhook_by_id(webhook_id, agence_id):
        """Récupère un webhook par son ID"""
        try:
            webhook = Webhook.query.filter_by(id=webhook_id, agence_id=agence_id).first()
            if not webhook:
                return None, "Webhook non trouvé"
            
            return webhook, None
        except Exception as e:
            logger.error(f"Erreur lors de la récupération du webhook: {str(e)}")
            return None, f"Erreur lors de la récupération du webhook: {str(e)}"
    
    @staticmethod
    def creer_webhook(nom, url, evenements, secret, actif, agence_id):
        """Crée un nouveau webhook"""
        try:
            # Vérifier que l'agence existe
            agence = Agence.query.get(agence_id)
            if not agence:
                return None, "Agence non trouvée"
            
            # Vérifier que l'URL est valide
            if not url.startswith('http'):
                return None, "L'URL doit commencer par http:// ou https://"
            
            # Créer le webhook
            nouveau_webhook = Webhook(
                nom=nom,
                url=url,
                evenements=evenements,  # Liste d'événements au format JSON
                secret=secret,
                actif=actif,
                date_creation=datetime.utcnow(),
                agence_id=agence_id
            )
            
            db.session.add(nouveau_webhook)
            db.session.commit()
            
            return nouveau_webhook, None
        except Exception as e:
            db.session.rollback()
            logger.error(f"Erreur lors de la création du webhook: {str(e)}")
            return None, f"Erreur lors de la création du webhook: {str(e)}"
    
    @staticmethod
    def modifier_webhook(webhook_id, nom, url, evenements, secret, actif, agence_id):
        """Modifie un webhook existant"""
        try:
            # Récupérer le webhook
            webhook = Webhook.query.filter_by(id=webhook_id, agence_id=agence_id).first()
            if not webhook:
                return None, "Webhook non trouvé"
            
            # Vérifier que l'URL est valide
            if not url.startswith('http'):
                return None, "L'URL doit commencer par http:// ou https://"
            
            # Mettre à jour le webhook
            webhook.nom = nom
            webhook.url = url
            webhook.evenements = evenements
            webhook.secret = secret
            webhook.actif = actif
            
            db.session.commit()
            
            return webhook, None
        except Exception as e:
            db.session.rollback()
            logger.error(f"Erreur lors de la modification du webhook: {str(e)}")
            return None, f"Erreur lors de la modification du webhook: {str(e)}"
    
    @staticmethod
    def supprimer_webhook(webhook_id, agence_id):
        """Supprime un webhook"""
        try:
            # Récupérer le webhook
            webhook = Webhook.query.filter_by(id=webhook_id, agence_id=agence_id).first()
            if not webhook:
                return False, "Webhook non trouvé"
            
            # Supprimer les logs associés
            WebhookLog.query.filter_by(webhook_id=webhook_id).delete()
            
            # Supprimer le webhook
            db.session.delete(webhook)
            db.session.commit()
            
            return True, None
        except Exception as e:
            db.session.rollback()
            logger.error(f"Erreur lors de la suppression du webhook: {str(e)}")
            return False, f"Erreur lors de la suppression du webhook: {str(e)}"
    
    @staticmethod
    def activer_desactiver_webhook(webhook_id, actif, agence_id):
        """Active ou désactive un webhook"""
        try:
            # Récupérer le webhook
            webhook = Webhook.query.filter_by(id=webhook_id, agence_id=agence_id).first()
            if not webhook:
                return False, "Webhook non trouvé"
            
            # Mettre à jour le statut
            webhook.actif = actif
            db.session.commit()
            
            return True, None
        except Exception as e:
            db.session.rollback()
            logger.error(f"Erreur lors de l'activation/désactivation du webhook: {str(e)}")
            return False, f"Erreur lors de l'activation/désactivation du webhook: {str(e)}"
    
    @staticmethod
    def declencher_webhook(evenement, donnees, agence_id):
        """Déclenche tous les webhooks configurés pour un événement spécifique"""
        try:
            # Récupérer les webhooks actifs pour cet événement
            webhooks = Webhook.query.filter_by(agence_id=agence_id, actif=True).all()
            webhooks_a_declencher = []
            
            for webhook in webhooks:
                # Vérifier si le webhook est configuré pour cet événement
                evenements = webhook.evenements
                if isinstance(evenements, str):
                    try:
                        evenements = json.loads(evenements)
                    except:
                        evenements = []
                
                if evenement in evenements or '*' in evenements:
                    webhooks_a_declencher.append(webhook)
            
            # Déclencher les webhooks
            resultats = []
            for webhook in webhooks_a_declencher:
                success, message = WebhookService._envoyer_webhook(webhook, evenement, donnees)
                resultats.append({
                    'webhook_id': webhook.id,
                    'nom': webhook.nom,
                    'success': success,
                    'message': message
                })
            
            return resultats, None
        except Exception as e:
            logger.error(f"Erreur lors du déclenchement des webhooks: {str(e)}")
            return None, f"Erreur lors du déclenchement des webhooks: {str(e)}"
    
    @staticmethod
    def _envoyer_webhook(webhook, evenement, donnees):
        """Envoie une requête webhook à l'URL configurée"""
        try:
            # Préparer les données
            payload = {
                'evenement': evenement,
                'timestamp': datetime.utcnow().isoformat(),
                'agence_id': webhook.agence_id,
                'donnees': donnees
            }
            
            # Convertir en JSON
            payload_json = json.dumps(payload)
            
            # Générer la signature si un secret est configuré
            headers = {
                'Content-Type': 'application/json',
                'User-Agent': 'ImmoGest-Webhook',
                'X-Webhook-Event': evenement
            }
            
            if webhook.secret:
                signature = WebhookService._generer_signature(payload_json, webhook.secret)
                headers['X-Webhook-Signature'] = signature
            
            # Envoyer la requête
            response = requests.post(
                webhook.url,
                data=payload_json,
                headers=headers,
                timeout=10  # Timeout de 10 secondes
            )
            
            # Enregistrer le log
            log = WebhookLog(
                webhook_id=webhook.id,
                evenement=evenement,
                date_envoi=datetime.utcnow(),
                statut=response.status_code,
                reponse=response.text[:500],  # Limiter la taille de la réponse
                payload=payload_json[:500]  # Limiter la taille du payload
            )
            db.session.add(log)
            db.session.commit()
            
            # Vérifier le statut de la réponse
            if response.status_code >= 200 and response.status_code < 300:
                return True, f"Webhook envoyé avec succès (statut {response.status_code})"
            else:
                return False, f"Échec de l'envoi du webhook (statut {response.status_code})"
        except requests.exceptions.RequestException as e:
            # Enregistrer le log en cas d'erreur
            log = WebhookLog(
                webhook_id=webhook.id,
                evenement=evenement,
                date_envoi=datetime.utcnow(),
                statut=0,  # 0 pour indiquer une erreur de connexion
                reponse=str(e)[:500],
                payload=json.dumps(payload)[:500] if 'payload' in locals() else ''
            )
            db.session.add(log)
            db.session.commit()
            
            return False, f"Erreur de connexion: {str(e)}"
        except Exception as e:
            logger.error(f"Erreur lors de l'envoi du webhook: {str(e)}")
            return False, f"Erreur lors de l'envoi du webhook: {str(e)}"
    
    @staticmethod
    def _generer_signature(payload, secret):
        """Génère une signature HMAC pour le payload"""
        try:
            # Convertir le secret en bytes si nécessaire
            if isinstance(secret, str):
                secret = secret.encode('utf-8')
            
            # Convertir le payload en bytes si nécessaire
            if isinstance(payload, str):
                payload = payload.encode('utf-8')
            
            # Générer la signature HMAC-SHA256
            signature = hmac.new(secret, payload, hashlib.sha256).digest()
            
            # Encoder en base64
            return base64.b64encode(signature).decode('utf-8')
        except Exception as e:
            logger.error(f"Erreur lors de la génération de la signature: {str(e)}")
            return ""
    
    @staticmethod
    def verifier_signature(payload, signature, secret):
        """Vérifie la signature d'un webhook entrant"""
        try:
            # Générer la signature attendue
            signature_attendue = WebhookService._generer_signature(payload, secret)
            
            # Comparer les signatures (comparaison sécurisée pour éviter les attaques temporelles)
            return hmac.compare_digest(signature, signature_attendue)
        except Exception as e:
            logger.error(f"Erreur lors de la vérification de la signature: {str(e)}")
            return False
    
    @staticmethod
    def get_logs_webhook(webhook_id, agence_id, limite=100, offset=0):
        """Récupère les logs d'un webhook"""
        try:
            # Vérifier que le webhook existe et appartient à l'agence
            webhook = Webhook.query.filter_by(id=webhook_id, agence_id=agence_id).first()
            if not webhook:
                return None, "Webhook non trouvé"
            
            # Récupérer les logs
            logs = WebhookLog.query.filter_by(webhook_id=webhook_id)\
                .order_by(WebhookLog.date_envoi.desc())\
                .limit(limite).offset(offset).all()
            
            # Compter le nombre total de logs
            total = WebhookLog.query.filter_by(webhook_id=webhook_id).count()
            
            return {
                'logs': logs,
                'total': total,
                'limite': limite,
                'offset': offset
            }, None
        except Exception as e:
            logger.error(f"Erreur lors de la récupération des logs du webhook: {str(e)}")
            return None, f"Erreur lors de la récupération des logs du webhook: {str(e)}"
    
    @staticmethod
    def retenter_webhook(log_id, agence_id):
        """Retente l'envoi d'un webhook à partir d'un log"""
        try:
            # Récupérer le log
            log = WebhookLog.query.get(log_id)
            if not log:
                return False, "Log non trouvé"
            
            # Récupérer le webhook
            webhook = Webhook.query.get(log.webhook_id)
            if not webhook or webhook.agence_id != agence_id:
                return False, "Webhook non trouvé ou non autorisé"
            
            # Vérifier que le webhook est actif
            if not webhook.actif:
                return False, "Le webhook est désactivé"
            
            # Récupérer le payload du log
            try:
                payload = json.loads(log.payload)
                evenement = log.evenement
                donnees = payload.get('donnees', {})
            except:
                return False, "Impossible de récupérer les données du log"
            
            # Retenter l'envoi
            success, message = WebhookService._envoyer_webhook(webhook, evenement, donnees)
            
            return success, message
        except Exception as e:
            logger.error(f"Erreur lors de la nouvelle tentative d'envoi du webhook: {str(e)}")
            return False, f"Erreur lors de la nouvelle tentative d'envoi du webhook: {str(e)}"
    
    @staticmethod
    def traiter_webhook_entrant(payload, headers, agence_id):
        """Traite un webhook entrant"""
        try:
            # Vérifier que l'agence existe
            agence = Agence.query.get(agence_id)
            if not agence:
                return False, "Agence non trouvée"
            
            # Récupérer la clé secrète pour les webhooks entrants
            secret = ParametreService.get_valeur_parametre(
                agence_id,
                'webhook_entrant_secret',
                None
            )
            
            if not secret:
                return False, "Clé secrète non configurée pour les webhooks entrants"
            
            # Vérifier la signature si elle est présente
            signature = headers.get('X-Webhook-Signature')
            if signature:
                if not WebhookService.verifier_signature(payload, signature, secret):
                    return False, "Signature invalide"
            
            # Traiter le payload
            try:
                data = json.loads(payload)
                evenement = data.get('evenement')
                donnees = data.get('donnees', {})
                
                if not evenement:
                    return False, "Événement non spécifié"
                
                # Traiter l'événement selon son type
                # Cette partie dépend des événements que vous souhaitez traiter
                # Par exemple, pour un événement de paiement :
                if evenement == 'paiement.recu':
                    # Traiter le paiement
                    pass
                elif evenement == 'bien.modifie':
                    # Traiter la modification d'un bien
                    pass
                # etc.
                
                return True, f"Webhook traité avec succès: {evenement}"
            except json.JSONDecodeError:
                return False, "Payload JSON invalide"
            
        except Exception as e:
            logger.error(f"Erreur lors du traitement du webhook entrant: {str(e)}")
            return False, f"Erreur lors du traitement du webhook entrant: {str(e)}"