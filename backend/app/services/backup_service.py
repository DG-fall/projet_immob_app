import os
import json
import shutil
import zipfile
import tempfile
from datetime import datetime
from sqlalchemy.ext.serializer import dumps, loads
from app import db
from app.models import *
from flask import current_app

class BackupService:
    @staticmethod
    def create_backup(agence_id, include_files=True):
        """Crée une sauvegarde complète des données d'une agence"""
        try:
            # Création d'un répertoire temporaire
            temp_dir = tempfile.mkdtemp()
            backup_dir = os.path.join(temp_dir, f"backup_{agence_id}_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}")
            os.makedirs(backup_dir)
            
            # Sauvegarde des données de la base de données
            data_backup = {}
            
            # Liste des modèles à sauvegarder
            models = [
                Agence, User, Bailleur, Locataire, Bien, Contrat, 
                Paiement, Depense, Reversement, EtatLieux, Penalite, 
                PretBailleur, Document, Tache, Notification, Parametre
            ]
            
            # Sauvegarde de chaque modèle
            for model in models:
                # Récupération des instances du modèle pour l'agence
                if hasattr(model, 'agence_id'):
                    instances = model.query.filter_by(agence_id=agence_id).all()
                elif model.__name__ == 'Agence':
                    instances = model.query.filter_by(id=agence_id).all()
                else:
                    # Si le modèle n'a pas d'agence_id, on le saute
                    continue
                    
                # Sérialisation des instances
                serialized_data = []
                for instance in instances:
                    instance_dict = {}
                    for column in instance.__table__.columns:
                        value = getattr(instance, column.name)
                        # Conversion des dates en chaînes
                        if isinstance(value, datetime):
                            value = value.isoformat()
                        instance_dict[column.name] = value
                    serialized_data.append(instance_dict)
                    
                data_backup[model.__name__] = serialized_data
                
            # Écriture des données dans un fichier JSON
            with open(os.path.join(backup_dir, 'data.json'), 'w') as f:
                json.dump(data_backup, f, indent=4)
                
            # Sauvegarde des fichiers si demandé
            if include_files and current_app.config.get('UPLOAD_FOLDER'):
                upload_folder = current_app.config['UPLOAD_FOLDER']
                files_dir = os.path.join(backup_dir, 'files')
                os.makedirs(files_dir)
                
                # Copie des fichiers de l'agence
                agency_files_path = os.path.join(upload_folder, str(agence_id))
                if os.path.exists(agency_files_path):
                    shutil.copytree(agency_files_path, os.path.join(files_dir, str(agence_id)))
                    
            # Création de l'archive ZIP
            zip_filename = os.path.join(current_app.config.get('BACKUP_FOLDER', 'backups'), f"backup_{agence_id}_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.zip")
            
            # Création du répertoire de sauvegarde s'il n'existe pas
            os.makedirs(os.path.dirname(zip_filename), exist_ok=True)
            
            with zipfile.ZipFile(zip_filename, 'w', zipfile.ZIP_DEFLATED) as zipf:
                for root, dirs, files in os.walk(backup_dir):
                    for file in files:
                        file_path = os.path.join(root, file)
                        arcname = os.path.relpath(file_path, temp_dir)
                        zipf.write(file_path, arcname)
                        
            # Nettoyage du répertoire temporaire
            shutil.rmtree(temp_dir)
            
            return zip_filename, None
            
        except Exception as e:
            # En cas d'erreur, nettoyage et retour de l'erreur
            if 'temp_dir' in locals() and os.path.exists(temp_dir):
                shutil.rmtree(temp_dir)
            return None, str(e)
    
    @staticmethod
    def restore_backup(backup_file, agence_id=None, overwrite=False):
        """Restaure une sauvegarde"""
        try:
            # Création d'un répertoire temporaire
            temp_dir = tempfile.mkdtemp()
            
            # Extraction de l'archive
            with zipfile.ZipFile(backup_file, 'r') as zipf:
                zipf.extractall(temp_dir)
                
            # Lecture du fichier de données
            data_file = None
            for root, dirs, files in os.walk(temp_dir):
                if 'data.json' in files:
                    data_file = os.path.join(root, 'data.json')
                    break
                    
            if not data_file:
                shutil.rmtree(temp_dir)
                return False, "Invalid backup file: data.json not found"
                
            with open(data_file, 'r') as f:
                data_backup = json.load(f)
                
            # Vérification de l'agence
            if 'Agence' not in data_backup or not data_backup['Agence']:
                shutil.rmtree(temp_dir)
                return False, "Invalid backup file: no agency data found"
                
            backup_agence_id = data_backup['Agence'][0]['id']
            
            # Si un agence_id est spécifié, vérifier qu'il correspond
            if agence_id and backup_agence_id != agence_id and not overwrite:
                shutil.rmtree(temp_dir)
                return False, "Backup agency ID does not match the specified agency ID"
                
            # Si overwrite est False, vérifier que l'agence n'existe pas déjà
            if not overwrite and Agence.query.get(backup_agence_id):
                shutil.rmtree(temp_dir)
                return False, "Agency already exists and overwrite is not allowed"
                
            # Suppression des données existantes si overwrite est True
            if overwrite:
                # Liste des modèles à supprimer dans l'ordre inverse de dépendance
                models_to_delete = [
                    Notification, Tache, Document, Penalite, EtatLieux, 
                    Reversement, Depense, Paiement, Contrat, Bien, 
                    Locataire, PretBailleur, Bailleur, User, Parametre
                ]
                
                for model in models_to_delete:
                    if hasattr(model, 'agence_id'):
                        model.query.filter_by(agence_id=backup_agence_id).delete()
                        
                # Ne pas supprimer l'agence elle-même, juste mettre à jour ses données
                
                db.session.commit()
                
            # Restauration des données
            # Liste des modèles à restaurer dans l'ordre de dépendance
            models_to_restore = [
                Agence, User, Bailleur, Locataire, Bien, Contrat, 
                Paiement, Depense, Reversement, EtatLieux, Penalite, 
                PretBailleur, Document, Tache, Notification, Parametre
            ]
            
            for model in models_to_restore:
                model_name = model.__name__
                if model_name in data_backup and data_backup[model_name]:
                    for item_data in data_backup[model_name]:
                        # Vérifier si l'instance existe déjà
                        instance = model.query.get(item_data['id']) if 'id' in item_data else None
                        
                        if instance:
                            # Mise à jour de l'instance existante
                            for key, value in item_data.items():
                                # Conversion des chaînes de date en objets datetime
                                if isinstance(value, str) and 'date' in key.lower():
                                    try:
                                        value = datetime.fromisoformat(value)
                                    except ValueError:
                                        pass
                                setattr(instance, key, value)
                        else:
                            # Création d'une nouvelle instance
                            # Conversion des chaînes de date en objets datetime
                            for key in list(item_data.keys()):
                                if isinstance(item_data[key], str) and 'date' in key.lower():
                                    try:
                                        item_data[key] = datetime.fromisoformat(item_data[key])
                                    except ValueError:
                                        pass
                            
                            instance = model(**item_data)
                            db.session.add(instance)
                            
            db.session.commit()
            
            # Restauration des fichiers si présents
            files_dir = None
            for root, dirs, files in os.walk(temp_dir):
                if 'files' in dirs:
                    files_dir = os.path.join(root, 'files')
                    break
                    
            if files_dir and current_app.config.get('UPLOAD_FOLDER'):
                upload_folder = current_app.config['UPLOAD_FOLDER']
                
                # Suppression des fichiers existants si overwrite est True
                agency_files_path = os.path.join(upload_folder, str(backup_agence_id))
                if overwrite and os.path.exists(agency_files_path):
                    shutil.rmtree(agency_files_path)
                    
                # Copie des fichiers de la sauvegarde
                backup_agency_files = os.path.join(files_dir, str(backup_agence_id))
                if os.path.exists(backup_agency_files):
                    shutil.copytree(backup_agency_files, agency_files_path, dirs_exist_ok=True)
                    
            # Nettoyage du répertoire temporaire
            shutil.rmtree(temp_dir)
            
            return True, None
            
        except Exception as e:
            # En cas d'erreur, nettoyage et retour de l'erreur
            if 'temp_dir' in locals() and os.path.exists(temp_dir):
                shutil.rmtree(temp_dir)
            return False, str(e)
    
    @staticmethod
    def list_backups():
        """Liste les sauvegardes disponibles"""
        backup_folder = current_app.config.get('BACKUP_FOLDER', 'backups')
        if not os.path.exists(backup_folder):
            return []
            
        backups = []
        for file in os.listdir(backup_folder):
            if file.startswith('backup_') and file.endswith('.zip'):
                file_path = os.path.join(backup_folder, file)
                file_stats = os.stat(file_path)
                
                # Extraction de l'ID de l'agence et de la date depuis le nom du fichier
                parts = file[7:-4].split('_')  # Enlève 'backup_' et '.zip'
                agence_id = parts[0]
                date_str = '_'.join(parts[1:])
                
                try:
                    date = datetime.strptime(date_str, '%Y%m%d_%H%M%S')
                except ValueError:
                    date = datetime.fromtimestamp(file_stats.st_mtime)
                    
                backups.append({
                    'filename': file,
                    'path': file_path,
                    'agence_id': agence_id,
                    'date': date.strftime('%Y-%m-%d %H:%M:%S'),
                    'size': file_stats.st_size
                })
                
        # Tri par date décroissante
        backups.sort(key=lambda x: x['date'], reverse=True)
        
        return backups
    
    @staticmethod
    def delete_backup(backup_filename):
        """Supprime une sauvegarde"""
        backup_folder = current_app.config.get('BACKUP_FOLDER', 'backups')
        backup_path = os.path.join(backup_folder, backup_filename)
        
        if not os.path.exists(backup_path):
            return False, "Backup file not found"
            
        try:
            os.remove(backup_path)
            return True, None
        except Exception as e:
            return False, str(e)