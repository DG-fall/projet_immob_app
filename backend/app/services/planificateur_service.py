from datetime import datetime, timedelta
import schedule
import time
import threading
from app.services.alerte_service import AlerteService
from app.services.notification_service import NotificationService
from app.services.calendrier_service import CalendrierService
from app.services.statistique_service import StatistiqueService
from app.services.rapport_service import RapportService
from app.services.backup_service import BackupService
from app.models import Agence, Parametre
from app import db
import logging

logger = logging.getLogger(__name__)

class PlanificateurService:
    _instance = None
    _thread = None
    _running = False
    _scheduler = schedule.Scheduler()
    
    @classmethod
    def get_instance(cls):
        """Retourne l'instance unique du planificateur (pattern Singleton)"""
        if cls._instance is None:
            cls._instance = PlanificateurService()
        return cls._instance
    
    def __init__(self):
        """Initialise le planificateur"""
        if PlanificateurService._instance is not None:
            raise Exception("Cette classe est un singleton, utilisez get_instance()")
        else:
            PlanificateurService._instance = self
    
    def demarrer(self):
        """Démarre le planificateur dans un thread séparé"""
        if not PlanificateurService._running:
            PlanificateurService._running = True
            PlanificateurService._thread = threading.Thread(target=self._executer_planificateur)
            PlanificateurService._thread.daemon = True
            PlanificateurService._thread.start()
            logger.info("Planificateur démarré")
    
    def arreter(self):
        """Arrête le planificateur"""
        PlanificateurService._running = False
        if PlanificateurService._thread:
            PlanificateurService._thread.join(timeout=5)
            PlanificateurService._thread = None
            logger.info("Planificateur arrêté")
    
    def _executer_planificateur(self):
        """Exécute le planificateur en continu"""
        while PlanificateurService._running:
            PlanificateurService._scheduler.run_pending()
            time.sleep(1)
    
    def initialiser_taches_planifiees(self):
        """Initialise toutes les tâches planifiées"""
        # Vider le planificateur
        PlanificateurService._scheduler.clear()
        
        # Tâches quotidiennes
        PlanificateurService._scheduler.every().day.at("00:01").do(self._executer_taches_quotidiennes)
        
        # Tâches hebdomadaires (chaque lundi à 1h du matin)
        PlanificateurService._scheduler.every().monday.at("01:00").do(self._executer_taches_hebdomadaires)
        
        # Tâches mensuelles (1er jour du mois à 2h du matin)
        PlanificateurService._scheduler.every().day.at("02:00").do(self._verifier_et_executer_taches_mensuelles)
        
        logger.info("Tâches planifiées initialisées")
    
    def _executer_taches_quotidiennes(self):
        """Exécute les tâches quotidiennes"""
        try:
            logger.info("Exécution des tâches quotidiennes")
            
            # Vérifier les alertes pour toutes les agences
            agences = Agence.query.all()
            for agence in agences:
                # Vérifier les contrats qui expirent bientôt
                AlerteService.verifier_contrats_expiration(agence.id)
                
                # Vérifier les paiements en retard
                AlerteService.verifier_paiements_en_retard(agence.id)
                
                # Vérifier les tâches en retard
                AlerteService.verifier_taches_en_retard(agence.id)
                
                # Vérifier les rappels d'événements
                CalendrierService.verifier_rappels_dus(agence.id)
            
            logger.info("Tâches quotidiennes terminées")
            return True
        except Exception as e:
            logger.error(f"Erreur lors de l'exécution des tâches quotidiennes: {str(e)}")
            return False
    
    def _executer_taches_hebdomadaires(self):
        """Exécute les tâches hebdomadaires"""
        try:
            logger.info("Exécution des tâches hebdomadaires")
            
            # Vérifier les biens inoccupés pour toutes les agences
            agences = Agence.query.all()
            for agence in agences:
                # Vérifier les biens inoccupés depuis longtemps
                AlerteService.verifier_biens_inoccupes(agence.id)
                
                # Générer des rapports hebdomadaires si configuré
                self._generer_rapports_hebdomadaires(agence.id)
            
            logger.info("Tâches hebdomadaires terminées")
            return True
        except Exception as e:
            logger.error(f"Erreur lors de l'exécution des tâches hebdomadaires: {str(e)}")
            return False
    
    def _verifier_et_executer_taches_mensuelles(self):
        """Vérifie si c'est le 1er jour du mois et exécute les tâches mensuelles"""
        # Vérifier si c'est le 1er jour du mois
        if datetime.now().day == 1:
            try:
                logger.info("Exécution des tâches mensuelles")
                
                # Générer des rapports mensuels pour toutes les agences
                agences = Agence.query.all()
                for agence in agences:
                    # Générer des rapports mensuels
                    self._generer_rapports_mensuels(agence.id)
                    
                    # Créer une sauvegarde mensuelle si configuré
                    self._creer_sauvegarde_mensuelle(agence.id)
                
                logger.info("Tâches mensuelles terminées")
                return True
            except Exception as e:
                logger.error(f"Erreur lors de l'exécution des tâches mensuelles: {str(e)}")
                return False
        return True
    
    def _generer_rapports_hebdomadaires(self, agence_id):
        """Génère des rapports hebdomadaires pour une agence si configuré"""
        try:
            # Vérifier si les rapports hebdomadaires sont activés
            parametre = Parametre.query.filter_by(
                agence_id=agence_id,
                cle="rapport_hebdomadaire_actif"
            ).first()
            
            if parametre and parametre.valeur.lower() == "true":
                # Déterminer le format de sortie préféré
                format_parametre = Parametre.query.filter_by(
                    agence_id=agence_id,
                    cle="format_rapport_prefere"
                ).first()
                
                format_sortie = format_parametre.valeur if format_parametre else "pdf"
                
                # Générer le rapport des impayés
                RapportService.generer_rapport_impayés(agence_id, format_sortie=format_sortie)
                
                # Notifier les administrateurs
                admins = db.session.query(User).filter_by(
                    agence_id=agence_id,
                    role="admin"
                ).all()
                
                for admin in admins:
                    NotificationService.creer_notification(
                        user_id=admin.id,
                        titre="Rapport hebdomadaire généré",
                        contenu="Le rapport hebdomadaire des impayés a été généré.",
                        type="rapport",
                        agence_id=agence_id
                    )
                
                logger.info(f"Rapports hebdomadaires générés pour l'agence {agence_id}")
        except Exception as e:
            logger.error(f"Erreur lors de la génération des rapports hebdomadaires pour l'agence {agence_id}: {str(e)}")
    
    def _generer_rapports_mensuels(self, agence_id):
        """Génère des rapports mensuels pour une agence"""
        try:
            # Vérifier si les rapports mensuels sont activés
            parametre = Parametre.query.filter_by(
                agence_id=agence_id,
                cle="rapport_mensuel_actif"
            ).first()
            
            if parametre and parametre.valeur.lower() == "true":
                # Déterminer le format de sortie préféré
                format_parametre = Parametre.query.filter_by(
                    agence_id=agence_id,
                    cle="format_rapport_prefere"
                ).first()
                
                format_sortie = format_parametre.valeur if format_parametre else "pdf"
                
                # Obtenir le mois et l'année précédents
                now = datetime.now()
                if now.month == 1:
                    mois = 12
                    annee = now.year - 1
                else:
                    mois = now.month - 1
                    annee = now.year
                
                # Générer le rapport financier mensuel
                RapportService.generer_rapport_financier(agence_id, annee, mois, format_sortie=format_sortie)
                
                # Générer le rapport d'occupation
                RapportService.generer_rapport_occupation(agence_id, annee, format_sortie=format_sortie)
                
                # Notifier les administrateurs
                admins = db.session.query(User).filter_by(
                    agence_id=agence_id,
                    role="admin"
                ).all()
                
                for admin in admins:
                    NotificationService.creer_notification(
                        user_id=admin.id,
                        titre="Rapports mensuels générés",
                        contenu="Les rapports mensuels ont été générés.",
                        type="rapport",
                        agence_id=agence_id
                    )
                
                logger.info(f"Rapports mensuels générés pour l'agence {agence_id}")
        except Exception as e:
            logger.error(f"Erreur lors de la génération des rapports mensuels pour l'agence {agence_id}: {str(e)}")
    
    def _creer_sauvegarde_mensuelle(self, agence_id):
        """Crée une sauvegarde mensuelle pour une agence si configuré"""
        try:
            # Vérifier si les sauvegardes mensuelles sont activées
            parametre = Parametre.query.filter_by(
                agence_id=agence_id,
                cle="sauvegarde_mensuelle_active"
            ).first()
            
            if parametre and parametre.valeur.lower() == "true":
                # Créer la sauvegarde
                fichier_sauvegarde = BackupService.create_backup(agence_id, inclure_fichiers=True)
                
                # Notifier les administrateurs
                admins = db.session.query(User).filter_by(
                    agence_id=agence_id,
                    role="admin"
                ).all()
                
                for admin in admins:
                    NotificationService.creer_notification(
                        user_id=admin.id,
                        titre="Sauvegarde mensuelle créée",
                        contenu=f"La sauvegarde mensuelle a été créée: {fichier_sauvegarde}",
                        type="sauvegarde",
                        agence_id=agence_id
                    )
                
                logger.info(f"Sauvegarde mensuelle créée pour l'agence {agence_id}")
        except Exception as e:
            logger.error(f"Erreur lors de la création de la sauvegarde mensuelle pour l'agence {agence_id}: {str(e)}")
    
    def planifier_tache_personnalisee(self, fonction, intervalle, heure=None, jour=None):
        """Planifie une tâche personnalisée"""
        try:
            if intervalle == "quotidien" and heure:
                PlanificateurService._scheduler.every().day.at(heure).do(fonction)
            elif intervalle == "hebdomadaire" and jour and heure:
                if jour.lower() == "lundi":
                    PlanificateurService._scheduler.every().monday.at(heure).do(fonction)
                elif jour.lower() == "mardi":
                    PlanificateurService._scheduler.every().tuesday.at(heure).do(fonction)
                elif jour.lower() == "mercredi":
                    PlanificateurService._scheduler.every().wednesday.at(heure).do(fonction)
                elif jour.lower() == "jeudi":
                    PlanificateurService._scheduler.every().thursday.at(heure).do(fonction)
                elif jour.lower() == "vendredi":
                    PlanificateurService._scheduler.every().friday.at(heure).do(fonction)
                elif jour.lower() == "samedi":
                    PlanificateurService._scheduler.every().saturday.at(heure).do(fonction)
                elif jour.lower() == "dimanche":
                    PlanificateurService._scheduler.every().sunday.at(heure).do(fonction)
            elif intervalle == "mensuel" and heure:
                # Pour les tâches mensuelles, on vérifie le jour du mois dans la fonction
                job = PlanificateurService._scheduler.every().day.at(heure).do(
                    self._executer_si_premier_jour_du_mois, fonction
                )
            
            logger.info(f"Tâche personnalisée planifiée: {intervalle}, {jour}, {heure}")
            return True
        except Exception as e:
            logger.error(f"Erreur lors de la planification d'une tâche personnalisée: {str(e)}")
            return False
    
    def _executer_si_premier_jour_du_mois(self, fonction):
        """Exécute une fonction si c'est le premier jour du mois"""
        if datetime.now().day == 1:
            return fonction()
        return True
    
    def executer_maintenance(self):
        """Exécute des tâches de maintenance du système"""
        try:
            logger.info("Exécution de la maintenance du système")
            
            # Nettoyer les anciennes notifications
            self._nettoyer_anciennes_notifications()
            
            # Nettoyer les anciens fichiers temporaires
            self._nettoyer_fichiers_temporaires()
            
            # Nettoyer les anciennes sauvegardes selon la politique de rétention
            self._nettoyer_anciennes_sauvegardes()
            
            logger.info("Maintenance du système terminée")
            return True
        except Exception as e:
            logger.error(f"Erreur lors de l'exécution de la maintenance du système: {str(e)}")
            return False
    
    def _nettoyer_anciennes_notifications(self):
        """Nettoie les notifications plus anciennes que 90 jours"""
        try:
            date_limite = datetime.utcnow() - timedelta(days=90)
            
            # Supprimer les anciennes notifications
            from app.models import Notification
            notifications = Notification.query.filter(Notification.date_creation < date_limite).all()
            
            for notification in notifications:
                db.session.delete(notification)
            
            db.session.commit()
            logger.info(f"{len(notifications)} anciennes notifications supprimées")
        except Exception as e:
            db.session.rollback()
            logger.error(f"Erreur lors du nettoyage des anciennes notifications: {str(e)}")
    
    def _nettoyer_fichiers_temporaires(self):
        """Nettoie les fichiers temporaires plus anciens que 7 jours"""
        # Cette fonction nécessiterait un accès au système de fichiers
        # Pour l'instant, on se contente de logger l'action
        logger.info("Nettoyage des fichiers temporaires (non implémenté)")
    
    def _nettoyer_anciennes_sauvegardes(self):
        """Nettoie les anciennes sauvegardes selon la politique de rétention"""
        try:
            # Pour chaque agence, appliquer la politique de rétention
            agences = Agence.query.all()
            
            for agence in agences:
                # Récupérer la politique de rétention (nombre de sauvegardes à conserver)
                parametre = Parametre.query.filter_by(
                    agence_id=agence.id,
                    cle="nombre_sauvegardes_a_conserver"
                ).first()
                
                nombre_a_conserver = int(parametre.valeur) if parametre else 5
                
                # Récupérer la liste des sauvegardes
                sauvegardes = BackupService.list_backups(agence.id)
                
                # Si le nombre de sauvegardes dépasse la limite, supprimer les plus anciennes
                if len(sauvegardes) > nombre_a_conserver:
                    # Trier par date (la plus ancienne en premier)
                    sauvegardes.sort(key=lambda x: x['date'])
                    
                    # Supprimer les sauvegardes excédentaires
                    for i in range(len(sauvegardes) - nombre_a_conserver):
                        BackupService.delete_backup(sauvegardes[i]['filename'])
                        logger.info(f"Sauvegarde supprimée: {sauvegardes[i]['filename']}")
            
            logger.info("Nettoyage des anciennes sauvegardes terminé")
        except Exception as e:
            logger.error(f"Erreur lors du nettoyage des anciennes sauvegardes: {str(e)}")