from app import db
from datetime import datetime

class Message(db.Model):
    __tablename__ = 'messages'
    
    id = db.Column(db.Integer, primary_key=True)
    contenu = db.Column(db.Text, nullable=False)
    date_envoi = db.Column(db.DateTime, default=datetime.utcnow)
    lu = db.Column(db.Boolean, default=False)
    date_lecture = db.Column(db.DateTime, nullable=True)
    
    # Clés étrangères
    agence_id = db.Column(db.Integer, db.ForeignKey('agences.id'), nullable=False)
    expediteur_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    destinataire_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    # Relations
    agence = db.relationship('Agence', backref=db.backref('messages', lazy=True))
    expediteur = db.relationship('User', foreign_keys=[expediteur_id], backref=db.backref('messages_envoyes', lazy=True))
    destinataire = db.relationship('User', foreign_keys=[destinataire_id], backref=db.backref('messages_recus', lazy=True))
    
    def __repr__(self):
        return f'<Message {self.id}: {self.expediteur_id} -> {self.destinataire_id}'
    
    def to_dict(self):
        return {
            'id': self.id,
            'contenu': self.contenu,
            'date_envoi': self.date_envoi.isoformat() if self.date_envoi else None,
            'lu': self.lu,
            'date_lecture': self.date_lecture.isoformat() if self.date_lecture else None,
            'agence_id': self.agence_id,
            'expediteur_id': self.expediteur_id,
            'destinataire_id': self.destinataire_id,
            'expediteur': self.expediteur.to_dict() if self.expediteur else None,
            'destinataire': self.destinataire.to_dict() if self.destinataire else None
        }