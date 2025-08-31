from datetime import datetime
from app import db

class Paiement(db.Model):
    """Modèle représentant un paiement de loyer effectué par un locataire.
    Chaque paiement est lié à un contrat spécifique.
    """
    __tablename__ = 'paiements'

    id = db.Column(db.Integer, primary_key=True)
    agence_id = db.Column(db.Integer, db.ForeignKey('agences.id'), nullable=False)
    contrat_id = db.Column(db.Integer, db.ForeignKey('contrats.id'), nullable=False)
    montant = db.Column(db.Numeric(10, 2), nullable=False)
    date_paiement = db.Column(db.Date, nullable=False)
    periode_debut = db.Column(db.Date, nullable=False)
    periode_fin = db.Column(db.Date, nullable=False)
    mode_paiement = db.Column(db.String(30), nullable=False)  # ESPECES, VIREMENT, ORANGE_MONEY, WAVE, CHEQUE
    reference_transaction = db.Column(db.String(100))
    statut = db.Column(db.String(20), default='VALIDE')  # VALIDE, ANNULE, EN_ATTENTE
    date_creation = db.Column(db.DateTime, default=datetime.utcnow)
    notes = db.Column(db.Text)
    quittance_generee = db.Column(db.Boolean, default=False)
    numero_quittance = db.Column(db.String(50))

    def __repr__(self):
        return f'<Paiement {self.id} - {self.montant} - {self.date_paiement}>'

    def to_dict(self):
        """Convertit l'objet en dictionnaire pour l'API"""
        return {
            'id': self.id,
            'agence_id': self.agence_id,
            'contrat_id': self.contrat_id,
            'montant': float(self.montant) if self.montant else None,
            'date_paiement': self.date_paiement.isoformat() if self.date_paiement else None,
            'periode_debut': self.periode_debut.isoformat() if self.periode_debut else None,
            'periode_fin': self.periode_fin.isoformat() if self.periode_fin else None,
            'mode_paiement': self.mode_paiement,
            'reference_transaction': self.reference_transaction,
            'statut': self.statut,
            'date_creation': self.date_creation.isoformat() if self.date_creation else None,
            'notes': self.notes,
            'quittance_generee': self.quittance_generee,
            'numero_quittance': self.numero_quittance
        }