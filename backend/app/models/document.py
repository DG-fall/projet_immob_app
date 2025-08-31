from app import db
from datetime import datetime

class Document(db.Model):
    __tablename__ = 'documents'
    
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(255), nullable=False)
    type_document = db.Column(db.String(50), nullable=False)  # contrat, quittance, etat_lieux, etc.
    chemin_fichier = db.Column(db.String(255), nullable=False)
    date_creation = db.Column(db.DateTime, default=datetime.utcnow)
    taille = db.Column(db.Integer)  # Taille en octets
    format = db.Column(db.String(10))  # pdf, docx, etc.
    
    # Clés étrangères
    agence_id = db.Column(db.Integer, db.ForeignKey('agences.id'), nullable=False)
    bien_id = db.Column(db.Integer, db.ForeignKey('biens.id'), nullable=True)
    bailleur_id = db.Column(db.Integer, db.ForeignKey('bailleurs.id'), nullable=True)
    locataire_id = db.Column(db.Integer, db.ForeignKey('locataires.id'), nullable=True)
    contrat_id = db.Column(db.Integer, db.ForeignKey('contrats.id'), nullable=True)
    
    # Relations
    agence = db.relationship('Agence', backref=db.backref('documents', lazy=True))
    bien = db.relationship('Bien', backref=db.backref('documents', lazy=True))
    bailleur = db.relationship('Bailleur', backref=db.backref('documents', lazy=True))
    locataire = db.relationship('Locataire', backref=db.backref('documents', lazy=True))
    contrat = db.relationship('Contrat', backref=db.backref('documents', lazy=True))
    
    def __repr__(self):
        return f'<Document {self.id}: {self.nom} ({self.type_document})>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'nom': self.nom,
            'type_document': self.type_document,
            'chemin_fichier': self.chemin_fichier,
            'date_creation': self.date_creation.isoformat() if self.date_creation else None,
            'taille': self.taille,
            'format': self.format,
            'agence_id': self.agence_id,
            'bien_id': self.bien_id,
            'bailleur_id': self.bailleur_id,
            'locataire_id': self.locataire_id,
            'contrat_id': self.contrat_id
        }