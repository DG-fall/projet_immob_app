from datetime import datetime
from app.models import Message, User, Agence
from app import db
from app.services.notification_service import NotificationService

class MessageService:
    @staticmethod
    def get_all_messages(agence_id, user_id=None, conversation_id=None, limit=50, offset=0):
        """Récupère tous les messages pour une agence, avec filtres optionnels"""
        query = Message.query.filter_by(agence_id=agence_id)
        
        # Filtrer par utilisateur si spécifié
        if user_id:
            query = query.filter(
                (Message.expediteur_id == user_id) | 
                (Message.destinataire_id == user_id)
            )
            
        # Filtrer par conversation si spécifiée
        if conversation_id:
            query = query.filter_by(conversation_id=conversation_id)
            
        # Trier par date d'envoi (plus récent en premier)
        query = query.order_by(Message.date_envoi.desc())
        
        # Appliquer la pagination
        messages = query.limit(limit).offset(offset).all()
        
        return messages
    
    @staticmethod
    def get_message_by_id(message_id, agence_id):
        """Récupère un message par son ID, en vérifiant qu'il appartient à l'agence"""
        message = Message.query.filter_by(id=message_id, agence_id=agence_id).first()
        return message
    
    @staticmethod
    def create_message(expediteur_id, destinataire_id, contenu, agence_id, conversation_id=None, piece_jointe_url=None):
        """Crée un nouveau message"""
        # Vérifier que l'expéditeur existe et appartient à l'agence
        expediteur = User.query.filter_by(id=expediteur_id).first()
        if not expediteur or expediteur.agence_id != agence_id:
            return None, "L'expéditeur n'existe pas ou n'appartient pas à cette agence"
            
        # Vérifier que le destinataire existe et appartient à l'agence
        destinataire = User.query.filter_by(id=destinataire_id).first()
        if not destinataire or destinataire.agence_id != agence_id:
            return None, "Le destinataire n'existe pas ou n'appartient pas à cette agence"
            
        # Créer le message
        message = Message(
            expediteur_id=expediteur_id,
            destinataire_id=destinataire_id,
            contenu=contenu,
            date_envoi=datetime.utcnow(),
            lu=False,
            conversation_id=conversation_id,
            piece_jointe_url=piece_jointe_url,
            agence_id=agence_id
        )
        
        db.session.add(message)
        db.session.commit()
        
        # Créer une notification pour le destinataire
        NotificationService.create_notification(
            user_id=destinataire_id,
            titre="Nouveau message",
            contenu=f"Vous avez reçu un nouveau message de {expediteur.prenom} {expediteur.nom}",
            type="message",
            lien=f"/messages/{message.id}",
            agence_id=agence_id
        )
        
        return message, None
    
    @staticmethod
    def mark_as_read(message_id, agence_id):
        """Marque un message comme lu"""
        message = MessageService.get_message_by_id(message_id, agence_id)
        if not message:
            return False, "Message non trouvé"
            
        message.lu = True
        message.date_lecture = datetime.utcnow()
        db.session.commit()
        
        return True, None
    
    @staticmethod
    def mark_conversation_as_read(conversation_id, user_id, agence_id):
        """Marque tous les messages d'une conversation comme lus pour un utilisateur"""
        messages = Message.query.filter_by(
            conversation_id=conversation_id,
            destinataire_id=user_id,
            agence_id=agence_id,
            lu=False
        ).all()
        
        for message in messages:
            message.lu = True
            message.date_lecture = datetime.utcnow()
            
        db.session.commit()
        
        return True, None
    
    @staticmethod
    def delete_message(message_id, user_id, agence_id):
        """Supprime un message (uniquement si l'utilisateur est l'expéditeur)"""
        message = MessageService.get_message_by_id(message_id, agence_id)
        if not message:
            return False, "Message non trouvé"
            
        # Vérifier que l'utilisateur est l'expéditeur du message
        if message.expediteur_id != user_id:
            return False, "Vous n'êtes pas autorisé à supprimer ce message"
            
        db.session.delete(message)
        db.session.commit()
        
        return True, None
    
    @staticmethod
    def get_conversations(user_id, agence_id, limit=20, offset=0):
        """Récupère les conversations d'un utilisateur"""
        # Récupérer les IDs des utilisateurs avec qui l'utilisateur a échangé des messages
        sent_to_users = db.session.query(Message.destinataire_id.distinct()).filter_by(
            expediteur_id=user_id, agence_id=agence_id
        ).all()
        
        received_from_users = db.session.query(Message.expediteur_id.distinct()).filter_by(
            destinataire_id=user_id, agence_id=agence_id
        ).all()
        
        # Combiner et dédupliquer les IDs
        contact_ids = set([user_id[0] for user_id in sent_to_users] + [user_id[0] for user_id in received_from_users])
        
        conversations = []
        for contact_id in contact_ids:
            # Récupérer le dernier message échangé avec ce contact
            last_message = Message.query.filter(
                ((Message.expediteur_id == user_id) & (Message.destinataire_id == contact_id)) |
                ((Message.expediteur_id == contact_id) & (Message.destinataire_id == user_id)),
                Message.agence_id == agence_id
            ).order_by(Message.date_envoi.desc()).first()
            
            if last_message:
                # Récupérer les informations sur le contact
                contact = User.query.get(contact_id)
                
                # Compter les messages non lus
                unread_count = Message.query.filter_by(
                    expediteur_id=contact_id,
                    destinataire_id=user_id,
                    agence_id=agence_id,
                    lu=False
                ).count()
                
                conversations.append({
                    'contact_id': contact_id,
                    'contact_nom': f"{contact.prenom} {contact.nom}" if contact else "Utilisateur inconnu",
                    'dernier_message': last_message.contenu,
                    'date_dernier_message': last_message.date_envoi,
                    'non_lus': unread_count
                })
        
        # Trier les conversations par date du dernier message (plus récent en premier)
        conversations.sort(key=lambda x: x['date_dernier_message'], reverse=True)
        
        # Appliquer la pagination
        paginated_conversations = conversations[offset:offset+limit]
        
        return paginated_conversations
    
    @staticmethod
    def get_unread_count(user_id, agence_id):
        """Récupère le nombre de messages non lus pour un utilisateur"""
        count = Message.query.filter_by(
            destinataire_id=user_id,
            agence_id=agence_id,
            lu=False
        ).count()
        
        return count
    
    @staticmethod
    def search_messages(user_id, agence_id, query_text, limit=50, offset=0):
        """Recherche des messages contenant le texte spécifié"""
        messages = Message.query.filter(
            ((Message.expediteur_id == user_id) | (Message.destinataire_id == user_id)),
            Message.agence_id == agence_id,
            Message.contenu.ilike(f'%{query_text}%')
        ).order_by(Message.date_envoi.desc()).limit(limit).offset(offset).all()
        
        return messages