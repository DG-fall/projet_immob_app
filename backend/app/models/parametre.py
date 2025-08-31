from app import db
from datetime import datetime

class Parametre(db.Model):
    __tablename__ = 'parametres'
    
    id = db.Column(db.Integer, primary_key=True)
    cle = db.Column(db.String(100), nullable=False)
    valeur = db.Column(db.Text, nullable=True)
    description = db.Column(db.Text, nullable=True)
    date_creation = db.Column(db.DateTime, default=datetime.utcnow)
    date_modification = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Clé étrangère
    agence_id = db.Column(db.Integer, db.ForeignKey('agences.id'), nullable=False)
    
    # Relation
    agence = db.relationship('Agence', backref=db.backref('parametres', lazy=True))
    
    def __repr__(self):
        return f'<Parametre {self.id}: {self.cle}={self.valeur}'
    
    def to_dict(self):
        return {
            'id': self.id,
            'cle': self.cle,
            'valeur': self.valeur,
            'description': self.description,
            'date_creation': self.date_creation.isoformat() if self.date_creation else None,
            'date_modification': self.date_modification.isoformat() if self.date_modification else None,
            'agence_id': self.agence_id
        }