from datetime import datetime
from app import db

class Depense(db.Model):
    """Modèle représentant une dépense liée à un bien immobilier.
    Ces dépenses sont généralement imputées au bailleur.
    """
    __tablename__ = 'depenses'

    id = db.Column(db.Integer, primary_key=True)
    agence_id = db.Column(db.Integer, db.ForeignKey('agences.id'), nullable=False)
    bien_id = db.Column(db.Integer, db.ForeignKey('biens.id'), nullable=False)
    montant = db.Column(db.Numeric(10, 2), nullable=False)
    date_depense = db.Column(db.Date, nullable=False)
    type_depense = db.Column(db.String(50), nullable=False)  # REPARATION, ENTRETIEN, ELECTRICITE, PLOMBERIE, VIDANGE, AUTRE
    description = db.Column(db.Text, nullable=False)
    fournisseur = db.Column(db.String(255))
    numero_facture = db.Column(db.String(100))
    statut = db.Column(db.String(20), default='VALIDEE')  # VALIDEE, EN_ATTENTE, ANNULEE
    date_creation = db.Column(db.DateTime, default=datetime.utcnow)
    justificatif_url = db.Column(db.String(500))
    imputable_bailleur = db.Column(db.Boolean, default=True)

    def __repr__(self):
        return f'<Depense {self.id} - {self.montant} - {self.type_depense}>'

    def to_dict(self):
        """Convertit l'objet en dictionnaire pour l'API"""
        return {
            'id': self.id,
            'agence_id': self.agence_id,
            'bien_id': self.bien_id,
            'montant': float(self.montant) if self.montant else None,
            'date_depense': self.date_depense.isoformat() if self.date_depense else None,
            'type_depense': self.type_depense,
            'description': self.description,
            'fournisseur': self.fournisseur,
            'numero_facture': self.numero_facture,
            'statut': self.statut,
            'date_creation': self.date_creation.isoformat() if self.date_creation else None,
            'justificatif_url': self.justificatif_url,
            'imputable_bailleur': self.imputable_bailleur
        }