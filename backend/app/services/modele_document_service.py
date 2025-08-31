import os
import json
from datetime import datetime
from app.models import ModeleDocument, Agence
from app import db
from app.services.utils_service import UtilsService

class ModeleDocumentService:
    @staticmethod
    def get_all_modeles(agence_id, type_document=None):
        """Récupère tous les modèles de documents pour une agence"""
        query = ModeleDocument.query.filter_by(agence_id=agence_id)
        
        # Filtrer par type de document si spécifié
        if type_document:
            query = query.filter_by(type=type_document)
            
        modeles = query.all()
        return modeles
    
    @staticmethod
    def get_modele_by_id(modele_id, agence_id):
        """Récupère un modèle de document par son ID, en vérifiant qu'il appartient à l'agence"""
        modele = ModeleDocument.query.filter_by(id=modele_id, agence_id=agence_id).first()
        return modele
    
    @staticmethod
    def create_modele(nom, description, type_document, contenu, variables, fichier, agence_id):
        """Crée un nouveau modèle de document"""
        # Vérifier que l'agence existe
        agence = Agence.query.get(agence_id)
        if not agence:
            return None, "L'agence spécifiée n'existe pas"
            
        # Sauvegarder le fichier si fourni
        fichier_url = None
        if fichier:
            fichier_url, erreur = UtilsService.save_file(fichier, f"modeles/{agence_id}", ['docx', 'pdf', 'odt', 'txt', 'html'])
            if erreur:
                return None, erreur
                
        # Créer le modèle de document
        modele = ModeleDocument(
            nom=nom,
            description=description,
            type=type_document,
            contenu=contenu,
            variables=json.dumps(variables) if isinstance(variables, (list, dict)) else variables,
            fichier_url=fichier_url,
            date_creation=datetime.utcnow(),
            date_modification=datetime.utcnow(),
            agence_id=agence_id
        )
        
        db.session.add(modele)
        db.session.commit()
        
        return modele, None
    
    @staticmethod
    def update_modele(modele_id, agence_id, **kwargs):
        """Met à jour un modèle de document"""
        modele = ModeleDocumentService.get_modele_by_id(modele_id, agence_id)
        if not modele:
            return None, "Modèle de document non trouvé"
            
        # Traiter le fichier s'il est fourni
        if 'fichier' in kwargs and kwargs['fichier']:
            fichier = kwargs.pop('fichier')
            # Supprimer l'ancien fichier si existant
            if modele.fichier_url:
                UtilsService.delete_file(modele.fichier_url)
                
            # Sauvegarder le nouveau fichier
            fichier_url, erreur = UtilsService.save_file(fichier, f"modeles/{agence_id}", ['docx', 'pdf', 'odt', 'txt', 'html'])
            if erreur:
                return None, erreur
                
            kwargs['fichier_url'] = fichier_url
            
        # Traiter les variables si fournies
        if 'variables' in kwargs and isinstance(kwargs['variables'], (list, dict)):
            kwargs['variables'] = json.dumps(kwargs['variables'])
            
        # Mettre à jour la date de modification
        kwargs['date_modification'] = datetime.utcnow()
        
        # Mettre à jour les attributs du modèle
        for key, value in kwargs.items():
            if hasattr(modele, key):
                setattr(modele, key, value)
                
        db.session.commit()
        
        return modele, None
    
    @staticmethod
    def delete_modele(modele_id, agence_id):
        """Supprime un modèle de document"""
        modele = ModeleDocumentService.get_modele_by_id(modele_id, agence_id)
        if not modele:
            return False, "Modèle de document non trouvé"
            
        # Supprimer le fichier associé si existant
        if modele.fichier_url:
            UtilsService.delete_file(modele.fichier_url)
            
        db.session.delete(modele)
        db.session.commit()
        
        return True, None
    
    @staticmethod
    def get_modeles_by_type(type_document, agence_id):
        """Récupère tous les modèles de documents d'un type spécifique"""
        modeles = ModeleDocument.query.filter_by(type=type_document, agence_id=agence_id).all()
        return modeles
    
    @staticmethod
    def generer_document(modele_id, agence_id, donnees_remplacement):
        """Génère un document à partir d'un modèle et de données de remplacement"""
        modele = ModeleDocumentService.get_modele_by_id(modele_id, agence_id)
        if not modele:
            return None, "Modèle de document non trouvé"
            
        # Si le modèle a un contenu HTML, remplacer les variables
        if modele.contenu:
            contenu = modele.contenu
            
            # Remplacer les variables dans le contenu
            for cle, valeur in donnees_remplacement.items():
                placeholder = f"{{{{\s*{cle}\s*}}}}"
                contenu = contenu.replace(f"{{{{{cle}}}}}", str(valeur))
                
            return contenu, None
            
        # Si le modèle a un fichier, traiter le fichier
        elif modele.fichier_url:
            # Cette partie nécessiterait une bibliothèque pour manipuler des fichiers docx/pdf
            # Pour l'instant, on retourne juste l'URL du fichier modèle
            return modele.fichier_url, "La génération de documents à partir de fichiers n'est pas encore implémentée"
            
        else:
            return None, "Le modèle ne contient ni contenu ni fichier"
    
    @staticmethod
    def initialiser_modeles_par_defaut(agence_id):
        """Initialise des modèles de documents par défaut pour une nouvelle agence"""
        modeles_par_defaut = [
            {
                'nom': 'Contrat de location standard',
                'description': 'Modèle de contrat de location standard',
                'type': 'contrat',
                'contenu': '<h1>CONTRAT DE LOCATION</h1><p>Entre les soussignés :</p><p><strong>Le bailleur :</strong> {{bailleur_nom}}</p><p><strong>Le locataire :</strong> {{locataire_nom}}</p><p><strong>Pour le bien :</strong> {{bien_adresse}}</p><p><strong>Loyer mensuel :</strong> {{loyer}} €</p><p><strong>Durée :</strong> Du {{date_debut}} au {{date_fin}}</p>',
                'variables': json.dumps(['bailleur_nom', 'locataire_nom', 'bien_adresse', 'loyer', 'date_debut', 'date_fin'])
            },
            {
                'nom': 'Quittance de loyer',
                'description': 'Modèle de quittance de loyer',
                'type': 'quittance',
                'contenu': '<h1>QUITTANCE DE LOYER</h1><p>Je soussigné {{bailleur_nom}}, propriétaire du logement situé {{bien_adresse}}, déclare avoir reçu de {{locataire_nom}} la somme de {{montant}} € au titre du loyer du mois de {{mois_annee}}.</p><p>Fait le {{date_quittance}}</p><p>Signature :</p>',
                'variables': json.dumps(['bailleur_nom', 'bien_adresse', 'locataire_nom', 'montant', 'mois_annee', 'date_quittance'])
            },
            {
                'nom': 'État des lieux',
                'description': 'Modèle d\'état des lieux',
                'type': 'etat_lieux',
                'contenu': '<h1>ÉTAT DES LIEUX</h1><p><strong>Bien :</strong> {{bien_adresse}}</p><p><strong>Locataire :</strong> {{locataire_nom}}</p><p><strong>Date :</strong> {{date_etat_lieux}}</p><p><strong>Type :</strong> {{type_etat_lieux}}</p><h2>Description des pièces</h2><p>{{description_pieces}}</p>',
                'variables': json.dumps(['bien_adresse', 'locataire_nom', 'date_etat_lieux', 'type_etat_lieux', 'description_pieces'])
            }
        ]
        
        modeles_crees = []
        
        for modele_data in modeles_par_defaut:
            modele, erreur = ModeleDocumentService.create_modele(
                nom=modele_data['nom'],
                description=modele_data['description'],
                type_document=modele_data['type'],
                contenu=modele_data['contenu'],
                variables=modele_data['variables'],
                fichier=None,
                agence_id=agence_id
            )
            
            if modele:
                modeles_crees.append(modele)
                
        return modeles_crees