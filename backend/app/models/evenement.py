from app import db
from datetime import datetime

class Evenement(db.Model):
    __tablename__ = 'evenements'
    
    id = db.Column(db.Integer, primary_key=True)
    titre = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=True)
    type_evenement = db.Column(db.String(50), nullable=False)  # rendez_vous, visite, echeance, etc.
    date_debut = db.Column(db.DateTime, nullable=False)
    date_fin = db.Column(db.DateTime, nullable=True)
    journee_entiere = db.Column(db.Boolean, default=False)
    lieu = db.Column(db.String(255), nullable=True)
    rappel = db.Column(db.Integer, nullable=True)  # minutes avant l'événement
    statut = db.Column(db.String(20), default='planifie')  # planifie, en_cours, termine, annule
    date_creation = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Clés étrangères
    agence_id = db.Column(db.Integer, db.ForeignKey('agences.id'), nullable=False)
    createur_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    bien_id = db.Column(db.Integer, db.ForeignKey('biens.id'), nullable=True)
    bailleur_id = db.Column(db.Integer, db.ForeignKey('bailleurs.id'), nullable=True)
    locataire_id = db.Column(db.Integer, db.ForeignKey('locataires.id'), nullable=True)
    contrat_id = db.Column(db.Integer, db.ForeignKey('contrats.id'), nullable=True)
    
    # Relations
    agence = db.relationship('Agence', backref=db.backref('evenements', lazy=True))
    createur = db.relationship('User', foreign_keys=[createur_id], backref=db.backref('evenements_crees', lazy=True))
    bien = db.relationship('Bien', backref=db.backref('evenements', lazy=True))
    bailleur = db.relationship('Bailleur', backref=db.backref('evenements', lazy=True))
    locataire = db.relationship('Locataire', backref=db.backref('evenements', lazy=True))
    contrat = db.relationship('Contrat', backref=db.backref('evenements', lazy=True))
    
    # Relation many-to-many avec les participants (users)
    participants = db.relationship('User', secondary='evenement_participants', backref=db.backref('evenements_participes', lazy=True))
    
    def __repr__(self):
        return f'<Evenement {self.id}: {self.titre} ({self.date_debut})>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'titre': self.titre,
            'description': self.description,
            'type_evenement': self.type_evenement,
            'date_debut': self.date_debut.isoformat() if self.date_debut else None,
            'date_fin': self.date_fin.isoformat() if self.date_fin else None,
            'journee_entiere': self.journee_entiere,
            'lieu': self.lieu,
            'rappel': self.rappel,
            'statut': self.statut,
            'date_creation': self.date_creation.isoformat() if self.date_creation else None,
            'agence_id': self.agence_id,
            'createur_id': self.createur_id,
            'bien_id': self.bien_id,
            'bailleur_id': self.bailleur_id,
            'locataire_id': self.locataire_id,
            'contrat_id': self.contrat_id,
            'createur': self.createur.to_dict() if self.createur else None,
            'participants': [p.to_dict() for p in self.participants] if self.participants else []
        }

# Table d'association pour la relation many-to-many entre Evenement et User (participants)
evenement_participants = db.Table('evenement_participants',
    db.Column('evenement_id', db.Integer, db.ForeignKey('evenements.id'), primary_key=True),
    db.Column('user_id', db.Integer, db.ForeignKey('users.id'), primary_key=True)
)