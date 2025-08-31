from datetime import datetime
from app import db

class EtatLieux(db.Model):
    """Modèle représentant un état des lieux d'entrée ou de sortie.
    Chaque état des lieux est lié à un contrat spécifique.
    """
    __tablename__ = 'etats_lieux'

    id = db.Column(db.Integer, primary_key=True)
    agence_id = db.Column(db.Integer, db.ForeignKey('agences.id'), nullable=False)
    contrat_id = db.Column(db.Integer, db.ForeignKey('contrats.id'), nullable=False)
    type_etat = db.Column(db.String(10), nullable=False)  # ENTREE, SORTIE
    date_etat = db.Column(db.Date, nullable=False)
    observations = db.Column(db.Text)
    photos_urls = db.Column(db.Text)  # Stocké comme JSON string pour compatibilité SQLite
    signature_locataire = db.Column(db.Boolean, default=False)
    signature_bailleur = db.Column(db.Boolean, default=False)
    date_creation = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<EtatLieux {self.id} - {self.type_etat} - {self.date_etat}>'

    def to_dict(self):
        """Convertit l'objet en dictionnaire pour l'API"""
        return {
            'id': self.id,
            'agence_id': self.agence_id,
            'contrat_id': self.contrat_id,
            'type_etat': self.type_etat,
            'date_etat': self.date_etat.isoformat() if self.date_etat else None,
            'observations': self.observations,
            'photos_urls': self.photos_urls,
            'signature_locataire': self.signature_locataire,
            'signature_bailleur': self.signature_bailleur,
            'date_creation': self.date_creation.isoformat() if self.date_creation else None
        }