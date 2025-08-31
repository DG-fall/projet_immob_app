import os
import uuid
import logging
import shutil
from datetime import datetime
from werkzeug.utils import secure_filename
from PIL import Image, ExifTags
from io import BytesIO
import magic
from app.models import Media, Agence
from app import db
from flask import current_app as app
from app.services.parametre_service import ParametreService

logger = logging.getLogger(__name__)

class MediaService:
    TYPES_MEDIA = {
        'image': ['image/jpeg', 'image/png', 'image/gif', 'image/webp'],
        'document': ['application/pdf', 'application/msword', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
                    'application/vnd.ms-excel', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
                    'application/vnd.ms-powerpoint', 'application/vnd.openxmlformats-officedocument.presentationml.presentation',
                    'text/plain', 'text/csv'],
        'video': ['video/mp4', 'video/mpeg', 'video/quicktime', 'video/x-msvideo', 'video/webm'],
        'audio': ['audio/mpeg', 'audio/wav', 'audio/ogg', 'audio/mp4']
    }
    
    @staticmethod
    def get_media_by_id(media_id, agence_id):
        """Récupère un média par son ID"""
        try:
            media = Media.query.filter_by(id=media_id, agence_id=agence_id).first()
            if not media:
                return None, "Média non trouvé"
            
            return media, None
        except Exception as e:
            logger.error(f"Erreur lors de la récupération du média: {str(e)}")
            return None, f"Erreur lors de la récupération du média: {str(e)}"
    
    @staticmethod
    def get_medias_by_entity(entity_type, entity_id, agence_id):
        """Récupère tous les médias associés à une entité"""
        try:
            medias = Media.query.filter_by(
                entity_type=entity_type,
                entity_id=entity_id,
                agence_id=agence_id
            ).all()
            
            return medias, None
        except Exception as e:
            logger.error(f"Erreur lors de la récupération des médias: {str(e)}")
            return None, f"Erreur lors de la récupération des médias: {str(e)}"
    
    @staticmethod
    def upload_media(file, entity_type, entity_id, agence_id, titre=None, description=None, tags=None, is_public=False):
        """Télécharge un fichier média et l'associe à une entité"""
        try:
            # Vérifier que l'agence existe
            agence = Agence.query.get(agence_id)
            if not agence:
                return None, "Agence non trouvée"
            
            # Vérifier le type MIME du fichier
            mime_type = MediaService._get_mime_type(file)
            
            # Déterminer le type de média
            media_type = None
            for type_name, mime_types in MediaService.TYPES_MEDIA.items():
                if mime_type in mime_types:
                    media_type = type_name
                    break
            
            if not media_type:
                return None, f"Type de fichier non pris en charge: {mime_type}"
            
            # Générer un nom de fichier unique
            original_filename = secure_filename(file.filename)
            extension = os.path.splitext(original_filename)[1].lower()
            unique_filename = f"{uuid.uuid4().hex}{extension}"
            
            # Créer le chemin de stockage
            storage_path = MediaService._get_storage_path(agence_id, media_type)
            os.makedirs(storage_path, exist_ok=True)
            file_path = os.path.join(storage_path, unique_filename)
            
            # Enregistrer le fichier
            file.save(file_path)
            
            # Obtenir la taille du fichier
            file_size = os.path.getsize(file_path)
            
            # Traiter le fichier selon son type
            thumbnail_path = None
            metadata = {}
            dimensions = {}
            
            if media_type == 'image':
                # Créer une miniature et extraire les métadonnées
                thumbnail_path, dimensions, metadata = MediaService._process_image(file_path, storage_path, unique_filename)
            elif media_type == 'video':
                # Extraire une miniature et les métadonnées de la vidéo
                # Cette fonctionnalité nécessiterait une bibliothèque comme FFmpeg
                pass
            
            # Créer l'entrée dans la base de données
            nouveau_media = Media(
                titre=titre or original_filename,
                description=description or "",
                type=media_type,
                mime_type=mime_type,
                taille=file_size,
                nom_fichier=unique_filename,
                nom_original=original_filename,
                chemin=os.path.relpath(file_path, app.config['UPLOAD_FOLDER']),
                thumbnail=os.path.relpath(thumbnail_path, app.config['UPLOAD_FOLDER']) if thumbnail_path else None,
                metadata=metadata,
                dimensions=dimensions,
                tags=tags or [],
                est_public=is_public,
                entity_type=entity_type,
                entity_id=entity_id,
                agence_id=agence_id,
                date_creation=datetime.utcnow(),
                date_modification=datetime.utcnow()
            )
            
            db.session.add(nouveau_media)
            db.session.commit()
            
            return nouveau_media, None
        except Exception as e:
            db.session.rollback()
            logger.error(f"Erreur lors du téléchargement du média: {str(e)}")
            return None, f"Erreur lors du téléchargement du média: {str(e)}"
    
    @staticmethod
    def update_media(media_id, agence_id, titre=None, description=None, tags=None, is_public=None):
        """Met à jour les informations d'un média"""
        try:
            # Récupérer le média
            media = Media.query.filter_by(id=media_id, agence_id=agence_id).first()
            if not media:
                return None, "Média non trouvé"
            
            # Mettre à jour les champs
            if titre is not None:
                media.titre = titre
            if description is not None:
                media.description = description
            if tags is not None:
                media.tags = tags
            if is_public is not None:
                media.est_public = is_public
            
            media.date_modification = datetime.utcnow()
            
            db.session.commit()
            
            return media, None
        except Exception as e:
            db.session.rollback()
            logger.error(f"Erreur lors de la mise à jour du média: {str(e)}")
            return None, f"Erreur lors de la mise à jour du média: {str(e)}"
    
    @staticmethod
    def delete_media(media_id, agence_id):
        """Supprime un média"""
        try:
            # Récupérer le média
            media = Media.query.filter_by(id=media_id, agence_id=agence_id).first()
            if not media:
                return False, "Média non trouvé"
            
            # Supprimer les fichiers
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], media.chemin)
            if os.path.exists(file_path):
                os.remove(file_path)
            
            if media.thumbnail:
                thumbnail_path = os.path.join(app.config['UPLOAD_FOLDER'], media.thumbnail)
                if os.path.exists(thumbnail_path):
                    os.remove(thumbnail_path)
            
            # Supprimer l'entrée de la base de données
            db.session.delete(media)
            db.session.commit()
            
            return True, None
        except Exception as e:
            db.session.rollback()
            logger.error(f"Erreur lors de la suppression du média: {str(e)}")
            return False, f"Erreur lors de la suppression du média: {str(e)}"
    
    @staticmethod
    def search_media(agence_id, query=None, media_type=None, entity_type=None, entity_id=None, tags=None, date_debut=None, date_fin=None, limite=50, offset=0):
        """Recherche des médias selon différents critères"""
        try:
            # Construire la requête de base
            base_query = Media.query.filter_by(agence_id=agence_id)
            
            # Ajouter les filtres
            if query:
                base_query = base_query.filter(
                    (Media.titre.ilike(f'%{query}%')) |
                    (Media.description.ilike(f'%{query}%')) |
                    (Media.nom_original.ilike(f'%{query}%'))
                )
            
            if media_type:
                base_query = base_query.filter_by(type=media_type)
            
            if entity_type:
                base_query = base_query.filter_by(entity_type=entity_type)
            
            if entity_id:
                base_query = base_query.filter_by(entity_id=entity_id)
            
            if tags:
                for tag in tags:
                    base_query = base_query.filter(Media.tags.contains([tag]))
            
            if date_debut:
                base_query = base_query.filter(Media.date_creation >= date_debut)
            
            if date_fin:
                base_query = base_query.filter(Media.date_creation <= date_fin)
            
            # Compter le nombre total de résultats
            total = base_query.count()
            
            # Appliquer la pagination
            medias = base_query.order_by(Media.date_creation.desc()).limit(limite).offset(offset).all()
            
            return {
                'medias': medias,
                'total': total,
                'limite': limite,
                'offset': offset
            }, None
        except Exception as e:
            logger.error(f"Erreur lors de la recherche de médias: {str(e)}")
            return None, f"Erreur lors de la recherche de médias: {str(e)}"
    
    @staticmethod
    def get_media_url(media, is_thumbnail=False):
        """Génère l'URL d'accès à un média"""
        try:
            base_url = app.config.get('MEDIA_BASE_URL', '')
            
            if is_thumbnail and media.thumbnail:
                return f"{base_url}/{media.thumbnail}"
            else:
                return f"{base_url}/{media.chemin}"
        except Exception as e:
            logger.error(f"Erreur lors de la génération de l'URL du média: {str(e)}")
            return None
    
    @staticmethod
    def _get_mime_type(file):
        """Détermine le type MIME d'un fichier"""
        # Sauvegarder la position actuelle du curseur
        current_position = file.tell()
        
        # Lire les premiers octets du fichier
        file_start = file.read(2048)
        
        # Réinitialiser la position du curseur
        file.seek(current_position)
        
        # Utiliser python-magic pour déterminer le type MIME
        mime = magic.Magic(mime=True)
        mime_type = mime.from_buffer(file_start)
        
        return mime_type
    
    @staticmethod
    def _get_storage_path(agence_id, media_type):
        """Génère le chemin de stockage pour un média"""
        base_path = app.config['UPLOAD_FOLDER']
        year = datetime.utcnow().strftime('%Y')
        month = datetime.utcnow().strftime('%m')
        
        return os.path.join(base_path, str(agence_id), media_type, year, month)
    
    @staticmethod
    def _process_image(file_path, storage_path, filename):
        """Traite une image: crée une miniature et extrait les métadonnées"""
        try:
            # Ouvrir l'image
            with Image.open(file_path) as img:
                # Extraire les métadonnées EXIF
                metadata = {}
                if hasattr(img, '_getexif') and img._getexif():
                    exif = {ExifTags.TAGS[k]: v for k, v in img._getexif().items() if k in ExifTags.TAGS}
                    # Convertir les valeurs non sérialisables en chaînes
                    for key, value in exif.items():
                        try:
                            json.dumps({key: value})
                            metadata[key] = value
                        except (TypeError, OverflowError):
                            metadata[key] = str(value)
                
                # Obtenir les dimensions
                dimensions = {'width': img.width, 'height': img.height}
                
                # Créer une miniature
                thumbnail_size = ParametreService.get_valeur_parametre(
                    None,  # Paramètre global
                    'thumbnail_size',
                    (200, 200)
                )
                
                # Créer une copie pour la miniature
                img_copy = img.copy()
                img_copy.thumbnail(thumbnail_size)
                
                # Enregistrer la miniature
                thumbnail_filename = f"thumb_{filename}"
                thumbnail_path = os.path.join(storage_path, thumbnail_filename)
                
                # Déterminer le format de sauvegarde
                save_format = img.format if img.format else 'JPEG'
                img_copy.save(thumbnail_path, format=save_format)
                
                return thumbnail_path, dimensions, metadata
        except Exception as e:
            logger.error(f"Erreur lors du traitement de l'image: {str(e)}")
            return None, {}, {}
    
    @staticmethod
    def optimize_image(file_path, quality=85):
        """Optimise une image pour réduire sa taille"""
        try:
            with Image.open(file_path) as img:
                # Créer un buffer pour stocker l'image optimisée
                buffer = BytesIO()
                
                # Déterminer le format de sauvegarde
                save_format = img.format if img.format else 'JPEG'
                
                # Enregistrer l'image avec la qualité spécifiée
                img.save(buffer, format=save_format, quality=quality, optimize=True)
                
                # Revenir au début du buffer
                buffer.seek(0)
                
                # Écraser le fichier original
                with open(file_path, 'wb') as f:
                    f.write(buffer.read())
                
                return True, None
        except Exception as e:
            logger.error(f"Erreur lors de l'optimisation de l'image: {str(e)}")
            return False, f"Erreur lors de l'optimisation de l'image: {str(e)}"
    
    @staticmethod
    def nettoyer_medias_orphelins(agence_id=None):
        """Nettoie les médias orphelins (sans entité associée)"""
        try:
            # Construire la requête de base
            query = Media.query.filter_by(entity_id=None)
            
            # Ajouter le filtre d'agence si spécifié
            if agence_id:
                query = query.filter_by(agence_id=agence_id)
            
            # Récupérer les médias orphelins
            medias_orphelins = query.all()
            
            # Supprimer les fichiers et les entrées de la base de données
            count = 0
            for media in medias_orphelins:
                # Supprimer les fichiers
                file_path = os.path.join(app.config['UPLOAD_FOLDER'], media.chemin)
                if os.path.exists(file_path):
                    os.remove(file_path)
                
                if media.thumbnail:
                    thumbnail_path = os.path.join(app.config['UPLOAD_FOLDER'], media.thumbnail)
                    if os.path.exists(thumbnail_path):
                        os.remove(thumbnail_path)
                
                # Supprimer l'entrée de la base de données
                db.session.delete(media)
                count += 1
            
            db.session.commit()
            
            return count, f"{count} média(s) orphelin(s) supprimé(s)"
        except Exception as e:
            db.session.rollback()
            logger.error(f"Erreur lors du nettoyage des médias orphelins: {str(e)}")
            return 0, f"Erreur lors du nettoyage des médias orphelins: {str(e)}"
    
    @staticmethod
    def calculer_espace_stockage(agence_id):
        """Calcule l'espace de stockage utilisé par une agence"""
        try:
            # Récupérer tous les médias de l'agence
            medias = Media.query.filter_by(agence_id=agence_id).all()
            
            # Calculer la taille totale
            taille_totale = sum(media.taille for media in medias)
            
            # Convertir en unités lisibles
            units = ['B', 'KB', 'MB', 'GB', 'TB']
            size = taille_totale
            unit_index = 0
            
            while size >= 1024 and unit_index < len(units) - 1:
                size /= 1024
                unit_index += 1
            
            return {
                'taille_octets': taille_totale,
                'taille_lisible': f"{size:.2f} {units[unit_index]}",
                'nombre_fichiers': len(medias)
            }, None
        except Exception as e:
            logger.error(f"Erreur lors du calcul de l'espace de stockage: {str(e)}")
            return None, f"Erreur lors du calcul de l'espace de stockage: {str(e)}"
    
    @staticmethod
    def deplacer_media(media_id, nouvelle_entite_type, nouvelle_entite_id, agence_id):
        """Déplace un média vers une autre entité"""
        try:
            # Récupérer le média
            media = Media.query.filter_by(id=media_id, agence_id=agence_id).first()
            if not media:
                return None, "Média non trouvé"
            
            # Mettre à jour l'entité associée
            media.entity_type = nouvelle_entite_type
            media.entity_id = nouvelle_entite_id
            media.date_modification = datetime.utcnow()
            
            db.session.commit()
            
            return media, None
        except Exception as e:
            db.session.rollback()
            logger.error(f"Erreur lors du déplacement du média: {str(e)}")
            return None, f"Erreur lors du déplacement du média: {str(e)}"