from datetime import datetime
from app import db

class Locataire(db.Model):
    """Modèle représentant un locataire.
    Chaque locataire est rattaché à une agence spécifique.
    """
    __tablename__ = 'locataires'

    id = db.Column(db.Integer, primary_key=True)
    agence_id = db.Column(db.Integer, db.ForeignKey('agences.id'), nullable=False)
    nom = db.Column(db.String(255), nullable=False)
    prenom = db.Column(db.String(255))
    telephone = db.Column(db.String(20))
    email = db.Column(db.String(255))
    adresse_precedente = db.Column(db.Text)
    profession = db.Column(db.String(255))
    employeur = db.Column(db.String(255))
    salaire = db.Column(db.Numeric(10, 2))
    date_naissance = db.Column(db.Date)
    lieu_naissance = db.Column(db.String(255))
    numero_cni = db.Column(db.String(20))
    date_creation = db.Column(db.DateTime, default=datetime.utcnow)
    statut = db.Column(db.String(20), default='ACTIF')  # ACTIF, INACTIF, ARCHIVE
    notes = db.Column(db.Text)
    contact_urgence_nom = db.Column(db.String(255))
    contact_urgence_telephone = db.Column(db.String(20))

    # Relations
    contrats = db.relationship('Contrat', backref='locataire', lazy=True, cascade='all, delete-orphan')

    def __repr__(self):
        return f'<Locataire {self.nom} {self.prenom or ""}>' 

    def to_dict(self):
        """Convertit l'objet en dictionnaire pour l'API"""
        return {
            'id': self.id,
            'agence_id': self.agence_id,
            'nom': self.nom,
            'prenom': self.prenom,
            'telephone': self.telephone,
            'email': self.email,
            'adresse_precedente': self.adresse_precedente,
            'profession': self.profession,
            'employeur': self.employeur,
            'salaire': float(self.salaire) if self.salaire else None,
            'date_naissance': self.date_naissance.isoformat() if self.date_naissance else None,
            'lieu_naissance': self.lieu_naissance,
            'numero_cni': self.numero_cni,
            'date_creation': self.date_creation.isoformat() if self.date_creation else None,
            'statut': self.statut,
            'notes': self.notes,
            'contact_urgence_nom': self.contact_urgence_nom,
            'contact_urgence_telephone': self.contact_urgence_telephone
        }