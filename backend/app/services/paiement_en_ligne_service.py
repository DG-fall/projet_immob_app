import stripe
import logging
from datetime import datetime
from app.models import Agence, Parametre, Paiement, Contrat, Locataire
from app import db
from app.services.parametre_service import ParametreService
from app.services.notification_service import NotificationService
from app.services.paiement_service import PaiementService

logger = logging.getLogger(__name__)

class PaiementEnLigneService:
    @staticmethod
    def initialiser_stripe(agence_id):
        """Initialise l'API Stripe avec la clé API de l'agence"""
        try:
            # Récupérer la clé API Stripe depuis les paramètres
            cle_api_stripe = ParametreService.get_valeur_parametre(
                agence_id,
                'stripe_api_key',
                None
            )
            
            if not cle_api_stripe:
                return False, "Clé API Stripe non configurée"
            
            # Initialiser Stripe
            stripe.api_key = cle_api_stripe
            
            return True, None
        except Exception as e:
            logger.error(f"Erreur lors de l'initialisation de Stripe: {str(e)}")
            return False, f"Erreur lors de l'initialisation de Stripe: {str(e)}"
    
    @staticmethod
    def creer_client_stripe(agence_id, locataire_id):
        """Crée un client Stripe pour un locataire"""
        try:
            # Initialiser Stripe
            success, error = PaiementEnLigneService.initialiser_stripe(agence_id)
            if not success:
                return None, error
            
            # Récupérer les informations du locataire
            locataire = Locataire.query.filter_by(id=locataire_id, agence_id=agence_id).first()
            if not locataire:
                return None, "Locataire non trouvé"
            
            # Vérifier si le locataire a déjà un ID client Stripe
            if locataire.stripe_customer_id:
                # Vérifier si le client existe toujours sur Stripe
                try:
                    customer = stripe.Customer.retrieve(locataire.stripe_customer_id)
                    return locataire.stripe_customer_id, None
                except stripe.error.InvalidRequestError:
                    # Le client n'existe plus, on va en créer un nouveau
                    pass
            
            # Créer un nouveau client Stripe
            customer = stripe.Customer.create(
                email=locataire.email,
                name=f"{locataire.prenom} {locataire.nom}",
                phone=locataire.telephone,
                metadata={
                    'locataire_id': locataire.id,
                    'agence_id': agence_id
                }
            )
            
            # Enregistrer l'ID client Stripe dans la base de données
            locataire.stripe_customer_id = customer.id
            db.session.commit()
            
            return customer.id, None
        except stripe.error.StripeError as e:
            db.session.rollback()
            logger.error(f"Erreur Stripe lors de la création du client: {str(e)}")
            return None, f"Erreur Stripe: {str(e)}"
        except Exception as e:
            db.session.rollback()
            logger.error(f"Erreur lors de la création du client Stripe: {str(e)}")
            return None, f"Erreur lors de la création du client Stripe: {str(e)}"
    
    @staticmethod
    def creer_session_paiement(agence_id, contrat_id, montant, description, success_url, cancel_url):
        """Crée une session de paiement Stripe pour un contrat"""
        try:
            # Initialiser Stripe
            success, error = PaiementEnLigneService.initialiser_stripe(agence_id)
            if not success:
                return None, error
            
            # Récupérer les informations du contrat
            contrat = Contrat.query.filter_by(id=contrat_id, agence_id=agence_id).first()
            if not contrat:
                return None, "Contrat non trouvé"
            
            # Récupérer le locataire
            locataire = Locataire.query.filter_by(id=contrat.locataire_id, agence_id=agence_id).first()
            if not locataire:
                return None, "Locataire non trouvé"
            
            # Créer ou récupérer le client Stripe
            customer_id, error = PaiementEnLigneService.creer_client_stripe(agence_id, locataire.id)
            if error:
                return None, error
            
            # Récupérer la devise depuis les paramètres
            devise = ParametreService.get_valeur_parametre(
                agence_id,
                'devise',
                'EUR'
            )
            
            # Créer la session de paiement
            session = stripe.checkout.Session.create(
                payment_method_types=['card'],
                customer=customer_id,
                line_items=[{
                    'price_data': {
                        'currency': devise.lower(),
                        'product_data': {
                            'name': f"Paiement - {contrat.reference}",
                            'description': description
                        },
                        'unit_amount': int(montant * 100)  # Stripe utilise les centimes
                    },
                    'quantity': 1,
                }],
                mode='payment',
                success_url=success_url,
                cancel_url=cancel_url,
                metadata={
                    'contrat_id': contrat.id,
                    'agence_id': agence_id,
                    'locataire_id': locataire.id,
                    'description': description
                }
            )
            
            return session, None
        except stripe.error.StripeError as e:
            logger.error(f"Erreur Stripe lors de la création de la session de paiement: {str(e)}")
            return None, f"Erreur Stripe: {str(e)}"
        except Exception as e:
            logger.error(f"Erreur lors de la création de la session de paiement: {str(e)}")
            return None, f"Erreur lors de la création de la session de paiement: {str(e)}"
    
    @staticmethod
    def traiter_webhook_stripe(agence_id, payload, signature_header):
        """Traite les webhooks Stripe"""
        try:
            # Initialiser Stripe
            success, error = PaiementEnLigneService.initialiser_stripe(agence_id)
            if not success:
                return False, error
            
            # Récupérer la clé secrète du webhook depuis les paramètres
            webhook_secret = ParametreService.get_valeur_parametre(
                agence_id,
                'stripe_webhook_secret',
                None
            )
            
            if not webhook_secret:
                return False, "Clé secrète du webhook Stripe non configurée"
            
            # Vérifier la signature du webhook
            try:
                event = stripe.Webhook.construct_event(
                    payload, signature_header, webhook_secret
                )
            except ValueError as e:
                return False, "Payload invalide"
            except stripe.error.SignatureVerificationError as e:
                return False, "Signature invalide"
            
            # Traiter l'événement
            if event['type'] == 'checkout.session.completed':
                session = event['data']['object']
                return PaiementEnLigneService._traiter_paiement_reussi(session)
            elif event['type'] == 'payment_intent.payment_failed':
                payment_intent = event['data']['object']
                return PaiementEnLigneService._traiter_paiement_echoue(payment_intent)
            
            # Événement non traité
            return True, "Événement non traité"
            
        except Exception as e:
            logger.error(f"Erreur lors du traitement du webhook Stripe: {str(e)}")
            return False, f"Erreur lors du traitement du webhook Stripe: {str(e)}"
    
    @staticmethod
    def _traiter_paiement_reussi(session):
        """Traite un paiement réussi"""
        try:
            # Récupérer les métadonnées
            metadata = session.get('metadata', {})
            contrat_id = metadata.get('contrat_id')
            agence_id = metadata.get('agence_id')
            locataire_id = metadata.get('locataire_id')
            description = metadata.get('description')
            
            if not contrat_id or not agence_id or not locataire_id:
                return False, "Métadonnées incomplètes"
            
            # Convertir les IDs en entiers
            contrat_id = int(contrat_id)
            agence_id = int(agence_id)
            locataire_id = int(locataire_id)
            
            # Récupérer le montant payé
            montant = session.get('amount_total', 0) / 100  # Convertir les centimes en unités
            
            # Créer le paiement dans la base de données
            paiement, error = PaiementService.creer_paiement(
                contrat_id=contrat_id,
                montant=montant,
                date_paiement=datetime.utcnow(),
                methode_paiement="Carte bancaire",
                reference_transaction=session.get('payment_intent'),
                commentaire=f"Paiement en ligne - {description}",
                agence_id=agence_id
            )
            
            if error:
                return False, error
            
            # Notifier le locataire
            NotificationService.creer_notification(
                user_id=None,  # Pas d'utilisateur spécifique
                titre="Paiement reçu",
                contenu=f"Votre paiement de {montant} a été reçu avec succès.",
                type="paiement",
                entite_id=paiement.id,
                entite_type="paiement",
                agence_id=agence_id,
                destinataire_externe=locataire_id,
                destinataire_type="locataire"
            )
            
            return True, None
            
        except Exception as e:
            db.session.rollback()
            logger.error(f"Erreur lors du traitement du paiement réussi: {str(e)}")
            return False, f"Erreur lors du traitement du paiement réussi: {str(e)}"
    
    @staticmethod
    def _traiter_paiement_echoue(payment_intent):
        """Traite un paiement échoué"""
        try:
            # Récupérer les métadonnées
            metadata = payment_intent.get('metadata', {})
            contrat_id = metadata.get('contrat_id')
            agence_id = metadata.get('agence_id')
            locataire_id = metadata.get('locataire_id')
            
            if not contrat_id or not agence_id or not locataire_id:
                return False, "Métadonnées incomplètes"
            
            # Convertir les IDs en entiers
            contrat_id = int(contrat_id)
            agence_id = int(agence_id)
            locataire_id = int(locataire_id)
            
            # Récupérer l'erreur
            charges = payment_intent.get('charges', {}).get('data', [])
            error_message = "Paiement échoué"
            if charges and len(charges) > 0:
                error_message = charges[0].get('failure_message', error_message)
            
            # Notifier le locataire
            NotificationService.creer_notification(
                user_id=None,  # Pas d'utilisateur spécifique
                titre="Échec du paiement",
                contenu=f"Votre paiement a échoué: {error_message}",
                type="paiement",
                entite_id=contrat_id,
                entite_type="contrat",
                agence_id=agence_id,
                destinataire_externe=locataire_id,
                destinataire_type="locataire"
            )
            
            return True, None
            
        except Exception as e:
            logger.error(f"Erreur lors du traitement du paiement échoué: {str(e)}")
            return False, f"Erreur lors du traitement du paiement échoué: {str(e)}"
    
    @staticmethod
    def configurer_paiement_recurrent(agence_id, contrat_id, jour_prelevement):
        """Configure un paiement récurrent pour un contrat"""
        try:
            # Initialiser Stripe
            success, error = PaiementEnLigneService.initialiser_stripe(agence_id)
            if not success:
                return False, error
            
            # Récupérer les informations du contrat
            contrat = Contrat.query.filter_by(id=contrat_id, agence_id=agence_id).first()
            if not contrat:
                return False, "Contrat non trouvé"
            
            # Récupérer le locataire
            locataire = Locataire.query.filter_by(id=contrat.locataire_id, agence_id=agence_id).first()
            if not locataire:
                return False, "Locataire non trouvé"
            
            # Vérifier que le locataire a un ID client Stripe
            if not locataire.stripe_customer_id:
                customer_id, error = PaiementEnLigneService.creer_client_stripe(agence_id, locataire.id)
                if error:
                    return False, error
            else:
                customer_id = locataire.stripe_customer_id
            
            # Récupérer la devise depuis les paramètres
            devise = ParametreService.get_valeur_parametre(
                agence_id,
                'devise',
                'EUR'
            )
            
            # Créer un produit pour l'abonnement
            product = stripe.Product.create(
                name=f"Loyer mensuel - {contrat.reference}",
                description=f"Paiement automatique du loyer pour le contrat {contrat.reference}"
            )
            
            # Créer un prix pour l'abonnement
            price = stripe.Price.create(
                product=product.id,
                unit_amount=int(contrat.loyer * 100),  # Stripe utilise les centimes
                currency=devise.lower(),
                recurring={
                    'interval': 'month',
                    'interval_count': 1
                }
            )
            
            # Créer l'abonnement
            subscription = stripe.Subscription.create(
                customer=customer_id,
                items=[{
                    'price': price.id,
                }],
                billing_cycle_anchor=PaiementEnLigneService._calculer_prochaine_date_prelevement(jour_prelevement),
                metadata={
                    'contrat_id': contrat.id,
                    'agence_id': agence_id,
                    'locataire_id': locataire.id
                }
            )
            
            # Enregistrer l'ID de l'abonnement dans le contrat
            contrat.stripe_subscription_id = subscription.id
            db.session.commit()
            
            return True, None
            
        except stripe.error.StripeError as e:
            db.session.rollback()
            logger.error(f"Erreur Stripe lors de la configuration du paiement récurrent: {str(e)}")
            return False, f"Erreur Stripe: {str(e)}"
        except Exception as e:
            db.session.rollback()
            logger.error(f"Erreur lors de la configuration du paiement récurrent: {str(e)}")
            return False, f"Erreur lors de la configuration du paiement récurrent: {str(e)}"
    
    @staticmethod
    def _calculer_prochaine_date_prelevement(jour_prelevement):
        """Calcule la prochaine date de prélèvement"""
        import time
        from datetime import datetime, timedelta
        
        # Jour de prélèvement doit être entre 1 et 28
        jour = max(1, min(28, jour_prelevement))
        
        # Date actuelle
        now = datetime.utcnow()
        
        # Si nous sommes après le jour de prélèvement du mois en cours,
        # la prochaine date sera le mois prochain
        if now.day > jour:
            if now.month == 12:
                next_date = datetime(now.year + 1, 1, jour)
            else:
                next_date = datetime(now.year, now.month + 1, jour)
        else:
            # Sinon, ce sera ce mois-ci
            next_date = datetime(now.year, now.month, jour)
        
        # Convertir en timestamp Unix pour Stripe
        return int(time.mktime(next_date.timetuple()))
    
    @staticmethod
    def annuler_paiement_recurrent(agence_id, contrat_id):
        """Annule un paiement récurrent pour un contrat"""
        try:
            # Initialiser Stripe
            success, error = PaiementEnLigneService.initialiser_stripe(agence_id)
            if not success:
                return False, error
            
            # Récupérer les informations du contrat
            contrat = Contrat.query.filter_by(id=contrat_id, agence_id=agence_id).first()
            if not contrat:
                return False, "Contrat non trouvé"
            
            # Vérifier que le contrat a un ID d'abonnement Stripe
            if not contrat.stripe_subscription_id:
                return False, "Aucun paiement récurrent configuré pour ce contrat"
            
            # Annuler l'abonnement
            subscription = stripe.Subscription.delete(contrat.stripe_subscription_id)
            
            # Mettre à jour le contrat
            contrat.stripe_subscription_id = None
            db.session.commit()
            
            return True, None
            
        except stripe.error.StripeError as e:
            db.session.rollback()
            logger.error(f"Erreur Stripe lors de l'annulation du paiement récurrent: {str(e)}")
            return False, f"Erreur Stripe: {str(e)}"
        except Exception as e:
            db.session.rollback()
            logger.error(f"Erreur lors de l'annulation du paiement récurrent: {str(e)}")
            return False, f"Erreur lors de l'annulation du paiement récurrent: {str(e)}"
    
    @staticmethod
    def generer_lien_paiement(agence_id, contrat_id, montant, description):
        """Génère un lien de paiement pour un contrat"""
        try:
            # Initialiser Stripe
            success, error = PaiementEnLigneService.initialiser_stripe(agence_id)
            if not success:
                return None, error
            
            # Récupérer les informations du contrat
            contrat = Contrat.query.filter_by(id=contrat_id, agence_id=agence_id).first()
            if not contrat:
                return None, "Contrat non trouvé"
            
            # Récupérer le locataire
            locataire = Locataire.query.filter_by(id=contrat.locataire_id, agence_id=agence_id).first()
            if not locataire:
                return None, "Locataire non trouvé"
            
            # Créer ou récupérer le client Stripe
            customer_id, error = PaiementEnLigneService.creer_client_stripe(agence_id, locataire.id)
            if error:
                return None, error
            
            # Récupérer la devise depuis les paramètres
            devise = ParametreService.get_valeur_parametre(
                agence_id,
                'devise',
                'EUR'
            )
            
            # Récupérer l'URL de base de l'application
            url_base = ParametreService.get_valeur_parametre(
                agence_id,
                'url_application',
                'http://localhost:3000'
            )
            
            # URLs de redirection
            success_url = f"{url_base}/paiements/success?session_id={{CHECKOUT_SESSION_ID}}"
            cancel_url = f"{url_base}/paiements/cancel?session_id={{CHECKOUT_SESSION_ID}}"
            
            # Créer la session de paiement
            session, error = PaiementEnLigneService.creer_session_paiement(
                agence_id,
                contrat_id,
                montant,
                description,
                success_url,
                cancel_url
            )
            
            if error:
                return None, error
            
            return session.url, None
            
        except Exception as e:
            logger.error(f"Erreur lors de la génération du lien de paiement: {str(e)}")
            return None, f"Erreur lors de la génération du lien de paiement: {str(e)}"