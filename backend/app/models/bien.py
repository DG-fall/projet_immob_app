from datetime import datetime
from app import db

class Bien(db.Model):
    """Modèle représentant un bien immobilier géré par l'agence.
    Chaque bien est rattaché à un bailleur et à une agence.
    """
    __tablename__ = 'biens'

    id = db.Column(db.Integer, primary_key=True)
    agence_id = db.Column(db.Integer, db.ForeignKey('agences.id'), nullable=False)
    bailleur_id = db.Column(db.Integer, db.ForeignKey('bailleurs.id'), nullable=False)
    reference = db.Column(db.String(50), nullable=False, unique=True)
    type_bien = db.Column(db.String(50), nullable=False)  # MAISON, APPARTEMENT, LOCAL_COMMERCIAL, TERRAIN
    adresse = db.Column(db.Text, nullable=False)
    quartier = db.Column(db.String(255))
    ville = db.Column(db.String(100))
    surface = db.Column(db.Numeric(8, 2))
    nb_pieces = db.Column(db.Integer)
    nb_chambres = db.Column(db.Integer)
    nb_salles_bain = db.Column(db.Integer)
    equipements = db.Column(db.Text)
    loyer_base = db.Column(db.Numeric(10, 2), nullable=False)
    charges = db.Column(db.Numeric(10, 2), default=0)
    caution = db.Column(db.Numeric(10, 2))
    statut = db.Column(db.String(20), default='DISPONIBLE')  # DISPONIBLE, OCCUPE, TRAVAUX, INDISPONIBLE
    date_creation = db.Column(db.DateTime, default=datetime.utcnow)
    description = db.Column(db.Text)
    photos_urls = db.Column(db.Text)  # Stocké comme JSON string pour compatibilité SQLite
    # Pour les coordonnées GPS, nous utiliserons deux colonnes séparées pour la latitude et la longitude
    latitude = db.Column(db.Numeric(10, 8))
    longitude = db.Column(db.Numeric(11, 8))

    # Relations
    contrats = db.relationship('Contrat', backref='bien', lazy=True, cascade='all, delete-orphan')
    depenses = db.relationship('Depense', backref='bien', lazy=True, cascade='all, delete-orphan')

    __table_args__ = (
        db.UniqueConstraint('agence_id', 'reference', name='uk_bien_reference_agence'),
    )

    def __repr__(self):
        return f'<Bien {self.reference} - {self.adresse}>'

    def to_dict(self):
        """Convertit l'objet en dictionnaire pour l'API"""
        return {
            'id': self.id,
            'agence_id': self.agence_id,
            'bailleur_id': self.bailleur_id,
            'reference': self.reference,
            'type_bien': self.type_bien,
            'adresse': self.adresse,
            'quartier': self.quartier,
            'ville': self.ville,
            'surface': float(self.surface) if self.surface else None,
            'nb_pieces': self.nb_pieces,
            'nb_chambres': self.nb_chambres,
            'nb_salles_bain': self.nb_salles_bain,
            'equipements': self.equipements,
            'loyer_base': float(self.loyer_base) if self.loyer_base else None,
            'charges': float(self.charges) if self.charges else None,
            'caution': float(self.caution) if self.caution else None,
            'statut': self.statut,
            'date_creation': self.date_creation.isoformat() if self.date_creation else None,
            'description': self.description,
            'photos_urls': self.photos_urls,
            'latitude': float(self.latitude) if self.latitude else None,
            'longitude': float(self.longitude) if self.longitude else None
        }