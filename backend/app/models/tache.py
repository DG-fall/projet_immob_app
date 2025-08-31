from app import db
from datetime import datetime

class Tache(db.Model):
    __tablename__ = 'taches'
    
    id = db.Column(db.Integer, primary_key=True)
    titre = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    priorite = db.Column(db.String(20), default='normale')  # basse, normale, haute, urgente
    statut = db.Column(db.String(20), default='a_faire')  # a_faire, en_cours, terminee, annulee
    date_creation = db.Column(db.DateTime, default=datetime.utcnow)
    date_echeance = db.Column(db.DateTime, nullable=True)
    date_completion = db.Column(db.DateTime, nullable=True)
    
    # Clés étrangères
    agence_id = db.Column(db.Integer, db.ForeignKey('agences.id'), nullable=False)
    createur_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    assignee_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    bien_id = db.Column(db.Integer, db.ForeignKey('biens.id'), nullable=True)
    bailleur_id = db.Column(db.Integer, db.ForeignKey('bailleurs.id'), nullable=True)
    locataire_id = db.Column(db.Integer, db.ForeignKey('locataires.id'), nullable=True)
    contrat_id = db.Column(db.Integer, db.ForeignKey('contrats.id'), nullable=True)
    
    # Relations
    agence = db.relationship('Agence', backref=db.backref('taches', lazy=True))
    createur = db.relationship('User', foreign_keys=[createur_id], backref=db.backref('taches_creees', lazy=True))
    assignee = db.relationship('User', foreign_keys=[assignee_id], backref=db.backref('taches_assignees', lazy=True))
    bien = db.relationship('Bien', backref=db.backref('taches', lazy=True))
    bailleur = db.relationship('Bailleur', backref=db.backref('taches', lazy=True))
    locataire = db.relationship('Locataire', backref=db.backref('taches', lazy=True))
    contrat = db.relationship('Contrat', backref=db.backref('taches', lazy=True))
    
    def __repr__(self):
        return f'<Tache {self.id}: {self.titre} ({self.statut})>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'titre': self.titre,
            'description': self.description,
            'priorite': self.priorite,
            'statut': self.statut,
            'date_creation': self.date_creation.isoformat() if self.date_creation else None,
            'date_echeance': self.date_echeance.isoformat() if self.date_echeance else None,
            'date_completion': self.date_completion.isoformat() if self.date_completion else None,
            'agence_id': self.agence_id,
            'createur_id': self.createur_id,
            'assignee_id': self.assignee_id,
            'bien_id': self.bien_id,
            'bailleur_id': self.bailleur_id,
            'locataire_id': self.locataire_id,
            'contrat_id': self.contrat_id,
            'createur': self.createur.to_dict() if self.createur else None,
            'assignee': self.assignee.to_dict() if self.assignee else None
        }