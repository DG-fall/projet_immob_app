from app import db
from datetime import datetime
import json

class Webhook(db.Model):
    __tablename__ = 'webhooks'
    
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100), nullable=False)
    url = db.Column(db.String(255), nullable=False)
    secret = db.Column(db.String(100), nullable=True)  # Clé secrète pour signer les requêtes
    evenements = db.Column(db.Text, nullable=False)  # JSON avec la liste des événements à notifier
    headers = db.Column(db.Text, nullable=True)  # JSON avec les headers personnalisés
    format_payload = db.Column(db.String(20), default='json')  # json, form, xml
    actif = db.Column(db.Boolean, default=True)
    date_creation = db.Column(db.DateTime, default=datetime.utcnow)
    date_modification = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Clé étrangère
    agence_id = db.Column(db.Integer, db.ForeignKey('agences.id'), nullable=False)
    
    # Relations
    agence = db.relationship('Agence', backref=db.backref('webhooks', lazy=True))
    logs = db.relationship('WebhookLog', backref='webhook', lazy=True, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Webhook {self.id}: {self.nom} ({self.url})>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'nom': self.nom,
            'url': self.url,
            'secret': self.secret,
            'evenements': json.loads(self.evenements) if isinstance(self.evenements, str) else self.evenements,
            'headers': json.loads(self.headers) if isinstance(self.headers, str) else self.headers,
            'format_payload': self.format_payload,
            'actif': self.actif,
            'date_creation': self.date_creation.isoformat() if self.date_creation else None,
            'date_modification': self.date_modification.isoformat() if self.date_modification else None,
            'agence_id': self.agence_id
        }

class WebhookLog(db.Model):
    __tablename__ = 'webhook_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    evenement = db.Column(db.String(100), nullable=False)
    payload = db.Column(db.Text, nullable=False)  # JSON avec les données envoyées
    reponse = db.Column(db.Text, nullable=True)  # Réponse du serveur distant
    code_http = db.Column(db.Integer, nullable=True)  # Code HTTP de la réponse
    statut = db.Column(db.String(20), nullable=False)  # success, error, pending
    erreur = db.Column(db.Text, nullable=True)  # Message d'erreur en cas d'échec
    tentatives = db.Column(db.Integer, default=1)  # Nombre de tentatives d'envoi
    date_envoi = db.Column(db.DateTime, default=datetime.utcnow)
    date_derniere_tentative = db.Column(db.DateTime, nullable=True)
    
    # Clé étrangère
    webhook_id = db.Column(db.Integer, db.ForeignKey('webhooks.id'), nullable=False)
    
    def __repr__(self):
        return f'<WebhookLog {self.id}: {self.evenement} ({self.statut})>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'evenement': self.evenement,
            'payload': json.loads(self.payload) if isinstance(self.payload, str) else self.payload,
            'reponse': self.reponse,
            'code_http': self.code_http,
            'statut': self.statut,
            'erreur': self.erreur,
            'tentatives': self.tentatives,
            'date_envoi': self.date_envoi.isoformat() if self.date_envoi else None,
            'date_derniere_tentative': self.date_derniere_tentative.isoformat() if self.date_derniere_tentative else None,
            'webhook_id': self.webhook_id
        }