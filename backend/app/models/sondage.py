from app import db
from datetime import datetime

class Sondage(db.Model):
    __tablename__ = 'sondages'
    
    id = db.Column(db.Integer, primary_key=True)
    titre = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    date_debut = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    date_fin = db.Column(db.DateTime, nullable=True)
    statut = db.Column(db.String(20), nullable=False, default='actif')  # actif, termine, archive
    type_destinataire = db.Column(db.String(20), nullable=False)  # locataire, bailleur, tous
    date_creation = db.Column(db.DateTime, default=datetime.utcnow)
    date_modification = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Clé étrangère
    agence_id = db.Column(db.Integer, db.ForeignKey('agences.id'), nullable=False)
    createur_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    # Relations
    agence = db.relationship('Agence', backref=db.backref('sondages', lazy=True))
    createur = db.relationship('User', backref=db.backref('sondages_crees', lazy=True))
    questions = db.relationship('QuestionSondage', backref='sondage', lazy=True, cascade='all, delete-orphan')
    reponses = db.relationship('ReponseSondage', backref='sondage', lazy=True, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Sondage {self.id}: {self.titre}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'titre': self.titre,
            'description': self.description,
            'date_debut': self.date_debut.isoformat() if self.date_debut else None,
            'date_fin': self.date_fin.isoformat() if self.date_fin else None,
            'statut': self.statut,
            'type_destinataire': self.type_destinataire,
            'date_creation': self.date_creation.isoformat() if self.date_creation else None,
            'date_modification': self.date_modification.isoformat() if self.date_modification else None,
            'agence_id': self.agence_id,
            'createur_id': self.createur_id,
            'questions': [question.to_dict() for question in self.questions]
        }

class QuestionSondage(db.Model):
    __tablename__ = 'questions_sondage'
    
    id = db.Column(db.Integer, primary_key=True)
    texte = db.Column(db.Text, nullable=False)
    type_question = db.Column(db.String(20), nullable=False)  # choix_unique, choix_multiple, texte, note
    options = db.Column(db.Text, nullable=True)  # JSON avec les options pour les questions à choix
    obligatoire = db.Column(db.Boolean, default=True)
    ordre = db.Column(db.Integer, nullable=False, default=0)
    date_creation = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Clé étrangère
    sondage_id = db.Column(db.Integer, db.ForeignKey('sondages.id'), nullable=False)
    
    # Relations
    reponses = db.relationship('ReponseSondage', backref='question', lazy=True, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<QuestionSondage {self.id}: {self.texte[:30]}...>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'texte': self.texte,
            'type_question': self.type_question,
            'options': self.options,
            'obligatoire': self.obligatoire,
            'ordre': self.ordre,
            'date_creation': self.date_creation.isoformat() if self.date_creation else None,
            'sondage_id': self.sondage_id
        }

class ReponseSondage(db.Model):
    __tablename__ = 'reponses_sondage'
    
    id = db.Column(db.Integer, primary_key=True)
    reponse = db.Column(db.Text, nullable=True)  # Peut être NULL si pas de réponse
    date_reponse = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Clés étrangères
    sondage_id = db.Column(db.Integer, db.ForeignKey('sondages.id'), nullable=False)
    question_id = db.Column(db.Integer, db.ForeignKey('questions_sondage.id'), nullable=False)
    repondant_type = db.Column(db.String(20), nullable=False)  # locataire, bailleur, user
    repondant_id = db.Column(db.Integer, nullable=False)  # ID du locataire, bailleur ou user
    
    def __repr__(self):
        return f'<ReponseSondage {self.id}: {self.reponse[:30] if self.reponse else "Pas de réponse"}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'reponse': self.reponse,
            'date_reponse': self.date_reponse.isoformat() if self.date_reponse else None,
            'sondage_id': self.sondage_id,
            'question_id': self.question_id,
            'repondant_type': self.repondant_type,
            'repondant_id': self.repondant_id
        }