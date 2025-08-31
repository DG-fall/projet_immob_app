from app.models import Notification, User
from app import db
from datetime import datetime

class NotificationService:
    @staticmethod
    def get_all_notifications(user_id, agence_id):
        """Récupère toutes les notifications d'un utilisateur pour une agence"""
        return Notification.query.filter_by(user_id=user_id, agence_id=agence_id).order_by(Notification.date_creation.desc()).all()
    
    @staticmethod
    def get_unread_notifications(user_id, agence_id):
        """Récupère les notifications non lues d'un utilisateur pour une agence"""
        return Notification.query.filter_by(user_id=user_id, agence_id=agence_id, lue=False).order_by(Notification.date_creation.desc()).all()
    
    @staticmethod
    def get_notification_by_id(notification_id, user_id, agence_id):
        """Récupère une notification par son ID et vérifie qu'elle appartient à l'utilisateur et à l'agence"""
        return Notification.query.filter_by(id=notification_id, user_id=user_id, agence_id=agence_id).first()
    
    @staticmethod
    def create_notification(user_id, agence_id, titre, message, type_notification="info", lien=None):
        """Crée une nouvelle notification"""
        # Vérification que l'utilisateur existe
        user = User.query.filter_by(id=user_id).first()
        if not user:
            return None, "User not found"
            
        # Création de la notification
        new_notification = Notification(
            user_id=user_id,
            agence_id=agence_id,
            titre=titre,
            message=message,
            type_notification=type_notification,
            lien=lien,
            lue=False,
            date_creation=datetime.utcnow()
        )
        
        db.session.add(new_notification)
        db.session.commit()
        
        return new_notification, None
    
    @staticmethod
    def mark_as_read(notification_id, user_id, agence_id):
        """Marque une notification comme lue"""
        notification = NotificationService.get_notification_by_id(notification_id, user_id, agence_id)
        
        if not notification:
            return False, "Notification not found or not associated with this user/agency"
            
        notification.lue = True
        notification.date_lecture = datetime.utcnow()
        
        db.session.commit()
        
        return True, None
    
    @staticmethod
    def mark_all_as_read(user_id, agence_id):
        """Marque toutes les notifications d'un utilisateur comme lues"""
        notifications = NotificationService.get_unread_notifications(user_id, agence_id)
        
        if not notifications:
            return False, "No unread notifications found"
            
        for notification in notifications:
            notification.lue = True
            notification.date_lecture = datetime.utcnow()
        
        db.session.commit()
        
        return True, None
    
    @staticmethod
    def delete_notification(notification_id, user_id, agence_id):
        """Supprime une notification"""
        notification = NotificationService.get_notification_by_id(notification_id, user_id, agence_id)
        
        if not notification:
            return False, "Notification not found or not associated with this user/agency"
            
        db.session.delete(notification)
        db.session.commit()
        
        return True, None
    
    @staticmethod
    def create_system_notification(agence_id, titre, message, type_notification="system", lien=None):
        """Crée une notification système pour tous les utilisateurs d'une agence"""
        # Récupération de tous les utilisateurs de l'agence
        users = User.query.filter_by(agence_id=agence_id).all()
        
        if not users:
            return False, "No users found for this agency"
            
        # Création d'une notification pour chaque utilisateur
        for user in users:
            NotificationService.create_notification(
                user_id=user.id,
                agence_id=agence_id,
                titre=titre,
                message=message,
                type_notification=type_notification,
                lien=lien
            )
        
        return True, None
    
    @staticmethod
    def create_alert_notification(agence_id, titre, message, type_notification="alert", lien=None):
        """Crée une notification d'alerte pour les administrateurs d'une agence"""
        # Récupération des administrateurs de l'agence
        admins = User.query.filter_by(agence_id=agence_id, role='admin').all()
        
        if not admins:
            return False, "No administrators found for this agency"
            
        # Création d'une notification pour chaque administrateur
        for admin in admins:
            NotificationService.create_notification(
                user_id=admin.id,
                agence_id=agence_id,
                titre=titre,
                message=message,
                type_notification=type_notification,
                lien=lien
            )
        
        return True, None