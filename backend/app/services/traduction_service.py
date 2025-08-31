import os
import json
import logging
from datetime import datetime
from app.models import Agence, Traduction
from app import db
from flask import current_app as app
from app.services.parametre_service import ParametreService

logger = logging.getLogger(__name__)

class TraductionService:
    # Langues supportées par l'application
    LANGUES_SUPPORTEES = ['fr', 'en', 'es', 'de', 'ar']
    
    # Cache des traductions
    _cache_traductions = {}
    _cache_timestamp = {}
    
    @staticmethod
    def get_traduction(cle, langue, agence_id=None, valeurs_remplacement=None):
        """Récupère une traduction pour une clé et une langue données
        
        Args:
            cle (str): La clé de traduction
            langue (str): Le code de la langue (fr, en, es, etc.)
            agence_id (int, optional): L'ID de l'agence pour les traductions personnalisées
            valeurs_remplacement (dict, optional): Valeurs à remplacer dans la traduction
            
        Returns:
            str: La traduction ou la clé si non trouvée
        """
        try:
            # Vérifier que la langue est supportée
            if langue not in TraductionService.LANGUES_SUPPORTEES:
                langue = 'fr'  # Langue par défaut
            
            # Essayer de récupérer depuis le cache
            traduction = TraductionService._get_from_cache(cle, langue, agence_id)
            
            if traduction is None:
                # Récupérer depuis la base de données
                traduction_obj = None
                
                # Chercher d'abord une traduction spécifique à l'agence
                if agence_id:
                    traduction_obj = Traduction.query.filter_by(
                        cle=cle,
                        langue=langue,
                        agence_id=agence_id
                    ).first()
                
                # Si non trouvée, chercher une traduction globale
                if not traduction_obj:
                    traduction_obj = Traduction.query.filter_by(
                        cle=cle,
                        langue=langue,
                        agence_id=None
                    ).first()
                
                if traduction_obj:
                    traduction = traduction_obj.valeur
                    # Mettre en cache
                    TraductionService._add_to_cache(cle, langue, agence_id, traduction)
                else:
                    # Si toujours pas trouvée, chercher dans les fichiers de traduction
                    traduction = TraductionService._get_from_file(cle, langue)
                    if traduction:
                        # Mettre en cache
                        TraductionService._add_to_cache(cle, langue, agence_id, traduction)
                    else:
                        # Retourner la clé si aucune traduction n'est trouvée
                        return cle
            
            # Remplacer les valeurs si nécessaire
            if valeurs_remplacement and isinstance(valeurs_remplacement, dict):
                for key, value in valeurs_remplacement.items():
                    traduction = traduction.replace(f"{{{key}}}", str(value))
            
            return traduction
        except Exception as e:
            logger.error(f"Erreur lors de la récupération de la traduction: {str(e)}")
            return cle
    
    @staticmethod
    def get_traductions_par_langue(langue, agence_id=None):
        """Récupère toutes les traductions pour une langue donnée
        
        Args:
            langue (str): Le code de la langue
            agence_id (int, optional): L'ID de l'agence pour les traductions personnalisées
            
        Returns:
            dict: Dictionnaire des traductions {cle: valeur}
        """
        try:
            # Vérifier que la langue est supportée
            if langue not in TraductionService.LANGUES_SUPPORTEES:
                langue = 'fr'  # Langue par défaut
            
            # Récupérer les traductions depuis les fichiers
            traductions_fichier = TraductionService._get_all_from_file(langue)
            
            # Récupérer les traductions globales depuis la base de données
            traductions_db_globales = Traduction.query.filter_by(
                langue=langue,
                agence_id=None
            ).all()
            
            # Fusionner les traductions globales
            for traduction in traductions_db_globales:
                traductions_fichier[traduction.cle] = traduction.valeur
            
            # Si une agence est spécifiée, récupérer ses traductions personnalisées
            if agence_id:
                traductions_db_agence = Traduction.query.filter_by(
                    langue=langue,
                    agence_id=agence_id
                ).all()
                
                # Fusionner les traductions de l'agence
                for traduction in traductions_db_agence:
                    traductions_fichier[traduction.cle] = traduction.valeur
            
            return traductions_fichier
        except Exception as e:
            logger.error(f"Erreur lors de la récupération des traductions: {str(e)}")
            return {}
    
    @staticmethod
    def creer_ou_modifier_traduction(cle, langue, valeur, agence_id=None):
        """Crée ou modifie une traduction
        
        Args:
            cle (str): La clé de traduction
            langue (str): Le code de la langue
            valeur (str): La valeur de la traduction
            agence_id (int, optional): L'ID de l'agence pour les traductions personnalisées
            
        Returns:
            tuple: (Traduction, str) - (objet traduction, message d'erreur)
        """
        try:
            # Vérifier que la langue est supportée
            if langue not in TraductionService.LANGUES_SUPPORTEES:
                return None, f"Langue non supportée: {langue}"
            
            # Vérifier que l'agence existe si spécifiée
            if agence_id:
                agence = Agence.query.get(agence_id)
                if not agence:
                    return None, "Agence non trouvée"
            
            # Chercher si la traduction existe déjà
            traduction = Traduction.query.filter_by(
                cle=cle,
                langue=langue,
                agence_id=agence_id
            ).first()
            
            if traduction:
                # Mettre à jour la traduction existante
                traduction.valeur = valeur
                traduction.date_modification = datetime.utcnow()
            else:
                # Créer une nouvelle traduction
                traduction = Traduction(
                    cle=cle,
                    langue=langue,
                    valeur=valeur,
                    agence_id=agence_id,
                    date_creation=datetime.utcnow(),
                    date_modification=datetime.utcnow()
                )
                db.session.add(traduction)
            
            db.session.commit()
            
            # Mettre à jour le cache
            TraductionService._add_to_cache(cle, langue, agence_id, valeur)
            
            return traduction, None
        except Exception as e:
            db.session.rollback()
            logger.error(f"Erreur lors de la création/modification de la traduction: {str(e)}")
            return None, f"Erreur lors de la création/modification de la traduction: {str(e)}"
    
    @staticmethod
    def supprimer_traduction(cle, langue, agence_id=None):
        """Supprime une traduction
        
        Args:
            cle (str): La clé de traduction
            langue (str): Le code de la langue
            agence_id (int, optional): L'ID de l'agence pour les traductions personnalisées
            
        Returns:
            tuple: (bool, str) - (succès, message)
        """
        try:
            # Chercher la traduction
            traduction = Traduction.query.filter_by(
                cle=cle,
                langue=langue,
                agence_id=agence_id
            ).first()
            
            if not traduction:
                return False, "Traduction non trouvée"
            
            # Supprimer la traduction
            db.session.delete(traduction)
            db.session.commit()
            
            # Supprimer du cache
            TraductionService._remove_from_cache(cle, langue, agence_id)
            
            return True, None
        except Exception as e:
            db.session.rollback()
            logger.error(f"Erreur lors de la suppression de la traduction: {str(e)}")
            return False, f"Erreur lors de la suppression de la traduction: {str(e)}"
    
    @staticmethod
    def importer_traductions(fichier, langue, agence_id=None, ecraser=False):
        """Importe des traductions depuis un fichier JSON
        
        Args:
            fichier: Le fichier JSON contenant les traductions
            langue (str): Le code de la langue
            agence_id (int, optional): L'ID de l'agence pour les traductions personnalisées
            ecraser (bool): Écraser les traductions existantes
            
        Returns:
            tuple: (int, str) - (nombre de traductions importées, message)
        """
        try:
            # Vérifier que la langue est supportée
            if langue not in TraductionService.LANGUES_SUPPORTEES:
                return 0, f"Langue non supportée: {langue}"
            
            # Vérifier que l'agence existe si spécifiée
            if agence_id:
                agence = Agence.query.get(agence_id)
                if not agence:
                    return 0, "Agence non trouvée"
            
            # Charger le fichier JSON
            try:
                contenu = json.load(fichier)
            except json.JSONDecodeError:
                return 0, "Format de fichier JSON invalide"
            
            # Vérifier que le contenu est un dictionnaire
            if not isinstance(contenu, dict):
                return 0, "Le fichier doit contenir un objet JSON"
            
            # Importer les traductions
            count = 0
            for cle, valeur in contenu.items():
                # Vérifier si la traduction existe déjà
                traduction = Traduction.query.filter_by(
                    cle=cle,
                    langue=langue,
                    agence_id=agence_id
                ).first()
                
                if traduction and not ecraser:
                    # Ignorer si la traduction existe et qu'on ne veut pas écraser
                    continue
                
                # Créer ou mettre à jour la traduction
                _, error = TraductionService.creer_ou_modifier_traduction(
                    cle, langue, valeur, agence_id
                )
                
                if not error:
                    count += 1
            
            return count, f"{count} traduction(s) importée(s)"
        except Exception as e:
            db.session.rollback()
            logger.error(f"Erreur lors de l'importation des traductions: {str(e)}")
            return 0, f"Erreur lors de l'importation des traductions: {str(e)}"
    
    @staticmethod
    def exporter_traductions(langue, agence_id=None):
        """Exporte les traductions vers un dictionnaire JSON
        
        Args:
            langue (str): Le code de la langue
            agence_id (int, optional): L'ID de l'agence pour les traductions personnalisées
            
        Returns:
            tuple: (dict, str) - (dictionnaire des traductions, message d'erreur)
        """
        try:
            # Récupérer toutes les traductions pour cette langue
            traductions = TraductionService.get_traductions_par_langue(langue, agence_id)
            
            return traductions, None
        except Exception as e:
            logger.error(f"Erreur lors de l'exportation des traductions: {str(e)}")
            return None, f"Erreur lors de l'exportation des traductions: {str(e)}"
    
    @staticmethod
    def get_langues_disponibles():
        """Récupère la liste des langues disponibles
        
        Returns:
            list: Liste des codes de langue disponibles
        """
        return TraductionService.LANGUES_SUPPORTEES
    
    @staticmethod
    def get_langue_par_defaut(agence_id=None):
        """Récupère la langue par défaut
        
        Args:
            agence_id (int, optional): L'ID de l'agence
            
        Returns:
            str: Le code de la langue par défaut
        """
        try:
            # Récupérer la langue par défaut de l'agence si spécifiée
            if agence_id:
                langue = ParametreService.get_valeur_parametre(
                    agence_id,
                    'langue_par_defaut',
                    None
                )
                
                if langue and langue in TraductionService.LANGUES_SUPPORTEES:
                    return langue
            
            # Sinon, récupérer la langue par défaut globale
            langue = ParametreService.get_valeur_parametre(
                None,
                'langue_par_defaut',
                'fr'
            )
            
            if langue in TraductionService.LANGUES_SUPPORTEES:
                return langue
            else:
                return 'fr'  # Langue par défaut si non valide
        except Exception as e:
            logger.error(f"Erreur lors de la récupération de la langue par défaut: {str(e)}")
            return 'fr'
    
    @staticmethod
    def _get_from_cache(cle, langue, agence_id):
        """Récupère une traduction depuis le cache"""
        # Générer la clé de cache
        cache_key = f"{langue}:{cle}:{agence_id if agence_id else 'global'}"
        
        # Vérifier si la traduction est en cache et si le cache est valide
        if cache_key in TraductionService._cache_traductions:
            # Vérifier si le cache est expiré
            if cache_key in TraductionService._cache_timestamp:
                cache_time = TraductionService._cache_timestamp[cache_key]
                cache_ttl = ParametreService.get_valeur_parametre(
                    None,
                    'cache_traduction_ttl',
                    3600  # 1 heure par défaut
                )
                
                # Si le cache n'est pas expiré, retourner la valeur
                if (datetime.utcnow() - cache_time).total_seconds() < cache_ttl:
                    return TraductionService._cache_traductions[cache_key]
            
            # Supprimer du cache si expiré
            TraductionService._remove_from_cache(cle, langue, agence_id)
        
        return None
    
    @staticmethod
    def _add_to_cache(cle, langue, agence_id, valeur):
        """Ajoute une traduction au cache"""
        # Générer la clé de cache
        cache_key = f"{langue}:{cle}:{agence_id if agence_id else 'global'}"
        
        # Ajouter au cache
        TraductionService._cache_traductions[cache_key] = valeur
        TraductionService._cache_timestamp[cache_key] = datetime.utcnow()
    
    @staticmethod
    def _remove_from_cache(cle, langue, agence_id):
        """Supprime une traduction du cache"""
        # Générer la clé de cache
        cache_key = f"{langue}:{cle}:{agence_id if agence_id else 'global'}"
        
        # Supprimer du cache
        if cache_key in TraductionService._cache_traductions:
            del TraductionService._cache_traductions[cache_key]
        
        if cache_key in TraductionService._cache_timestamp:
            del TraductionService._cache_timestamp[cache_key]
    
    @staticmethod
    def vider_cache():
        """Vide le cache des traductions"""
        TraductionService._cache_traductions = {}
        TraductionService._cache_timestamp = {}
    
    @staticmethod
    def _get_from_file(cle, langue):
        """Récupère une traduction depuis les fichiers de traduction"""
        try:
            # Construire le chemin du fichier de traduction
            fichier_path = os.path.join(
                app.config['TRANSLATIONS_FOLDER'],
                f"{langue}.json"
            )
            
            # Vérifier si le fichier existe
            if not os.path.exists(fichier_path):
                return None
            
            # Charger le fichier JSON
            with open(fichier_path, 'r', encoding='utf-8') as f:
                traductions = json.load(f)
            
            # Récupérer la traduction
            if cle in traductions:
                return traductions[cle]
            
            return None
        except Exception as e:
            logger.error(f"Erreur lors de la récupération de la traduction depuis le fichier: {str(e)}")
            return None
    
    @staticmethod
    def _get_all_from_file(langue):
        """Récupère toutes les traductions depuis les fichiers de traduction"""
        try:
            # Construire le chemin du fichier de traduction
            fichier_path = os.path.join(
                app.config['TRANSLATIONS_FOLDER'],
                f"{langue}.json"
            )
            
            # Vérifier si le fichier existe
            if not os.path.exists(fichier_path):
                return {}
            
            # Charger le fichier JSON
            with open(fichier_path, 'r', encoding='utf-8') as f:
                traductions = json.load(f)
            
            return traductions
        except Exception as e:
            logger.error(f"Erreur lors de la récupération des traductions depuis le fichier: {str(e)}")
            return {}