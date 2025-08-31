from datetime import datetime
from app import db

class PretBailleur(db.Model):
    """Modèle représentant un prêt accordé par un bailleur à l'agence.
    Ces prêts sont remboursés par prélèvement sur les reversements mensuels.
    """
    __tablename__ = 'prets_bailleurs'

    id = db.Column(db.Integer, primary_key=True)
    agence_id = db.Column(db.Integer, db.ForeignKey('agences.id'), nullable=False)
    bailleur_id = db.Column(db.Integer, db.ForeignKey('bailleurs.id'), nullable=False)
    montant_initial = db.Column(db.Numeric(10, 2), nullable=False)
    montant_restant = db.Column(db.Numeric(10, 2), nullable=False)
    date_pret = db.Column(db.Date, nullable=False)
    taux_interet = db.Column(db.Numeric(5, 2), default=0)
    duree_mois = db.Column(db.Integer)
    montant_mensuel = db.Column(db.Numeric(10, 2))
    statut = db.Column(db.String(20), default='ACTIF')  # ACTIF, REMBOURSE, ANNULE
    date_creation = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<PretBailleur {self.id} - {self.montant_initial}>'

    def to_dict(self):
        """Convertit l'objet en dictionnaire pour l'API"""
        return {
            'id': self.id,
            'agence_id': self.agence_id,
            'bailleur_id': self.bailleur_id,
            'montant_initial': float(self.montant_initial) if self.montant_initial else None,
            'montant_restant': float(self.montant_restant) if self.montant_restant else None,
            'date_pret': self.date_pret.isoformat() if self.date_pret else None,
            'taux_interet': float(self.taux_interet) if self.taux_interet else None,
            'duree_mois': self.duree_mois,
            'montant_mensuel': float(self.montant_mensuel) if self.montant_mensuel else None,
            'statut': self.statut,
            'date_creation': self.date_creation.isoformat() if self.date_creation else None
        }