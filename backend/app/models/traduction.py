from app import db
from datetime import datetime

class Traduction(db.Model):
    __tablename__ = 'traductions'
    
    id = db.Column(db.Integer, primary_key=True)
    cle = db.Column(db.String(255), nullable=False)
    langue = db.Column(db.String(10), nullable=False)  # fr, en, es, etc.
    valeur = db.Column(db.Text, nullable=False)
    contexte = db.Column(db.String(100), nullable=True)  # interface, email, notification, etc.
    date_creation = db.Column(db.DateTime, default=datetime.utcnow)
    date_modification = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Clé étrangère
    agence_id = db.Column(db.Integer, db.ForeignKey('agences.id'), nullable=False)
    
    # Relation
    agence = db.relationship('Agence', backref=db.backref('traductions', lazy=True))
    
    __table_args__ = (db.UniqueConstraint('cle', 'langue', 'agence_id', 'contexte', name='uix_traduction_cle_langue_agence_contexte'),)
    
    def __repr__(self):
        return f'<Traduction {self.id}: {self.cle} ({self.langue})>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'cle': self.cle,
            'langue': self.langue,
            'valeur': self.valeur,
            'contexte': self.contexte,
            'date_creation': self.date_creation.isoformat() if self.date_creation else None,
            'date_modification': self.date_modification.isoformat() if self.date_modification else None,
            'agence_id': self.agence_id
        }