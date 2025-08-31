from datetime import datetime, timedelta
from app.models import Contrat, Paiement, Tache, Bien, Bailleur, Locataire, User, Agence
from app import db
from app.services.notification_service import NotificationService
from app.services.parametre_service import ParametreService

class AlerteService:
    @staticmethod
    def verifier_contrats_expiration(agence_id, jours_avant=30):
        """Vérifie les contrats qui expirent bientôt et envoie des alertes"""
        # Récupérer le paramètre de jours d'alerte avant expiration
        try:
            jours_alerte = int(ParametreService.get_valeur_parametre(
                'alerte_expiration_contrat', 
                agence_id, 
                str(jours_avant)
            ))
        except (ValueError, TypeError):
            jours_alerte = jours_avant
            
        date_limite = datetime.utcnow() + timedelta(days=jours_alerte)
        
        # Récupérer les contrats qui expirent bientôt
        contrats = Contrat.query.filter_by(agence_id=agence_id, statut='actif')\
            .filter(Contrat.date_fin <= date_limite)\
            .filter(Contrat.date_fin > datetime.utcnow())\
            .all()
            
        alertes_envoyees = 0
        
        # Récupérer les administrateurs de l'agence pour les alertes
        admins = User.query.filter_by(agence_id=agence_id, role='admin').all()
        admin_ids = [admin.id for admin in admins]
        
        for contrat in contrats:
            # Calculer le nombre de jours avant expiration
            jours_restants = (contrat.date_fin - datetime.utcnow()).days
            
            # Récupérer les informations sur le bien et le locataire
            bien = Bien.query.get(contrat.bien_id) if contrat.bien_id else None
            locataire = Locataire.query.get(contrat.locataire_id) if contrat.locataire_id else None
            
            bien_info = f"{bien.nom} ({bien.adresse})" if bien else "Bien inconnu"
            locataire_info = f"{locataire.prenom} {locataire.nom}" if locataire else "Locataire inconnu"
            
            # Créer une alerte pour les administrateurs
            for admin_id in admin_ids:
                NotificationService.create_notification(
                    user_id=admin_id,
                    titre="Contrat expirant bientôt",
                    contenu=f"Le contrat pour {bien_info} loué à {locataire_info} expire dans {jours_restants} jours",
                    type="alerte",
                    lien=f"/contrats/{contrat.id}",
                    agence_id=agence_id
                )
                alertes_envoyees += 1
                
        return alertes_envoyees
    
    @staticmethod
    def verifier_paiements_en_retard(agence_id, jours_retard=5):
        """Vérifie les paiements en retard et envoie des alertes"""
        # Récupérer le paramètre de jours de retard pour alerte
        try:
            jours_alerte = int(ParametreService.get_valeur_parametre(
                'alerte_retard_paiement', 
                agence_id, 
                str(jours_retard)
            ))
        except (ValueError, TypeError):
            jours_alerte = jours_retard
            
        date_limite = datetime.utcnow() - timedelta(days=jours_alerte)
        
        # Récupérer les contrats actifs
        contrats_actifs = Contrat.query.filter_by(agence_id=agence_id, statut='actif').all()
        
        alertes_envoyees = 0
        
        # Récupérer les administrateurs de l'agence pour les alertes
        admins = User.query.filter_by(agence_id=agence_id, role='admin').all()
        admin_ids = [admin.id for admin in admins]
        
        for contrat in contrats_actifs:
            # Déterminer la date du dernier paiement attendu
            aujourd_hui = datetime.utcnow()
            jour_paiement = contrat.jour_paiement or 1
            
            # Calculer la date du dernier paiement attendu
            if aujourd_hui.day >= jour_paiement:
                # Le paiement était attendu ce mois-ci
                date_attendue = aujourd_hui.replace(day=jour_paiement, hour=0, minute=0, second=0, microsecond=0)
            else:
                # Le paiement était attendu le mois précédent
                if aujourd_hui.month == 1:
                    # Janvier, donc le mois précédent est décembre de l'année précédente
                    date_attendue = aujourd_hui.replace(year=aujourd_hui.year-1, month=12, day=jour_paiement, 
                                                      hour=0, minute=0, second=0, microsecond=0)
                else:
                    # Mois précédent de la même année
                    date_attendue = aujourd_hui.replace(month=aujourd_hui.month-1, day=jour_paiement, 
                                                      hour=0, minute=0, second=0, microsecond=0)
            
            # Vérifier si la date attendue est dépassée de plus de jours_alerte
            if date_attendue < date_limite:
                # Vérifier s'il y a eu un paiement pour ce mois
                annee_mois = date_attendue.strftime('%Y-%m')
                paiement_effectue = Paiement.query.filter_by(
                    contrat_id=contrat.id,
                    agence_id=agence_id,
                    statut='validé'
                ).filter(
                    Paiement.date_paiement >= date_attendue,
                    Paiement.date_paiement < aujourd_hui
                ).first()
                
                if not paiement_effectue:
                    # Récupérer les informations sur le bien et le locataire
                    bien = Bien.query.get(contrat.bien_id) if contrat.bien_id else None
                    locataire = Locataire.query.get(contrat.locataire_id) if contrat.locataire_id else None
                    
                    bien_info = f"{bien.nom} ({bien.adresse})" if bien else "Bien inconnu"
                    locataire_info = f"{locataire.prenom} {locataire.nom}" if locataire else "Locataire inconnu"
                    
                    jours_de_retard = (aujourd_hui - date_attendue).days
                    
                    # Créer une alerte pour les administrateurs
                    for admin_id in admin_ids:
                        NotificationService.create_notification(
                            user_id=admin_id,
                            titre="Paiement en retard",
                            contenu=f"Le paiement pour {bien_info} loué à {locataire_info} est en retard de {jours_de_retard} jours",
                            type="alerte",
                            lien=f"/contrats/{contrat.id}/paiements",
                            agence_id=agence_id
                        )
                        alertes_envoyees += 1
        
        return alertes_envoyees
    
    @staticmethod
    def verifier_taches_en_retard(agence_id):
        """Vérifie les tâches en retard et envoie des alertes"""
        aujourd_hui = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
        
        # Récupérer les tâches en retard
        taches = Tache.query.filter_by(agence_id=agence_id, statut='en_cours')\
            .filter(Tache.date_echeance < aujourd_hui)\
            .all()
            
        alertes_envoyees = 0
        
        for tache in taches:
            # Envoyer une alerte à l'utilisateur assigné
            if tache.utilisateur_id:
                jours_de_retard = (aujourd_hui - tache.date_echeance.replace(hour=0, minute=0, second=0, microsecond=0)).days
                
                NotificationService.create_notification(
                    user_id=tache.utilisateur_id,
                    titre="Tâche en retard",
                    contenu=f"La tâche '{tache.titre}' est en retard de {jours_de_retard} jours",
                    type="alerte",
                    lien=f"/taches/{tache.id}",
                    agence_id=agence_id
                )
                alertes_envoyees += 1
                
        return alertes_envoyees
    
    @staticmethod
    def verifier_biens_inoccupes(agence_id, jours_inoccupe=30):
        """Vérifie les biens inoccupés depuis longtemps et envoie des alertes"""
        # Récupérer le paramètre de jours d'inoccupation pour alerte
        try:
            jours_alerte = int(ParametreService.get_valeur_parametre(
                'alerte_bien_inoccupe', 
                agence_id, 
                str(jours_inoccupe)
            ))
        except (ValueError, TypeError):
            jours_alerte = jours_inoccupe
            
        date_limite = datetime.utcnow() - timedelta(days=jours_alerte)
        
        # Récupérer les biens disponibles
        biens = Bien.query.filter_by(agence_id=agence_id, statut='disponible').all()
        
        alertes_envoyees = 0
        
        # Récupérer les administrateurs de l'agence pour les alertes
        admins = User.query.filter_by(agence_id=agence_id, role='admin').all()
        admin_ids = [admin.id for admin in admins]
        
        for bien in biens:
            # Vérifier si le bien a un contrat récent
            contrat_recent = Contrat.query.filter_by(bien_id=bien.id, agence_id=agence_id)\
                .filter(Contrat.date_fin > date_limite)\
                .first()
                
            if not contrat_recent:
                # Récupérer les informations sur le bailleur
                bailleur = Bailleur.query.get(bien.bailleur_id) if bien.bailleur_id else None
                bailleur_info = f"{bailleur.prenom} {bailleur.nom}" if bailleur else "Bailleur inconnu"
                
                # Calculer le nombre de jours d'inoccupation
                jours_inoccupe_reel = (datetime.utcnow() - bien.date_modification).days if bien.date_modification else jours_alerte
                
                # Créer une alerte pour les administrateurs
                for admin_id in admin_ids:
                    NotificationService.create_notification(
                        user_id=admin_id,
                        titre="Bien inoccupé",
                        contenu=f"Le bien {bien.nom} ({bien.adresse}) appartenant à {bailleur_info} est inoccupé depuis {jours_inoccupe_reel} jours",
                        type="alerte",
                        lien=f"/biens/{bien.id}",
                        agence_id=agence_id
                    )
                    alertes_envoyees += 1
                    
        return alertes_envoyees
    
    @staticmethod
    def verifier_toutes_alertes(agence_id):
        """Vérifie toutes les alertes possibles et retourne le nombre total d'alertes envoyées"""
        total_alertes = 0
        
        # Vérifier les contrats expirant bientôt
        total_alertes += AlerteService.verifier_contrats_expiration(agence_id)
        
        # Vérifier les paiements en retard
        total_alertes += AlerteService.verifier_paiements_en_retard(agence_id)
        
        # Vérifier les tâches en retard
        total_alertes += AlerteService.verifier_taches_en_retard(agence_id)
        
        # Vérifier les biens inoccupés
        total_alertes += AlerteService.verifier_biens_inoccupes(agence_id)
        
        return total_alertes