from datetime import datetime
from app import db

class Agence(db.Model):
    """Modèle représentant une agence immobilière dans le système.
    Cette entité est la racine du modèle multi-tenant.
    """
    __tablename__ = 'agences'

    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(255), nullable=False)
    adresse = db.Column(db.Text)
    telephone = db.Column(db.String(20))
    email = db.Column(db.String(255))
    taux_gerance_defaut = db.Column(db.Numeric(5, 2), default=10.00)
    date_creation = db.Column(db.DateTime, default=datetime.utcnow)
    statut = db.Column(db.String(20), default='ACTIF')
    logo_url = db.Column(db.String(500))
    siret = db.Column(db.String(14))
    code_postal = db.Column(db.String(10))
    ville = db.Column(db.String(100))
    pays = db.Column(db.String(100), default='Sénégal')

    # Relations
    bailleurs = db.relationship('Bailleur', backref='agence', lazy=True, cascade='all, delete-orphan')
    biens = db.relationship('Bien', backref='agence', lazy=True, cascade='all, delete-orphan')
    locataires = db.relationship('Locataire', backref='agence', lazy=True, cascade='all, delete-orphan')
    contrats = db.relationship('Contrat', backref='agence', lazy=True, cascade='all, delete-orphan')
    paiements = db.relationship('Paiement', backref='agence', lazy=True, cascade='all, delete-orphan')
    depenses = db.relationship('Depense', backref='agence', lazy=True, cascade='all, delete-orphan')
    reversements = db.relationship('Reversement', backref='agence', lazy=True, cascade='all, delete-orphan')
    users = db.relationship('User', backref='agence', lazy=True, cascade='all, delete-orphan')

    def __repr__(self):
        return f'<Agence {self.nom}>'

    def to_dict(self):
        """Convertit l'objet en dictionnaire pour l'API"""
        return {
            'id': self.id,
            'nom': self.nom,
            'adresse': self.adresse,
            'telephone': self.telephone,
            'email': self.email,
            'taux_gerance_defaut': float(self.taux_gerance_defaut) if self.taux_gerance_defaut else None,
            'date_creation': self.date_creation.isoformat() if self.date_creation else None,
            'statut': self.statut,
            'logo_url': self.logo_url,
            'siret': self.siret,
            'code_postal': self.code_postal,
            'ville': self.ville,
            'pays': self.pays
        }