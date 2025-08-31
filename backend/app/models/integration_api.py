from app import db
from datetime import datetime

class IntegrationAPI(db.Model):
    __tablename__ = 'integrations_api'
    
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=True)
    type_integration = db.Column(db.String(50), nullable=False)  # immobilier, bancaire, etc.
    url_base = db.Column(db.String(255), nullable=False)
    methode_auth = db.Column(db.String(50), nullable=False)  # api_key, oauth2, basic_auth, etc.
    parametres_auth = db.Column(db.Text, nullable=True)  # JSON avec les paramètres d'authentification
    headers = db.Column(db.Text, nullable=True)  # JSON avec les headers par défaut
    actif = db.Column(db.Boolean, default=True)
    date_creation = db.Column(db.DateTime, default=datetime.utcnow)
    date_modification = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Clé étrangère
    agence_id = db.Column(db.Integer, db.ForeignKey('agences.id'), nullable=False)
    
    # Relations
    agence = db.relationship('Agence', backref=db.backref('integrations_api', lazy=True))
    
    def __repr__(self):
        return f'<IntegrationAPI {self.id}: {self.nom} ({self.type_integration})>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'nom': self.nom,
            'description': self.description,
            'type_integration': self.type_integration,
            'url_base': self.url_base,
            'methode_auth': self.methode_auth,
            'parametres_auth': self.parametres_auth,
            'headers': self.headers,
            'actif': self.actif,
            'date_creation': self.date_creation.isoformat() if self.date_creation else None,
            'date_modification': self.date_modification.isoformat() if self.date_modification else None,
            'agence_id': self.agence_id
        }