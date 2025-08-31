from datetime import datetime
from app import db

class Bailleur(db.Model):
    """Modèle représentant un propriétaire de biens immobiliers.
    Chaque bailleur est rattaché à une agence spécifique.
    """
    __tablename__ = 'bailleurs'

    id = db.Column(db.Integer, primary_key=True)
    agence_id = db.Column(db.Integer, db.ForeignKey('agences.id'), nullable=False)
    nom = db.Column(db.String(255), nullable=False)
    prenom = db.Column(db.String(255))
    telephone = db.Column(db.String(20))
    email = db.Column(db.String(255))
    adresse = db.Column(db.Text)
    date_naissance = db.Column(db.Date)
    profession = db.Column(db.String(255))
    taux_gerance = db.Column(db.Numeric(5, 2), nullable=False)
    iban = db.Column(db.String(34))
    banque = db.Column(db.String(255))
    date_creation = db.Column(db.DateTime, default=datetime.utcnow)
    statut = db.Column(db.String(20), default='ACTIF')
    notes = db.Column(db.Text)
    type_personne = db.Column(db.String(20), default='PHYSIQUE')  # PHYSIQUE ou MORALE

    # Relations
    biens = db.relationship('Bien', backref='bailleur', lazy=True, cascade='all, delete-orphan')
    reversements = db.relationship('Reversement', backref='bailleur', lazy=True, cascade='all, delete-orphan')
    prets = db.relationship('PretBailleur', backref='bailleur', lazy=True, cascade='all, delete-orphan')

    def __repr__(self):
        return f'<Bailleur {self.nom} {self.prenom or ""}>' 

    def to_dict(self):
        """Convertit l'objet en dictionnaire pour l'API"""
        return {
            'id': self.id,
            'agence_id': self.agence_id,
            'nom': self.nom,
            'prenom': self.prenom,
            'telephone': self.telephone,
            'email': self.email,
            'adresse': self.adresse,
            'date_naissance': self.date_naissance.isoformat() if self.date_naissance else None,
            'profession': self.profession,
            'taux_gerance': float(self.taux_gerance) if self.taux_gerance else None,
            'iban': self.iban,
            'banque': self.banque,
            'date_creation': self.date_creation.isoformat() if self.date_creation else None,
            'statut': self.statut,
            'notes': self.notes,
            'type_personne': self.type_personne
        }