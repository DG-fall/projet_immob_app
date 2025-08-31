from app.models import Tache, User, Bien, Bailleur, Locataire, Contrat
from app import db
from datetime import datetime, timedelta
from .notification_service import NotificationService

class TacheService:
    @staticmethod
    def get_all_taches(agence_id):
        """Récupère toutes les tâches d'une agence"""
        return Tache.query.filter_by(agence_id=agence_id).order_by(Tache.date_echeance).all()
    
    @staticmethod
    def get_tache_by_id(tache_id, agence_id):
        """Récupère une tâche par son ID et vérifie qu'elle appartient à l'agence"""
        return Tache.query.filter_by(id=tache_id, agence_id=agence_id).first()
    
    @staticmethod
    def create_tache(data, agence_id):
        """Crée une nouvelle tâche"""
        # Vérification des données associées si nécessaire
        if data.get('utilisateur_id'):
            user = User.query.filter_by(id=data['utilisateur_id'], agence_id=agence_id).first()
            if not user:
                return None, "User not found or not associated with this agency"
                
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
        
        # Création de la tâche
        new_tache = Tache(
            agence_id=agence_id,
            titre=data['titre'],
            description=data.get('description'),
            priorite=data.get('priorite', 'normale'),
            statut=data.get('statut', 'à faire'),
            date_echeance=data.get('date_echeance'),
            date_rappel=data.get('date_rappel'),
            utilisateur_id=data.get('utilisateur_id'),
            bien_id=data.get('bien_id'),
            bailleur_id=data.get('bailleur_id'),
            locataire_id=data.get('locataire_id'),
            contrat_id=data.get('contrat_id'),
            date_creation=datetime.utcnow()
        )
        
        db.session.add(new_tache)
        db.session.commit()
        
        # Si un utilisateur est assigné, créer une notification
        if data.get('utilisateur_id'):
            NotificationService.create_notification(
                user_id=data['utilisateur_id'],
                agence_id=agence_id,
                titre="Nouvelle tâche assignée",
                message=f"Vous avez été assigné à la tâche: {data['titre']}",
                type_notification="task",
                lien=f"/taches/{new_tache.id}"
            )
        
        return new_tache, None
    
    @staticmethod
    def update_tache(tache_id, data, agence_id):
        """Met à jour les informations d'une tâche"""
        tache = TacheService.get_tache_by_id(tache_id, agence_id)
        
        if not tache:
            return None, "Task not found or not associated with this agency"
            
        # Vérification des données associées si nécessaire
        if data.get('utilisateur_id'):
            user = User.query.filter_by(id=data['utilisateur_id'], agence_id=agence_id).first()
            if not user:
                return None, "User not found or not associated with this agency"
                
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
        
        # Vérifier si l'utilisateur assigné a changé
        ancien_utilisateur_id = tache.utilisateur_id
        nouvel_utilisateur_id = data.get('utilisateur_id')
        
        # Mise à jour des champs
        if 'titre' in data:
            tache.titre = data['titre']
        if 'description' in data:
            tache.description = data['description']
        if 'priorite' in data:
            tache.priorite = data['priorite']
        if 'statut' in data:
            tache.statut = data['statut']
            # Si la tâche est marquée comme terminée, enregistrer la date de complétion
            if data['statut'] == 'terminée' and not tache.date_completion:
                tache.date_completion = datetime.utcnow()
        if 'date_echeance' in data:
            tache.date_echeance = data['date_echeance']
        if 'date_rappel' in data:
            tache.date_rappel = data['date_rappel']
        if 'utilisateur_id' in data:
            tache.utilisateur_id = data['utilisateur_id']
        if 'bien_id' in data:
            tache.bien_id = data['bien_id']
        if 'bailleur_id' in data:
            tache.bailleur_id = data['bailleur_id']
        if 'locataire_id' in data:
            tache.locataire_id = data['locataire_id']
        if 'contrat_id' in data:
            tache.contrat_id = data['contrat_id']
            
        db.session.commit()
        
        # Si l'utilisateur assigné a changé, créer une notification pour le nouvel utilisateur
        if nouvel_utilisateur_id and nouvel_utilisateur_id != ancien_utilisateur_id:
            NotificationService.create_notification(
                user_id=nouvel_utilisateur_id,
                agence_id=agence_id,
                titre="Tâche assignée",
                message=f"Vous avez été assigné à la tâche: {tache.titre}",
                type_notification="task",
                lien=f"/taches/{tache.id}"
            )
        
        return tache, None
    
    @staticmethod
    def delete_tache(tache_id, agence_id):
        """Supprime une tâche"""
        tache = TacheService.get_tache_by_id(tache_id, agence_id)
        
        if not tache:
            return False, "Task not found or not associated with this agency"
            
        db.session.delete(tache)
        db.session.commit()
        
        return True, None
    
    @staticmethod
    def get_taches_by_utilisateur(utilisateur_id, agence_id):
        """Récupère toutes les tâches d'un utilisateur"""
        return Tache.query.filter_by(utilisateur_id=utilisateur_id, agence_id=agence_id).order_by(Tache.date_echeance).all()
    
    @staticmethod
    def get_taches_by_bien(bien_id, agence_id):
        """Récupère toutes les tâches d'un bien"""
        return Tache.query.filter_by(bien_id=bien_id, agence_id=agence_id).order_by(Tache.date_echeance).all()
    
    @staticmethod
    def get_taches_by_bailleur(bailleur_id, agence_id):
        """Récupère toutes les tâches d'un bailleur"""
        return Tache.query.filter_by(bailleur_id=bailleur_id, agence_id=agence_id).order_by(Tache.date_echeance).all()
    
    @staticmethod
    def get_taches_by_locataire(locataire_id, agence_id):
        """Récupère toutes les tâches d'un locataire"""
        return Tache.query.filter_by(locataire_id=locataire_id, agence_id=agence_id).order_by(Tache.date_echeance).all()
    
    @staticmethod
    def get_taches_by_contrat(contrat_id, agence_id):
        """Récupère toutes les tâches d'un contrat"""
        return Tache.query.filter_by(contrat_id=contrat_id, agence_id=agence_id).order_by(Tache.date_echeance).all()
    
    @staticmethod
    def get_taches_by_statut(statut, agence_id):
        """Récupère toutes les tâches d'un statut spécifique"""
        return Tache.query.filter_by(statut=statut, agence_id=agence_id).order_by(Tache.date_echeance).all()
    
    @staticmethod
    def get_taches_by_priorite(priorite, agence_id):
        """Récupère toutes les tâches d'une priorité spécifique"""
        return Tache.query.filter_by(priorite=priorite, agence_id=agence_id).order_by(Tache.date_echeance).all()
    
    @staticmethod
    def get_taches_a_echeance(jours, agence_id):
        """Récupère toutes les tâches dont l'échéance est dans les X prochains jours"""
        date_limite = datetime.utcnow() + timedelta(days=jours)
        return Tache.query.filter(
            Tache.agence_id == agence_id,
            Tache.date_echeance <= date_limite,
            Tache.statut != 'terminée'
        ).order_by(Tache.date_echeance).all()
    
    @staticmethod
    def get_taches_en_retard(agence_id):
        """Récupère toutes les tâches en retard"""
        aujourd_hui = datetime.utcnow().date()
        return Tache.query.filter(
            Tache.agence_id == agence_id,
            Tache.date_echeance < aujourd_hui,
            Tache.statut != 'terminée'
        ).order_by(Tache.date_echeance).all()
    
    @staticmethod
    def marquer_comme_terminee(tache_id, agence_id):
        """Marque une tâche comme terminée"""
        tache = TacheService.get_tache_by_id(tache_id, agence_id)
        
        if not tache:
            return False, "Task not found or not associated with this agency"
            
        tache.statut = 'terminée'
        tache.date_completion = datetime.utcnow()
        
        db.session.commit()
        
        return True, None
    
    @staticmethod
    def verifier_rappels_dus():
        """Vérifie les tâches dont le rappel est dû et envoie des notifications"""
        aujourd_hui = datetime.utcnow().date()
        taches_rappel = Tache.query.filter(
            Tache.date_rappel == aujourd_hui,
            Tache.statut != 'terminée'
        ).all()
        
        for tache in taches_rappel:
            if tache.utilisateur_id:
                NotificationService.create_notification(
                    user_id=tache.utilisateur_id,
                    agence_id=tache.agence_id,
                    titre="Rappel de tâche",
                    message=f"Rappel pour la tâche: {tache.titre}",
                    type_notification="reminder",
                    lien=f"/taches/{tache.id}"
                )
        
        return len(taches_rappel)