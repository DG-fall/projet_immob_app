from app import db
from datetime import datetime

class NotificationPush(db.Model):
    __tablename__ = 'notification_push'
    
    id = db.Column(db.Integer, primary_key=True)
    token = db.Column(db.String(255), nullable=False)
    type_utilisateur = db.Column(db.String(50), nullable=False)  # 'utilisateur', 'locataire', 'bailleur'
    utilisateur_id = db.Column(db.Integer, nullable=False)
    agence_id = db.Column(db.Integer, db.ForeignKey('agences.id'), nullable=False)
    date_creation = db.Column(db.DateTime, default=datetime.utcnow)
    derniere_utilisation = db.Column(db.DateTime)
    actif = db.Column(db.Boolean, default=True)
    
    # Relation
    agence = db.relationship('Agence', backref=db.backref('notification_push_tokens', lazy=True))
    
    def __repr__(self):
        return f'<NotificationPush {self.id}: {self.type_utilisateur} {self.utilisateur_id}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'token': self.token,
            'type_utilisateur': self.type_utilisateur,
            'utilisateur_id': self.utilisateur_id,
            'agence_id': self.agence_id,
            'date_creation': self.date_creation.isoformat() if self.date_creation else None,
            'derniere_utilisation': self.derniere_utilisation.isoformat() if self.derniere_utilisation else None,
            'actif': self.actif
        }