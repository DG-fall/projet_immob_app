from datetime import datetime
from app import db

class Reversement(db.Model):
    """Modèle représentant un reversement effectué à un bailleur.
    Chaque reversement consolide les loyers perçus, les frais de gérance et les dépenses.
    """
    __tablename__ = 'reversements'

    id = db.Column(db.Integer, primary_key=True)
    agence_id = db.Column(db.Integer, db.ForeignKey('agences.id'), nullable=False)
    bailleur_id = db.Column(db.Integer, db.ForeignKey('bailleurs.id'), nullable=False)
    periode_debut = db.Column(db.Date, nullable=False)
    periode_fin = db.Column(db.Date, nullable=False)
    montant_loyers = db.Column(db.Numeric(10, 2), nullable=False)
    montant_frais_gerance = db.Column(db.Numeric(10, 2), nullable=False)
    montant_depenses = db.Column(db.Numeric(10, 2), default=0)
    montant_remboursement_pret = db.Column(db.Numeric(10, 2), default=0)
    montant_net = db.Column(db.Numeric(10, 2), nullable=False)
    date_reversement = db.Column(db.Date)
    mode_reversement = db.Column(db.String(30))  # VIREMENT, CHEQUE, ESPECES
    reference_virement = db.Column(db.String(100))
    statut = db.Column(db.String(20), default='CALCULE')  # CALCULE, EFFECTUE, ANNULE
    date_creation = db.Column(db.DateTime, default=datetime.utcnow)
    notes = db.Column(db.Text)

    def __repr__(self):
        return f'<Reversement {self.id} - {self.montant_net} - {self.periode_debut} à {self.periode_fin}>'

    def to_dict(self):
        """Convertit l'objet en dictionnaire pour l'API"""
        return {
            'id': self.id,
            'agence_id': self.agence_id,
            'bailleur_id': self.bailleur_id,
            'periode_debut': self.periode_debut.isoformat() if self.periode_debut else None,
            'periode_fin': self.periode_fin.isoformat() if self.periode_fin else None,
            'montant_loyers': float(self.montant_loyers) if self.montant_loyers else None,
            'montant_frais_gerance': float(self.montant_frais_gerance) if self.montant_frais_gerance else None,
            'montant_depenses': float(self.montant_depenses) if self.montant_depenses else None,
            'montant_remboursement_pret': float(self.montant_remboursement_pret) if self.montant_remboursement_pret else None,
            'montant_net': float(self.montant_net) if self.montant_net else None,
            'date_reversement': self.date_reversement.isoformat() if self.date_reversement else None,
            'mode_reversement': self.mode_reversement,
            'reference_virement': self.reference_virement,
            'statut': self.statut,
            'date_creation': self.date_creation.isoformat() if self.date_creation else None,
            'notes': self.notes
        }