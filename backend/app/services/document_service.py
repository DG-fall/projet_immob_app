from app.models import Document, Bien, Bailleur, Locataire, Contrat
from app import db
from datetime import datetime
from .utils_service import UtilsService
import os

class DocumentService:
    @staticmethod
    def get_all_documents(agence_id):
        """Récupère tous les documents d'une agence"""
        return Document.query.filter_by(agence_id=agence_id).all()
    
    @staticmethod
    def get_document_by_id(document_id, agence_id):
        """Récupère un document par son ID et vérifie qu'il appartient à l'agence"""
        return Document.query.filter_by(id=document_id, agence_id=agence_id).first()
    
    @staticmethod
    def create_document(data, file, agence_id):
        """Crée un nouveau document"""
        # Vérification des données associées si nécessaire
        if data.get('bien_id'):
            bien = Bien.query.filter_by(id=data['bien_id'], agence_id=agence_id).first()
            if not bien:
                return None, "Property not found or not associated with this agency"
                
        if data.get('bailleur_id'):
            bailleur = Bailleur.query.filter_by(id=data['bailleur_id'], agence_id=agence_id).first()
            if not bailleur:
                return None, "Landlord not found or not associated with this agency"
                
        if data.get('locataire_id'):
            locataire = Locataire.query.filter_by(id=data['locataire_id'], agence_id=agence_id).first()
            if not locataire:
                return None, "Tenant not found or not associated with this agency"
                
        if data.get('contrat_id'):
            contrat = Contrat.query.filter_by(id=data['contrat_id'], agence_id=agence_id).first()
            if not contrat:
                return None, "Contract not found or not associated with this agency"
        
        # Sauvegarde du fichier
        allowed_extensions = {'pdf', 'doc', 'docx', 'jpg', 'jpeg', 'png'}
        file_url = UtilsService.save_file(file, 'documents', allowed_extensions)
        
        if not file_url:
            return None, "File upload failed or invalid file type"
            
        # Création du document
        new_document = Document(
            agence_id=agence_id,
            nom=data['nom'],
            description=data.get('description'),
            type_document=data.get('type_document', 'autre'),
            url_fichier=file_url,
            bien_id=data.get('bien_id'),
            bailleur_id=data.get('bailleur_id'),
            locataire_id=data.get('locataire_id'),
            contrat_id=data.get('contrat_id'),
            date_creation=datetime.utcnow()
        )
        
        db.session.add(new_document)
        db.session.commit()
        
        return new_document, None
    
    @staticmethod
    def update_document(document_id, data, file, agence_id):
        """Met à jour les informations d'un document"""
        document = DocumentService.get_document_by_id(document_id, agence_id)
        
        if not document:
            return None, "Document not found or not associated with this agency"
            
        # Vérification des données associées si nécessaire
        if data.get('bien_id'):
            bien = Bien.query.filter_by(id=data['bien_id'], agence_id=agence_id).first()
            if not bien:
                return None, "Property not found or not associated with this agency"
                
        if data.get('bailleur_id'):
            bailleur = Bailleur.query.filter_by(id=data['bailleur_id'], agence_id=agence_id).first()
            if not bailleur:
                return None, "Landlord not found or not associated with this agency"
                
        if data.get('locataire_id'):
            locataire = Locataire.query.filter_by(id=data['locataire_id'], agence_id=agence_id).first()
            if not locataire:
                return None, "Tenant not found or not associated with this agency"
                
        if data.get('contrat_id'):
            contrat = Contrat.query.filter_by(id=data['contrat_id'], agence_id=agence_id).first()
            if not contrat:
                return None, "Contract not found or not associated with this agency"
        
        # Si un nouveau fichier est fourni, supprimer l'ancien et sauvegarder le nouveau
        if file:
            # Suppression de l'ancien fichier
            UtilsService.delete_file(document.url_fichier)
            
            # Sauvegarde du nouveau fichier
            allowed_extensions = {'pdf', 'doc', 'docx', 'jpg', 'jpeg', 'png'}
            file_url = UtilsService.save_file(file, 'documents', allowed_extensions)
            
            if not file_url:
                return None, "File upload failed or invalid file type"
                
            document.url_fichier = file_url
        
        # Mise à jour des champs
        if 'nom' in data:
            document.nom = data['nom']
        if 'description' in data:
            document.description = data['description']
        if 'type_document' in data:
            document.type_document = data['type_document']
        if 'bien_id' in data:
            document.bien_id = data['bien_id']
        if 'bailleur_id' in data:
            document.bailleur_id = data['bailleur_id']
        if 'locataire_id' in data:
            document.locataire_id = data['locataire_id']
        if 'contrat_id' in data:
            document.contrat_id = data['contrat_id']
            
        db.session.commit()
        
        return document, None
    
    @staticmethod
    def delete_document(document_id, agence_id):
        """Supprime un document"""
        document = DocumentService.get_document_by_id(document_id, agence_id)
        
        if not document:
            return False, "Document not found or not associated with this agency"
            
        # Suppression du fichier
        UtilsService.delete_file(document.url_fichier)
        
        # Suppression du document
        db.session.delete(document)
        db.session.commit()
        
        return True, None
    
    @staticmethod
    def get_documents_by_bien(bien_id, agence_id):
        """Récupère tous les documents d'un bien"""
        return Document.query.filter_by(bien_id=bien_id, agence_id=agence_id).all()
    
    @staticmethod
    def get_documents_by_bailleur(bailleur_id, agence_id):
        """Récupère tous les documents d'un bailleur"""
        return Document.query.filter_by(bailleur_id=bailleur_id, agence_id=agence_id).all()
    
    @staticmethod
    def get_documents_by_locataire(locataire_id, agence_id):
        """Récupère tous les documents d'un locataire"""
        return Document.query.filter_by(locataire_id=locataire_id, agence_id=agence_id).all()
    
    @staticmethod
    def get_documents_by_contrat(contrat_id, agence_id):
        """Récupère tous les documents d'un contrat"""
        return Document.query.filter_by(contrat_id=contrat_id, agence_id=agence_id).all()
    
    @staticmethod
    def get_documents_by_type(type_document, agence_id):
        """Récupère tous les documents d'un type spécifique"""
        return Document.query.filter_by(type_document=type_document, agence_id=agence_id).all()