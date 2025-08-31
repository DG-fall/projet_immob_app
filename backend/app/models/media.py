from app import db
from datetime import datetime
import os

class Media(db.Model):
    __tablename__ = 'medias'
    
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(255), nullable=False)
    type_media = db.Column(db.String(50), nullable=False)  # image, video, document, etc.
    chemin_fichier = db.Column(db.String(255), nullable=False)
    url = db.Column(db.String(255), nullable=True)
    taille = db.Column(db.Integer, nullable=True)  # Taille en octets
    format = db.Column(db.String(20), nullable=True)  # jpg, png, mp4, pdf, etc.
    description = db.Column(db.Text, nullable=True)
    date_creation = db.Column(db.DateTime, default=datetime.utcnow)
    date_modification = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Clés étrangères
    agence_id = db.Column(db.Integer, db.ForeignKey('agences.id'), nullable=False)
    bien_id = db.Column(db.Integer, db.ForeignKey('biens.id'), nullable=True)
    bailleur_id = db.Column(db.Integer, db.ForeignKey('bailleurs.id'), nullable=True)
    locataire_id = db.Column(db.Integer, db.ForeignKey('locataires.id'), nullable=True)
    contrat_id = db.Column(db.Integer, db.ForeignKey('contrats.id'), nullable=True)
    
    # Relations
    agence = db.relationship('Agence', backref=db.backref('medias', lazy=True))
    bien = db.relationship('Bien', backref=db.backref('medias', lazy=True))
    bailleur = db.relationship('Bailleur', backref=db.backref('medias', lazy=True))
    locataire = db.relationship('Locataire', backref=db.backref('medias', lazy=True))
    contrat = db.relationship('Contrat', backref=db.backref('medias', lazy=True))
    
    def __repr__(self):
        return f'<Media {self.id}: {self.nom} ({self.type_media})>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'nom': self.nom,
            'type_media': self.type_media,
            'chemin_fichier': self.chemin_fichier,
            'url': self.url,
            'taille': self.taille,
            'format': self.format,
            'description': self.description,
            'date_creation': self.date_creation.isoformat() if self.date_creation else None,
            'date_modification': self.date_modification.isoformat() if self.date_modification else None,
            'agence_id': self.agence_id,
            'bien_id': self.bien_id,
            'bailleur_id': self.bailleur_id,
            'locataire_id': self.locataire_id,
            'contrat_id': self.contrat_id
        }
    
    @property
    def extension(self):
        """Retourne l'extension du fichier"""
        return os.path.splitext(self.chemin_fichier)[1].lower() if self.chemin_fichier else None
    
    @property
    def est_image(self):
        """Vérifie si le média est une image"""
        return self.type_media == 'image' or (self.format and self.format.lower() in ['jpg', 'jpeg', 'png', 'gif', 'bmp', 'webp'])
    
    @property
    def est_video(self):
        """Vérifie si le média est une vidéo"""
        return self.type_media == 'video' or (self.format and self.format.lower() in ['mp4', 'avi', 'mov', 'wmv', 'flv', 'webm'])
    
    @property
    def est_document(self):
        """Vérifie si le média est un document"""
        return self.type_media == 'document' or (self.format and self.format.lower() in ['pdf', 'doc', 'docx', 'xls', 'xlsx', 'ppt', 'pptx', 'txt'])