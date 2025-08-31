from datetime import datetime
from app import db

class Contrat(db.Model):
    """Modèle représentant un contrat de location.
    Chaque contrat lie un bien immobilier à un locataire.
    """
    __tablename__ = 'contrats'

    id = db.Column(db.Integer, primary_key=True)
    agence_id = db.Column(db.Integer, db.ForeignKey('agences.id'), nullable=False)
    bien_id = db.Column(db.Integer, db.ForeignKey('biens.id'), nullable=False)
    locataire_id = db.Column(db.Integer, db.ForeignKey('locataires.id'), nullable=False)
    numero_contrat = db.Column(db.String(50), nullable=False, unique=True)
    date_debut = db.Column(db.Date, nullable=False)
    date_fin = db.Column(db.Date)
    loyer_mensuel = db.Column(db.Numeric(10, 2), nullable=False)
    charges_mensuelles = db.Column(db.Numeric(10, 2), default=0)
    caution_versee = db.Column(db.Numeric(10, 2))
    date_signature = db.Column(db.Date)
    type_contrat = db.Column(db.String(30), default='HABITATION')  # HABITATION, COMMERCIAL, MIXTE
    duree_mois = db.Column(db.Integer)
    statut = db.Column(db.String(20), default='ACTIF')  # ACTIF, RESILIE, EXPIRE
    conditions_particulieres = db.Column(db.Text)
    date_creation = db.Column(db.DateTime, default=datetime.utcnow)

    # Relations
    paiements = db.relationship('Paiement', backref='contrat', lazy=True, cascade='all, delete-orphan')
    etats_lieux = db.relationship('EtatLieux', backref='contrat', lazy=True, cascade='all, delete-orphan')
    penalites = db.relationship('Penalite', backref='contrat', lazy=True, cascade='all, delete-orphan')

    __table_args__ = (
        db.UniqueConstraint('agence_id', 'numero_contrat', name='uk_contrat_numero_agence'),
        db.UniqueConstraint('bien_id', 'date_debut', name='uk_bien_date_debut'),
    )

    def __repr__(self):
        return f'<Contrat {self.numero_contrat}>'

    def to_dict(self):
        """Convertit l'objet en dictionnaire pour l'API"""
        return {
            'id': self.id,
            'agence_id': self.agence_id,
            'bien_id': self.bien_id,
            'locataire_id': self.locataire_id,
            'numero_contrat': self.numero_contrat,
            'date_debut': self.date_debut.isoformat() if self.date_debut else None,
            'date_fin': self.date_fin.isoformat() if self.date_fin else None,
            'loyer_mensuel': float(self.loyer_mensuel) if self.loyer_mensuel else None,
            'charges_mensuelles': float(self.charges_mensuelles) if self.charges_mensuelles else None,
            'caution_versee': float(self.caution_versee) if self.caution_versee else None,
            'date_signature': self.date_signature.isoformat() if self.date_signature else None,
            'type_contrat': self.type_contrat,
            'duree_mois': self.duree_mois,
            'statut': self.statut,
            'conditions_particulieres': self.conditions_particulieres,
            'date_creation': self.date_creation.isoformat() if self.date_creation else None
        }