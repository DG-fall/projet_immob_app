from app import db
from datetime import datetime

class ModeleDocument(db.Model):
    __tablename__ = 'modeles_documents'
    
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=True)
    type_document = db.Column(db.String(50), nullable=False)  # contrat, quittance, etc.
    contenu = db.Column(db.Text, nullable=False)  # Contenu HTML ou texte du modèle
    variables = db.Column(db.Text, nullable=True)  # Variables disponibles au format JSON
    date_creation = db.Column(db.DateTime, default=datetime.utcnow)
    date_modification = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Clé étrangère
    agence_id = db.Column(db.Integer, db.ForeignKey('agences.id'), nullable=False)
    createur_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    # Relations
    agence = db.relationship('Agence', backref=db.backref('modeles_documents', lazy=True))
    createur = db.relationship('User', backref=db.backref('modeles_documents_crees', lazy=True))
    
    def __repr__(self):
        return f'<ModeleDocument {self.id}: {self.nom} ({self.type_document})>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'nom': self.nom,
            'description': self.description,
            'type_document': self.type_document,
            'contenu': self.contenu,
            'variables': self.variables,
            'date_creation': self.date_creation.isoformat() if self.date_creation else None,
            'date_modification': self.date_modification.isoformat() if self.date_modification else None,
            'agence_id': self.agence_id,
            'createur_id': self.createur_id
        }