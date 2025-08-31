import csv
import json
import io
import xlsxwriter
from datetime import datetime
from flask import Response

class ExportService:
    @staticmethod
    def export_to_csv(data, filename):
        """Exporte des données au format CSV"""
        if not data or len(data) == 0:
            return None
            
        # Création d'un buffer en mémoire
        output = io.StringIO()
        
        # Création du writer CSV
        writer = csv.DictWriter(output, fieldnames=data[0].keys())
        
        # Écriture des en-têtes
        writer.writeheader()
        
        # Écriture des données
        for row in data:
            writer.writerow(row)
            
        # Préparation de la réponse
        output.seek(0)
        return Response(
            output.getvalue(),
            mimetype="text/csv",
            headers={"Content-Disposition": f"attachment;filename={filename}.csv"}
        )
    
    @staticmethod
    def export_to_excel(data, filename, sheet_name="Données"):
        """Exporte des données au format Excel"""
        if not data or len(data) == 0:
            return None
            
        # Création d'un buffer en mémoire
        output = io.BytesIO()
        
        # Création du workbook
        workbook = xlsxwriter.Workbook(output)
        worksheet = workbook.add_worksheet(sheet_name)
        
        # Ajout d'un style pour les en-têtes
        header_format = workbook.add_format({
            'bold': True,
            'bg_color': '#F7F7F7',
            'border': 1
        })
        
        # Écriture des en-têtes
        headers = list(data[0].keys())
        for col, header in enumerate(headers):
            worksheet.write(0, col, header, header_format)
            
        # Écriture des données
        for row_idx, row in enumerate(data, start=1):
            for col_idx, header in enumerate(headers):
                worksheet.write(row_idx, col_idx, row.get(header, ""))
                
        # Ajustement automatique de la largeur des colonnes
        for i, header in enumerate(headers):
            max_width = len(header)
            for row in data:
                cell_value = str(row.get(header, ""))
                max_width = max(max_width, len(cell_value))
            worksheet.set_column(i, i, max_width + 2)
            
        # Fermeture du workbook
        workbook.close()
        
        # Préparation de la réponse
        output.seek(0)
        return Response(
            output.getvalue(),
            mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": f"attachment;filename={filename}.xlsx"}
        )
    
    @staticmethod
    def export_to_json(data, filename):
        """Exporte des données au format JSON"""
        if not data:
            return None
            
        # Conversion des données en JSON
        json_data = json.dumps(data, default=str, indent=4)
        
        # Préparation de la réponse
        return Response(
            json_data,
            mimetype="application/json",
            headers={"Content-Disposition": f"attachment;filename={filename}.json"}
        )
    
    @staticmethod
    def format_model_to_dict(model_instances, exclude_fields=None):
        """Convertit des instances de modèle SQLAlchemy en dictionnaires"""
        if not model_instances:
            return []
            
        if not isinstance(model_instances, list):
            model_instances = [model_instances]
            
        exclude_fields = exclude_fields or []
        result = []
        
        for instance in model_instances:
            item = {}
            for column in instance.__table__.columns:
                if column.name not in exclude_fields:
                    value = getattr(instance, column.name)
                    
                    # Formatage des dates
                    if isinstance(value, datetime):
                        value = value.strftime("%Y-%m-%d %H:%M:%S")
                        
                    item[column.name] = value
            result.append(item)
            
        return result
    
    @staticmethod
    def generate_filename(prefix):
        """Génère un nom de fichier avec un préfixe et un timestamp"""
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        return f"{prefix}_{timestamp}"