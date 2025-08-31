from datetime import datetime
import re
import uuid
from flask import current_app
import os

class UtilsService:
    @staticmethod
    def validate_email(email):
        """Valide un format d'email"""
        if not email:
            return False
            
        email_regex = r'^[\w\.-]+@([\w\-]+\.)+[A-Za-z]{2,}$'
        return bool(re.match(email_regex, email))
    
    @staticmethod
    def validate_phone(phone):
        """Valide un format de numéro de téléphone"""
        if not phone:
            return False
            
        # Format international avec ou sans +
        phone_regex = r'^(\+?\d{1,3})?[\s.-]?\(?\d{1,4}\)?[\s.-]?\d{1,4}[\s.-]?\d{1,4}[\s.-]?\d{1,4}$'
        return bool(re.match(phone_regex, phone))
    
    @staticmethod
    def generate_reference(prefix=""):
        """Génère une référence unique"""
        unique_id = uuid.uuid4().hex[:8].upper()
        timestamp = datetime.utcnow().strftime("%Y%m%d")
        return f"{prefix}{timestamp}-{unique_id}"
    
    @staticmethod
    def format_currency(amount, currency="EUR"):
        """Formate un montant en devise"""
        if amount is None:
            return "0,00 €"
            
        if currency == "EUR":
            return f"{amount:,.2f} €".replace(",", " ").replace(".", ",")
        else:
            return f"{amount:,.2f} {currency}"
    
    @staticmethod
    def calculate_date_difference_in_days(date1, date2):
        """Calcule la différence en jours entre deux dates"""
        if not date1 or not date2:
            return None
            
        delta = date2 - date1
        return delta.days
    
    @staticmethod
    def save_file(file, directory, allowed_extensions=None):
        """Sauvegarde un fichier téléchargé et retourne son URL"""
        if not file:
            return None
            
        if allowed_extensions and not UtilsService.allowed_file(file.filename, allowed_extensions):
            return None
            
        # Création du répertoire s'il n'existe pas
        upload_dir = os.path.join(current_app.config['UPLOAD_FOLDER'], directory)
        if not os.path.exists(upload_dir):
            os.makedirs(upload_dir)
            
        # Génération d'un nom de fichier unique
        filename = str(uuid.uuid4()) + os.path.splitext(file.filename)[1]
        file_path = os.path.join(upload_dir, filename)
        
        # Sauvegarde du fichier
        file.save(file_path)
        
        # Retourne l'URL relative du fichier
        return f"/uploads/{directory}/{filename}"
    
    @staticmethod
    def allowed_file(filename, allowed_extensions):
        """Vérifie si l'extension du fichier est autorisée"""
        return '.' in filename and \
               filename.rsplit('.', 1)[1].lower() in allowed_extensions
    
    @staticmethod
    def delete_file(file_url):
        """Supprime un fichier"""
        if not file_url or not file_url.startswith("/uploads/"):
            return False
            
        file_path = os.path.join(current_app.config['UPLOAD_FOLDER'], file_url[9:])
        
        if os.path.exists(file_path):
            os.remove(file_path)
            return True
            
        return False