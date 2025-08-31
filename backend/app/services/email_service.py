import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.application import MIMEApplication
import os
from app.models import Parametre, Agence
from app import db
import logging

class EmailService:
    def __init__(self, agence_id=None):
        self.agence_id = agence_id
        self.logger = logging.getLogger(__name__)
        # Paramètres par défaut
        self.smtp_server = 'smtp.example.com'
        self.smtp_port = 587
        self.smtp_username = ''
        self.smtp_password = ''
        self.sender_email = 'noreply@example.com'
        self.sender_name = 'Gestion Immobilière'
        
        # Charger les paramètres depuis la base de données si agence_id est fourni
        if agence_id:
            self._load_email_config()
    
    def _load_email_config(self):
        """Charge la configuration email depuis les paramètres de l'agence"""
        try:
            params = db.session.query(Parametre).filter(
                Parametre.agence_id == self.agence_id,
                Parametre.cle.like('email_%')
            ).all()
            
            config = {param.cle: param.valeur for param in params}
            
            self.smtp_server = config.get('email_smtp_server', self.smtp_server)
            self.smtp_port = int(config.get('email_smtp_port', self.smtp_port))
            self.smtp_username = config.get('email_username', self.smtp_username)
            self.smtp_password = config.get('email_password', self.smtp_password)
            self.sender_email = config.get('email_sender', self.sender_email)
            
            # Récupérer le nom de l'agence pour l'utiliser comme nom d'expéditeur
            agence = db.session.query(Agence).filter(Agence.id == self.agence_id).first()
            if agence:
                self.sender_name = agence.nom
        except Exception as e:
            self.logger.error(f"Erreur lors du chargement de la configuration email: {str(e)}")
    
    def send_email(self, to_email, subject, html_content, text_content=None, attachments=None):
        """Envoie un email
        
        Args:
            to_email (str): Adresse email du destinataire
            subject (str): Sujet de l'email
            html_content (str): Contenu HTML de l'email
            text_content (str, optional): Contenu texte de l'email. Si None, une version texte sera générée à partir du HTML.
            attachments (list, optional): Liste de chemins de fichiers à joindre
            
        Returns:
            bool: True si l'email a été envoyé avec succès, False sinon
        """
        try:
            msg = MIMEMultipart('alternative')
            msg['Subject'] = subject
            msg['From'] = f"{self.sender_name} <{self.sender_email}>"
            msg['To'] = to_email
            
            # Ajouter la version texte (obligatoire pour la compatibilité)
            if text_content is None:
                # Simplification: dans un cas réel, il faudrait convertir le HTML en texte
                text_content = "Veuillez consulter la version HTML de cet email."
            
            part1 = MIMEText(text_content, 'plain')
            part2 = MIMEText(html_content, 'html')
            
            msg.attach(part1)
            msg.attach(part2)
            
            # Ajouter les pièces jointes
            if attachments:
                for file_path in attachments:
                    if os.path.exists(file_path):
                        with open(file_path, 'rb') as file:
                            part = MIMEApplication(file.read(), Name=os.path.basename(file_path))
                        part['Content-Disposition'] = f'attachment; filename="{os.path.basename(file_path)}"'
                        msg.attach(part)
            
            # Connexion au serveur SMTP et envoi
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()  # Sécuriser la connexion
                if self.smtp_username and self.smtp_password:
                    server.login(self.smtp_username, self.smtp_password)
                server.send_message(msg)
            
            return True
        except Exception as e:
            self.logger.error(f"Erreur lors de l'envoi de l'email: {str(e)}")
            return False
    
    def send_template_email(self, to_email, template_name, context, subject=None, attachments=None):
        """Envoie un email basé sur un template
        
        Args:
            to_email (str): Adresse email du destinataire
            template_name (str): Nom du template à utiliser
            context (dict): Variables à injecter dans le template
            subject (str, optional): Sujet de l'email. Si None, le sujet sera extrait du template.
            attachments (list, optional): Liste de chemins de fichiers à joindre
            
        Returns:
            bool: True si l'email a été envoyé avec succès, False sinon
        """
        try:
            # Dans une implémentation réelle, on chargerait le template depuis un système de templates
            # comme Jinja2 et on y injecterait les variables du contexte
            # Pour simplifier, on va juste simuler un contenu HTML basique
            
            # Exemple de sujet par défaut basé sur le template
            if subject is None:
                subject_templates = {
                    'welcome': 'Bienvenue sur notre plateforme de gestion immobilière',
                    'password_reset': 'Réinitialisation de votre mot de passe',
                    'payment_reminder': 'Rappel de paiement',
                    'contract_renewal': 'Renouvellement de contrat',
                    # Ajouter d'autres templates au besoin
                }
                subject = subject_templates.get(template_name, 'Notification de gestion immobilière')
            
            # Exemple de contenu HTML basique
            html_content = f"<html><body><h1>{subject}</h1>"
            for key, value in context.items():
                html_content += f"<p><strong>{key}:</strong> {value}</p>"
            html_content += "</body></html>"
            
            # Envoyer l'email
            return self.send_email(to_email, subject, html_content, attachments=attachments)
        except Exception as e:
            self.logger.error(f"Erreur lors de l'envoi de l'email avec template: {str(e)}")
            return False
    
    def send_notification_email(self, user, notification_type, data):
        """Envoie un email de notification à un utilisateur
        
        Args:
            user: L'objet utilisateur (User, Bailleur ou Locataire)
            notification_type (str): Type de notification (paiement, contrat, etc.)
            data (dict): Données spécifiques à la notification
            
        Returns:
            bool: True si l'email a été envoyé avec succès, False sinon
        """
        try:
            # Déterminer l'adresse email du destinataire
            to_email = getattr(user, 'email', None)
            if not to_email:
                self.logger.warning(f"Impossible d'envoyer une notification par email: adresse email manquante")
                return False
            
            # Mapper le type de notification à un template et un sujet
            templates = {
                'paiement_recu': {
                    'template': 'payment_received',
                    'subject': 'Confirmation de paiement reçu'
                },
                'paiement_en_retard': {
                    'template': 'payment_late',
                    'subject': 'Rappel de paiement en retard'
                },
                'contrat_expiration': {
                    'template': 'contract_expiration',
                    'subject': 'Votre contrat arrive à expiration'
                },
                # Ajouter d'autres types de notifications au besoin
            }
            
            template_info = templates.get(notification_type, {
                'template': 'general_notification',
                'subject': 'Notification importante'
            })
            
            # Envoyer l'email avec le template approprié
            return self.send_template_email(
                to_email,
                template_info['template'],
                data,
                subject=template_info['subject']
            )
        except Exception as e:
            self.logger.error(f"Erreur lors de l'envoi de l'email de notification: {str(e)}")
            return False