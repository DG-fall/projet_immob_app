from app import db
from datetime import datetime

class Notification(db.Model):
    __tablename__ = 'notifications'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    agence_id = db.Column(db.Integer, db.ForeignKey('agences.id'), nullable=False)
    titre = db.Column(db.String(100), nullable=False)
    message = db.Column(db.Text, nullable=False)
    type_notification = db.Column(db.String(50), default='info')
    lien = db.Column(db.String(255))
    lue = db.Column(db.Boolean, default=False)
    date_creation = db.Column(db.DateTime, default=datetime.utcnow)
    date_lecture = db.Column(db.DateTime)
    
    # Relations
    user = db.relationship('User', backref=db.backref('notifications', lazy=True))
    agence = db.relationship('Agence', backref=db.backref('notifications', lazy=True))
    
    def __repr__(self):
        return f'<Notification {self.id}: {self.titre}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'agence_id': self.agence_id,
            'titre': self.titre,
            'message': self.message,
            'type_notification': self.type_notification,
            'lien': self.lien,
            'lue': self.lue,
            'date_creation': self.date_creation.isoformat() if self.date_creation else None,
            'date_lecture': self.date_lecture.isoformat() if self.date_lecture else None
        }