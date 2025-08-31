from datetime import datetime, timedelta
from app.models import Evenement, User, Agence, Contrat, Bien, Bailleur, Locataire
from app import db
from app.services.notification_service import NotificationService
from app.services.tache_service import TacheService

class CalendrierService:
    @staticmethod
    def get_all_evenements(agence_id, user_id=None, date_debut=None, date_fin=None, type_evenement=None):
        """Récupère tous les événements pour une agence, avec filtres optionnels"""
        query = Evenement.query.filter_by(agence_id=agence_id)
        
        # Filtrer par utilisateur si spécifié
        if user_id:
            query = query.filter_by(utilisateur_id=user_id)
            
        # Filtrer par plage de dates si spécifiée
        if date_debut:
            query = query.filter(Evenement.date_debut >= date_debut)
        if date_fin:
            query = query.filter(Evenement.date_fin <= date_fin)
            
        # Filtrer par type d'événement si spécifié
        if type_evenement:
            query = query.filter_by(type=type_evenement)
            
        # Trier par date de début
        query = query.order_by(Evenement.date_debut)
        
        evenements = query.all()
        return evenements
    
    @staticmethod
    def get_evenement_by_id(evenement_id, agence_id):
        """Récupère un événement par son ID, en vérifiant qu'il appartient à l'agence"""
        evenement = Evenement.query.filter_by(id=evenement_id, agence_id=agence_id).first()
        return evenement
    
    @staticmethod
    def create_evenement(titre, description, date_debut, date_fin, type_evenement, agence_id, 
                         utilisateur_id=None, bien_id=None, bailleur_id=None, locataire_id=None, 
                         contrat_id=None, couleur=None, rappel=None, journee_entiere=False):
        """Crée un nouvel événement"""
        # Vérifier que l'agence existe
        agence = Agence.query.get(agence_id)
        if not agence:
            return None, "L'agence spécifiée n'existe pas"
            
        # Vérifier que l'utilisateur existe et appartient à l'agence si spécifié
        if utilisateur_id:
            utilisateur = User.query.filter_by(id=utilisateur_id).first()
            if not utilisateur or utilisateur.agence_id != agence_id:
                return None, "L'utilisateur n'existe pas ou n'appartient pas à cette agence"
                
        # Vérifier que le bien existe et appartient à l'agence si spécifié
        if bien_id:
            bien = Bien.query.filter_by(id=bien_id, agence_id=agence_id).first()
            if not bien:
                return None, "Le bien n'existe pas ou n'appartient pas à cette agence"
                
        # Vérifier que le bailleur existe et appartient à l'agence si spécifié
        if bailleur_id:
            bailleur = Bailleur.query.filter_by(id=bailleur_id, agence_id=agence_id).first()
            if not bailleur:
                return None, "Le bailleur n'existe pas ou n'appartient pas à cette agence"
                
        # Vérifier que le locataire existe et appartient à l'agence si spécifié
        if locataire_id:
            locataire = Locataire.query.filter_by(id=locataire_id, agence_id=agence_id).first()
            if not locataire:
                return None, "Le locataire n'existe pas ou n'appartient pas à cette agence"
                
        # Vérifier que le contrat existe et appartient à l'agence si spécifié
        if contrat_id:
            contrat = Contrat.query.filter_by(id=contrat_id, agence_id=agence_id).first()
            if not contrat:
                return None, "Le contrat n'existe pas ou n'appartient pas à cette agence"
                
        # Créer l'événement
        evenement = Evenement(
            titre=titre,
            description=description,
            date_debut=date_debut,
            date_fin=date_fin,
            type=type_evenement,
            utilisateur_id=utilisateur_id,
            bien_id=bien_id,
            bailleur_id=bailleur_id,
            locataire_id=locataire_id,
            contrat_id=contrat_id,
            couleur=couleur,
            rappel=rappel,
            journee_entiere=journee_entiere,
            agence_id=agence_id
        )
        
        db.session.add(evenement)
        db.session.commit()
        
        # Créer une tâche associée si c'est un événement de type rendez-vous ou visite
        if type_evenement in ['rendez-vous', 'visite']:
            TacheService.create_tache(
                titre=f"{type_evenement.capitalize()}: {titre}",
                description=description,
                date_echeance=date_debut,
                priorite="moyenne",
                statut="en_cours",
                utilisateur_id=utilisateur_id,
                bien_id=bien_id,
                bailleur_id=bailleur_id,
                locataire_id=locataire_id,
                contrat_id=contrat_id,
                agence_id=agence_id
            )
        
        # Créer une notification pour l'utilisateur assigné
        if utilisateur_id:
            NotificationService.create_notification(
                user_id=utilisateur_id,
                titre="Nouvel événement",
                contenu=f"Vous avez un nouvel événement: {titre} le {date_debut.strftime('%d/%m/%Y à %H:%M')}",
                type="evenement",
                lien=f"/calendrier/{evenement.id}",
                agence_id=agence_id
            )
        
        return evenement, None
    
    @staticmethod
    def update_evenement(evenement_id, agence_id, **kwargs):
        """Met à jour un événement"""
        evenement = CalendrierService.get_evenement_by_id(evenement_id, agence_id)
        if not evenement:
            return None, "Événement non trouvé"
            
        # Vérifier les relations si elles sont mises à jour
        if 'utilisateur_id' in kwargs and kwargs['utilisateur_id']:
            utilisateur = User.query.filter_by(id=kwargs['utilisateur_id']).first()
            if not utilisateur or utilisateur.agence_id != agence_id:
                return None, "L'utilisateur n'existe pas ou n'appartient pas à cette agence"
                
        if 'bien_id' in kwargs and kwargs['bien_id']:
            bien = Bien.query.filter_by(id=kwargs['bien_id'], agence_id=agence_id).first()
            if not bien:
                return None, "Le bien n'existe pas ou n'appartient pas à cette agence"
                
        if 'bailleur_id' in kwargs and kwargs['bailleur_id']:
            bailleur = Bailleur.query.filter_by(id=kwargs['bailleur_id'], agence_id=agence_id).first()
            if not bailleur:
                return None, "Le bailleur n'existe pas ou n'appartient pas à cette agence"
                
        if 'locataire_id' in kwargs and kwargs['locataire_id']:
            locataire = Locataire.query.filter_by(id=kwargs['locataire_id'], agence_id=agence_id).first()
            if not locataire:
                return None, "Le locataire n'existe pas ou n'appartient pas à cette agence"
                
        if 'contrat_id' in kwargs and kwargs['contrat_id']:
            contrat = Contrat.query.filter_by(id=kwargs['contrat_id'], agence_id=agence_id).first()
            if not contrat:
                return None, "Le contrat n'existe pas ou n'appartient pas à cette agence"
        
        # Vérifier si l'utilisateur assigné a changé
        ancien_utilisateur_id = evenement.utilisateur_id
        nouvel_utilisateur_id = kwargs.get('utilisateur_id', ancien_utilisateur_id)
        
        # Mettre à jour les attributs de l'événement
        for key, value in kwargs.items():
            if hasattr(evenement, key):
                setattr(evenement, key, value)
                
        db.session.commit()
        
        # Si l'utilisateur assigné a changé, envoyer une notification au nouvel utilisateur
        if nouvel_utilisateur_id and nouvel_utilisateur_id != ancien_utilisateur_id:
            NotificationService.create_notification(
                user_id=nouvel_utilisateur_id,
                titre="Événement assigné",
                contenu=f"Vous avez été assigné à l'événement: {evenement.titre} le {evenement.date_debut.strftime('%d/%m/%Y à %H:%M')}",
                type="evenement",
                lien=f"/calendrier/{evenement.id}",
                agence_id=agence_id
            )
        
        return evenement, None
    
    @staticmethod
    def delete_evenement(evenement_id, agence_id):
        """Supprime un événement"""
        evenement = CalendrierService.get_evenement_by_id(evenement_id, agence_id)
        if not evenement:
            return False, "Événement non trouvé"
            
        db.session.delete(evenement)
        db.session.commit()
        
        return True, None
    
    @staticmethod
    def get_evenements_by_utilisateur(utilisateur_id, agence_id, date_debut=None, date_fin=None):
        """Récupère tous les événements pour un utilisateur spécifique"""
        query = Evenement.query.filter_by(utilisateur_id=utilisateur_id, agence_id=agence_id)
        
        # Filtrer par plage de dates si spécifiée
        if date_debut:
            query = query.filter(Evenement.date_debut >= date_debut)
        if date_fin:
            query = query.filter(Evenement.date_fin <= date_fin)
            
        query = query.order_by(Evenement.date_debut)
        evenements = query.all()
        
        return evenements
    
    @staticmethod
    def get_evenements_by_bien(bien_id, agence_id, date_debut=None, date_fin=None):
        """Récupère tous les événements pour un bien spécifique"""
        query = Evenement.query.filter_by(bien_id=bien_id, agence_id=agence_id)
        
        # Filtrer par plage de dates si spécifiée
        if date_debut:
            query = query.filter(Evenement.date_debut >= date_debut)
        if date_fin:
            query = query.filter(Evenement.date_fin <= date_fin)
            
        query = query.order_by(Evenement.date_debut)
        evenements = query.all()
        
        return evenements
    
    @staticmethod
    def get_evenements_by_bailleur(bailleur_id, agence_id, date_debut=None, date_fin=None):
        """Récupère tous les événements pour un bailleur spécifique"""
        query = Evenement.query.filter_by(bailleur_id=bailleur_id, agence_id=agence_id)
        
        # Filtrer par plage de dates si spécifiée
        if date_debut:
            query = query.filter(Evenement.date_debut >= date_debut)
        if date_fin:
            query = query.filter(Evenement.date_fin <= date_fin)
            
        query = query.order_by(Evenement.date_debut)
        evenements = query.all()
        
        return evenements
    
    @staticmethod
    def get_evenements_by_locataire(locataire_id, agence_id, date_debut=None, date_fin=None):
        """Récupère tous les événements pour un locataire spécifique"""
        query = Evenement.query.filter_by(locataire_id=locataire_id, agence_id=agence_id)
        
        # Filtrer par plage de dates si spécifiée
        if date_debut:
            query = query.filter(Evenement.date_debut >= date_debut)
        if date_fin:
            query = query.filter(Evenement.date_fin <= date_fin)
            
        query = query.order_by(Evenement.date_debut)
        evenements = query.all()
        
        return evenements
    
    @staticmethod
    def get_evenements_by_contrat(contrat_id, agence_id, date_debut=None, date_fin=None):
        """Récupère tous les événements pour un contrat spécifique"""
        query = Evenement.query.filter_by(contrat_id=contrat_id, agence_id=agence_id)
        
        # Filtrer par plage de dates si spécifiée
        if date_debut:
            query = query.filter(Evenement.date_debut >= date_debut)
        if date_fin:
            query = query.filter(Evenement.date_fin <= date_fin)
            
        query = query.order_by(Evenement.date_debut)
        evenements = query.all()
        
        return evenements
    
    @staticmethod
    def get_evenements_a_venir(agence_id, jours=7, utilisateur_id=None):
        """Récupère les événements à venir dans les prochains jours"""
        date_debut = datetime.utcnow()
        date_fin = date_debut + timedelta(days=jours)
        
        query = Evenement.query.filter_by(agence_id=agence_id)
        query = query.filter(Evenement.date_debut >= date_debut, Evenement.date_debut <= date_fin)
        
        if utilisateur_id:
            query = query.filter_by(utilisateur_id=utilisateur_id)
            
        query = query.order_by(Evenement.date_debut)
        evenements = query.all()
        
        return evenements
    
    @staticmethod
    def verifier_rappels_dus(agence_id):
        """Vérifie les rappels d'événements dus et envoie des notifications"""
        maintenant = datetime.utcnow()
        
        # Récupérer les événements avec rappel qui n'ont pas encore commencé
        evenements = Evenement.query.filter_by(agence_id=agence_id)\
            .filter(Evenement.date_debut > maintenant)\
            .filter(Evenement.rappel.isnot(None))\
            .all()
        
        notifications_envoyees = 0
        
        for evenement in evenements:
            # Calculer le moment du rappel
            if evenement.rappel == 'jour':
                moment_rappel = evenement.date_debut - timedelta(days=1)
            elif evenement.rappel == 'heure':
                moment_rappel = evenement.date_debut - timedelta(hours=1)
            elif evenement.rappel == '30min':
                moment_rappel = evenement.date_debut - timedelta(minutes=30)
            elif evenement.rappel == '15min':
                moment_rappel = evenement.date_debut - timedelta(minutes=15)
            else:
                continue
                
            # Vérifier si le moment du rappel est passé mais pas plus de 5 minutes
            if moment_rappel <= maintenant and moment_rappel >= maintenant - timedelta(minutes=5):
                # Envoyer une notification à l'utilisateur assigné
                if evenement.utilisateur_id:
                    NotificationService.create_notification(
                        user_id=evenement.utilisateur_id,
                        titre="Rappel d'événement",
                        contenu=f"Rappel: {evenement.titre} commence le {evenement.date_debut.strftime('%d/%m/%Y à %H:%M')}",
                        type="rappel",
                        lien=f"/calendrier/{evenement.id}",
                        agence_id=agence_id
                    )
                    notifications_envoyees += 1
        
        return notifications_envoyees
    
    @staticmethod
    def generer_evenements_recurrents(evenement_id, agence_id, frequence, nombre_occurrences):
        """Génère des événements récurrents à partir d'un événement existant"""
        evenement_source = CalendrierService.get_evenement_by_id(evenement_id, agence_id)
        if not evenement_source:
            return None, "Événement source non trouvé"
            
        evenements_crees = []
        
        # Calculer l'intervalle entre les occurrences
        if frequence == 'quotidien':
            delta = timedelta(days=1)
        elif frequence == 'hebdomadaire':
            delta = timedelta(weeks=1)
        elif frequence == 'mensuel':
            # Pour mensuel, on utilise le même jour du mois suivant
            # Cela nécessite un traitement spécial
            delta = None
        elif frequence == 'annuel':
            # Pour annuel, on utilise le même jour et mois de l'année suivante
            delta = None
        else:
            return None, "Fréquence non valide"
        
        # Date de début et fin de l'événement source
        date_debut_source = evenement_source.date_debut
        date_fin_source = evenement_source.date_fin
        duree = date_fin_source - date_debut_source
        
        for i in range(1, nombre_occurrences + 1):
            if frequence == 'mensuel':
                # Pour mensuel, ajouter un mois à la date
                nouvelle_date_debut = date_debut_source.replace(
                    year=date_debut_source.year + ((date_debut_source.month + i - 1) // 12),
                    month=((date_debut_source.month + i - 1) % 12) + 1
                )
                # Gérer le cas où le jour n'existe pas dans le mois (ex: 31 février)
                while True:
                    try:
                        nouvelle_date_debut = nouvelle_date_debut.replace(day=date_debut_source.day)
                        break
                    except ValueError:
                        # Si le jour n'existe pas, on prend le dernier jour du mois
                        date_debut_source = date_debut_source.replace(day=date_debut_source.day - 1)
            elif frequence == 'annuel':
                # Pour annuel, ajouter une année à la date
                nouvelle_date_debut = date_debut_source.replace(year=date_debut_source.year + i)
                # Gérer le cas du 29 février pour les années non bissextiles
                if date_debut_source.month == 2 and date_debut_source.day == 29:
                    try:
                        nouvelle_date_debut = nouvelle_date_debut.replace(day=29)
                    except ValueError:
                        nouvelle_date_debut = nouvelle_date_debut.replace(day=28)
            else:
                # Pour quotidien et hebdomadaire, utiliser le delta calculé
                nouvelle_date_debut = date_debut_source + (delta * i)
                
            nouvelle_date_fin = nouvelle_date_debut + duree
            
            # Créer le nouvel événement
            nouvel_evenement, erreur = CalendrierService.create_evenement(
                titre=evenement_source.titre,
                description=evenement_source.description,
                date_debut=nouvelle_date_debut,
                date_fin=nouvelle_date_fin,
                type_evenement=evenement_source.type,
                agence_id=agence_id,
                utilisateur_id=evenement_source.utilisateur_id,
                bien_id=evenement_source.bien_id,
                bailleur_id=evenement_source.bailleur_id,
                locataire_id=evenement_source.locataire_id,
                contrat_id=evenement_source.contrat_id,
                couleur=evenement_source.couleur,
                rappel=evenement_source.rappel,
                journee_entiere=evenement_source.journee_entiere
            )
            
            if nouvel_evenement:
                evenements_crees.append(nouvel_evenement)
            
        return evenements_crees, None