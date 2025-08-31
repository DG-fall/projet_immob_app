from datetime import datetime
from app import db

class Penalite(db.Model):
    """Modèle représentant une pénalité ou indemnité appliquée à un contrat.
    Ces pénalités peuvent être liées à des retards de paiement ou des dégradations.
    """
    __tablename__ = 'penalites'

    id = db.Column(db.Integer, primary_key=True)
    agence_id = db.Column(db.Integer, db.ForeignKey('agences.id'), nullable=False)
    contrat_id = db.Column(db.Integer, db.ForeignKey('contrats.id'), nullable=False)
    type_penalite = db.Column(db.String(50), nullable=False)  # RETARD_PAIEMENT, INDEMNITE_OCCUPATION, DEGRADATION
    montant = db.Column(db.Numeric(10, 2), nullable=False)
    date_application = db.Column(db.Date, nullable=False)
    description = db.Column(db.Text)
    statut = db.Column(db.String(20), default='ACTIVE')  # ACTIVE, PAYEE, ANNULEE
    date_creation = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<Penalite {self.id} - {self.type_penalite} - {self.montant}>'

    def to_dict(self):
        """Convertit l'objet en dictionnaire pour l'API"""
        return {
            'id': self.id,
            'agence_id': self.agence_id,
            'contrat_id': self.contrat_id,
            'type_penalite': self.type_penalite,
            'montant': float(self.montant) if self.montant else None,
            'date_application': self.date_application.isoformat() if self.date_application else None,
            'description': self.description,
            'statut': self.statut,
            'date_creation': self.date_creation.isoformat() if self.date_creation else None
        }