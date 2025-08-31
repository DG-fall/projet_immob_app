from datetime import datetime, timedelta
import pandas as pd
import matplotlib.pyplot as plt
import io
import base64
from app.models import Agence, Bien, Contrat, Paiement, Depense, Reversement, Bailleur, Locataire
from app import db
from app.services.export_service import ExportService
from app.services.statistique_service import StatistiqueService

class RapportService:
    @staticmethod
    def generer_rapport_financier(agence_id, annee, mois=None, format_sortie='pdf'):
        """Génère un rapport financier pour une agence"""
        # Récupérer les données financières
        if mois:
            # Rapport mensuel
            debut_periode = datetime(annee, mois, 1)
            if mois == 12:
                fin_periode = datetime(annee + 1, 1, 1) - timedelta(days=1)
            else:
                fin_periode = datetime(annee, mois + 1, 1) - timedelta(days=1)
                
            titre = f"Rapport financier - {debut_periode.strftime('%B %Y')}"
            statistiques = StatistiqueService.get_statistiques_financieres(agence_id, mois, annee)
        else:
            # Rapport annuel
            debut_periode = datetime(annee, 1, 1)
            fin_periode = datetime(annee, 12, 31)
            
            titre = f"Rapport financier annuel - {annee}"
            
            # Agréger les statistiques mensuelles pour l'année
            statistiques = {
                'total_paiements': 0,
                'total_depenses': 0,
                'total_reversements': 0,
                'benefice_net': 0
            }
            
            for mois in range(1, 13):
                stats_mois = StatistiqueService.get_statistiques_financieres(agence_id, mois, annee)
                statistiques['total_paiements'] += stats_mois['total_paiements']
                statistiques['total_depenses'] += stats_mois['total_depenses']
                statistiques['total_reversements'] += stats_mois['total_reversements']
                statistiques['benefice_net'] += stats_mois['benefice_net']
        
        # Récupérer l'évolution des revenus et dépenses
        evolution_revenus = StatistiqueService.get_evolution_revenus(agence_id, annee)
        evolution_depenses = StatistiqueService.get_evolution_depenses(agence_id, annee)
        
        # Récupérer la répartition des revenus par type de bien
        repartition_revenus = StatistiqueService.get_repartition_revenus_par_type_bien(agence_id, annee)
        
        # Générer des graphiques
        graphiques = RapportService._generer_graphiques_financiers(
            evolution_revenus, 
            evolution_depenses, 
            repartition_revenus
        )
        
        # Préparer les données pour le rapport
        donnees_rapport = {
            'titre': titre,
            'periode': f"Du {debut_periode.strftime('%d/%m/%Y')} au {fin_periode.strftime('%d/%m/%Y')}",
            'statistiques': statistiques,
            'graphiques': graphiques
        }
        
        # Générer le rapport dans le format demandé
        if format_sortie == 'pdf':
            return RapportService._generer_pdf(donnees_rapport)
        elif format_sortie == 'excel':
            return RapportService._generer_excel(donnees_rapport)
        elif format_sortie == 'csv':
            return RapportService._generer_csv(donnees_rapport)
        else:
            return None, "Format de sortie non pris en charge"
    
    @staticmethod
    def generer_rapport_occupation(agence_id, annee, format_sortie='pdf'):
        """Génère un rapport d'occupation des biens pour une agence"""
        # Récupérer l'évolution du taux d'occupation
        evolution_occupation = StatistiqueService.get_evolution_taux_occupation(agence_id, annee)
        
        # Récupérer la répartition des biens par type
        repartition_biens = StatistiqueService.get_repartition_biens_par_type(agence_id)
        
        # Récupérer les statistiques générales
        statistiques = StatistiqueService.get_statistiques_generales(agence_id)
        
        # Générer des graphiques
        graphiques = RapportService._generer_graphiques_occupation(
            evolution_occupation,
            repartition_biens
        )
        
        # Préparer les données pour le rapport
        donnees_rapport = {
            'titre': f"Rapport d'occupation des biens - {annee}",
            'periode': f"Année {annee}",
            'statistiques': statistiques,
            'graphiques': graphiques
        }
        
        # Générer le rapport dans le format demandé
        if format_sortie == 'pdf':
            return RapportService._generer_pdf(donnees_rapport)
        elif format_sortie == 'excel':
            return RapportService._generer_excel(donnees_rapport)
        elif format_sortie == 'csv':
            return RapportService._generer_csv(donnees_rapport)
        else:
            return None, "Format de sortie non pris en charge"
    
    @staticmethod
    def generer_rapport_performance_bailleurs(agence_id, annee, format_sortie='pdf'):
        """Génère un rapport de performance des bailleurs pour une agence"""
        # Récupérer les performances des bailleurs
        performances = StatistiqueService.get_performance_bailleurs(agence_id, annee)
        
        # Générer des graphiques
        graphiques = RapportService._generer_graphiques_performance_bailleurs(performances)
        
        # Préparer les données pour le rapport
        donnees_rapport = {
            'titre': f"Rapport de performance des bailleurs - {annee}",
            'periode': f"Année {annee}",
            'performances': performances,
            'graphiques': graphiques
        }
        
        # Générer le rapport dans le format demandé
        if format_sortie == 'pdf':
            return RapportService._generer_pdf(donnees_rapport)
        elif format_sortie == 'excel':
            return RapportService._generer_excel(donnees_rapport)
        elif format_sortie == 'csv':
            return RapportService._generer_csv(donnees_rapport)
        else:
            return None, "Format de sortie non pris en charge"
    
    @staticmethod
    def generer_rapport_rentabilite_biens(agence_id, annee, format_sortie='pdf'):
        """Génère un rapport de rentabilité des biens pour une agence"""
        # Récupérer les rentabilités des biens
        rentabilites = StatistiqueService.get_rentabilite_biens(agence_id, annee)
        
        # Générer des graphiques
        graphiques = RapportService._generer_graphiques_rentabilite_biens(rentabilites)
        
        # Préparer les données pour le rapport
        donnees_rapport = {
            'titre': f"Rapport de rentabilité des biens - {annee}",
            'periode': f"Année {annee}",
            'rentabilites': rentabilites,
            'graphiques': graphiques
        }
        
        # Générer le rapport dans le format demandé
        if format_sortie == 'pdf':
            return RapportService._generer_pdf(donnees_rapport)
        elif format_sortie == 'excel':
            return RapportService._generer_excel(donnees_rapport)
        elif format_sortie == 'csv':
            return RapportService._generer_csv(donnees_rapport)
        else:
            return None, "Format de sortie non pris en charge"
    
    @staticmethod
    def generer_rapport_impayés(agence_id, format_sortie='pdf'):
        """Génère un rapport des impayés pour une agence"""
        # Récupérer l'analyse des impayés
        analyse_impayes = StatistiqueService.get_analyse_impayés(agence_id)
        
        # Générer des graphiques
        graphiques = RapportService._generer_graphiques_impayes(analyse_impayes)
        
        # Préparer les données pour le rapport
        donnees_rapport = {
            'titre': "Rapport des impayés",
            'periode': f"Généré le {datetime.utcnow().strftime('%d/%m/%Y')}",
            'analyse': analyse_impayes,
            'graphiques': graphiques
        }
        
        # Générer le rapport dans le format demandé
        if format_sortie == 'pdf':
            return RapportService._generer_pdf(donnees_rapport)
        elif format_sortie == 'excel':
            return RapportService._generer_excel(donnees_rapport)
        elif format_sortie == 'csv':
            return RapportService._generer_csv(donnees_rapport)
        else:
            return None, "Format de sortie non pris en charge"
    
    @staticmethod
    def _generer_graphiques_financiers(evolution_revenus, evolution_depenses, repartition_revenus):
        """Génère des graphiques pour le rapport financier"""
        graphiques = {}
        
        # Graphique d'évolution des revenus et dépenses
        plt.figure(figsize=(10, 6))
        mois = list(evolution_revenus.keys())
        revenus = list(evolution_revenus.values())
        depenses = [evolution_depenses.get(m, 0) for m in mois]
        
        plt.plot(mois, revenus, 'b-', label='Revenus')
        plt.plot(mois, depenses, 'r-', label='Dépenses')
        plt.xlabel('Mois')
        plt.ylabel('Montant (€)')
        plt.title('Évolution des revenus et dépenses')
        plt.legend()
        plt.grid(True)
        
        # Convertir le graphique en image base64
        buffer = io.BytesIO()
        plt.savefig(buffer, format='png')
        buffer.seek(0)
        image_png = buffer.getvalue()
        buffer.close()
        graphiques['evolution'] = base64.b64encode(image_png).decode('utf-8')
        
        # Graphique de répartition des revenus par type de bien
        plt.figure(figsize=(8, 8))
        types = list(repartition_revenus.keys())
        montants = list(repartition_revenus.values())
        
        plt.pie(montants, labels=types, autopct='%1.1f%%', startangle=90)
        plt.axis('equal')
        plt.title('Répartition des revenus par type de bien')
        
        # Convertir le graphique en image base64
        buffer = io.BytesIO()
        plt.savefig(buffer, format='png')
        buffer.seek(0)
        image_png = buffer.getvalue()
        buffer.close()
        graphiques['repartition'] = base64.b64encode(image_png).decode('utf-8')
        
        return graphiques
    
    @staticmethod
    def _generer_graphiques_occupation(evolution_occupation, repartition_biens):
        """Génère des graphiques pour le rapport d'occupation"""
        graphiques = {}
        
        # Graphique d'évolution du taux d'occupation
        plt.figure(figsize=(10, 6))
        mois = list(evolution_occupation.keys())
        taux = list(evolution_occupation.values())
        
        plt.plot(mois, taux, 'g-')
        plt.xlabel('Mois')
        plt.ylabel('Taux d\'occupation (%)')
        plt.title('Évolution du taux d\'occupation')
        plt.grid(True)
        plt.ylim(0, 100)
        
        # Convertir le graphique en image base64
        buffer = io.BytesIO()
        plt.savefig(buffer, format='png')
        buffer.seek(0)
        image_png = buffer.getvalue()
        buffer.close()
        graphiques['evolution'] = base64.b64encode(image_png).decode('utf-8')
        
        # Graphique de répartition des biens par type
        plt.figure(figsize=(8, 8))
        types = list(repartition_biens.keys())
        nombres = list(repartition_biens.values())
        
        plt.pie(nombres, labels=types, autopct='%1.1f%%', startangle=90)
        plt.axis('equal')
        plt.title('Répartition des biens par type')
        
        # Convertir le graphique en image base64
        buffer = io.BytesIO()
        plt.savefig(buffer, format='png')
        buffer.seek(0)
        image_png = buffer.getvalue()
        buffer.close()
        graphiques['repartition'] = base64.b64encode(image_png).decode('utf-8')
        
        return graphiques
    
    @staticmethod
    def _generer_graphiques_performance_bailleurs(performances):
        """Génère des graphiques pour le rapport de performance des bailleurs"""
        graphiques = {}
        
        # Extraire les données
        bailleurs = [p['bailleur_nom'] for p in performances]
        revenus_bruts = [p['revenu_brut'] for p in performances]
        revenus_nets = [p['revenu_net'] for p in performances]
        frais_gestion = [p['frais_gestion'] for p in performances]
        
        # Limiter à 10 bailleurs maximum pour la lisibilité
        if len(bailleurs) > 10:
            bailleurs = bailleurs[:10]
            revenus_bruts = revenus_bruts[:10]
            revenus_nets = revenus_nets[:10]
            frais_gestion = frais_gestion[:10]
        
        # Graphique de comparaison des revenus bruts et nets
        plt.figure(figsize=(12, 6))
        x = range(len(bailleurs))
        width = 0.35
        
        plt.bar(x, revenus_bruts, width, label='Revenu brut')
        plt.bar([i + width for i in x], revenus_nets, width, label='Revenu net')
        
        plt.xlabel('Bailleurs')
        plt.ylabel('Montant (€)')
        plt.title('Comparaison des revenus bruts et nets par bailleur')
        plt.xticks([i + width/2 for i in x], bailleurs, rotation=45, ha='right')
        plt.legend()
        plt.tight_layout()
        
        # Convertir le graphique en image base64
        buffer = io.BytesIO()
        plt.savefig(buffer, format='png')
        buffer.seek(0)
        image_png = buffer.getvalue()
        buffer.close()
        graphiques['revenus'] = base64.b64encode(image_png).decode('utf-8')
        
        # Graphique des frais de gestion
        plt.figure(figsize=(12, 6))
        plt.bar(bailleurs, frais_gestion, color='orange')
        plt.xlabel('Bailleurs')
        plt.ylabel('Montant (€)')
        plt.title('Frais de gestion par bailleur')
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()
        
        # Convertir le graphique en image base64
        buffer = io.BytesIO()
        plt.savefig(buffer, format='png')
        buffer.seek(0)
        image_png = buffer.getvalue()
        buffer.close()
        graphiques['frais'] = base64.b64encode(image_png).decode('utf-8')
        
        return graphiques
    
    @staticmethod
    def _generer_graphiques_rentabilite_biens(rentabilites):
        """Génère des graphiques pour le rapport de rentabilité des biens"""
        graphiques = {}
        
        # Extraire les données
        biens = [r['bien_nom'] for r in rentabilites]
        revenus = [r['revenu'] for r in rentabilites]
        depenses = [r['depense'] for r in rentabilites]
        benefices = [r['benefice'] for r in rentabilites]
        rentabilites_pct = [r['rentabilite'] for r in rentabilites]
        taux_occupation = [r['taux_occupation'] for r in rentabilites]
        
        # Limiter à 10 biens maximum pour la lisibilité
        if len(biens) > 10:
            biens = biens[:10]
            revenus = revenus[:10]
            depenses = depenses[:10]
            benefices = benefices[:10]
            rentabilites_pct = rentabilites_pct[:10]
            taux_occupation = taux_occupation[:10]
        
        # Graphique de comparaison des revenus, dépenses et bénéfices
        plt.figure(figsize=(12, 6))
        x = range(len(biens))
        width = 0.25
        
        plt.bar(x, revenus, width, label='Revenus')
        plt.bar([i + width for i in x], depenses, width, label='Dépenses')
        plt.bar([i + width*2 for i in x], benefices, width, label='Bénéfices')
        
        plt.xlabel('Biens')
        plt.ylabel('Montant (€)')
        plt.title('Comparaison des revenus, dépenses et bénéfices par bien')
        plt.xticks([i + width for i in x], biens, rotation=45, ha='right')
        plt.legend()
        plt.tight_layout()
        
        # Convertir le graphique en image base64
        buffer = io.BytesIO()
        plt.savefig(buffer, format='png')
        buffer.seek(0)
        image_png = buffer.getvalue()
        buffer.close()
        graphiques['financier'] = base64.b64encode(image_png).decode('utf-8')
        
        # Graphique de rentabilité et taux d'occupation
        plt.figure(figsize=(12, 6))
        fig, ax1 = plt.subplots(figsize=(12, 6))
        
        color = 'tab:blue'
        ax1.set_xlabel('Biens')
        ax1.set_ylabel('Rentabilité (%)', color=color)
        ax1.bar(biens, rentabilites_pct, color=color)
        ax1.tick_params(axis='y', labelcolor=color)
        ax1.set_xticklabels(biens, rotation=45, ha='right')
        
        ax2 = ax1.twinx()
        color = 'tab:red'
        ax2.set_ylabel('Taux d\'occupation (%)', color=color)
        ax2.plot(biens, taux_occupation, 'o-', color=color)
        ax2.tick_params(axis='y', labelcolor=color)
        
        plt.title('Rentabilité et taux d\'occupation par bien')
        plt.tight_layout()
        
        # Convertir le graphique en image base64
        buffer = io.BytesIO()
        plt.savefig(buffer, format='png')
        buffer.seek(0)
        image_png = buffer.getvalue()
        buffer.close()
        graphiques['rentabilite'] = base64.b64encode(image_png).decode('utf-8')
        
        return graphiques
    
    @staticmethod
    def _generer_graphiques_impayes(analyse_impayes):
        """Génère des graphiques pour le rapport des impayés"""
        graphiques = {}
        
        # Extraire les données
        contrats = [a['contrat_reference'] for a in analyse_impayes]
        montants = [a['montant_impaye'] for a in analyse_impayes]
        retards = [a['jours_retard'] for a in analyse_impayes]
        
        # Limiter à 10 contrats maximum pour la lisibilité
        if len(contrats) > 10:
            contrats = contrats[:10]
            montants = montants[:10]
            retards = retards[:10]
        
        # Graphique des montants impayés
        plt.figure(figsize=(12, 6))
        plt.bar(contrats, montants, color='red')
        plt.xlabel('Contrats')
        plt.ylabel('Montant impayé (€)')
        plt.title('Montants impayés par contrat')
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()
        
        # Convertir le graphique en image base64
        buffer = io.BytesIO()
        plt.savefig(buffer, format='png')
        buffer.seek(0)
        image_png = buffer.getvalue()
        buffer.close()
        graphiques['montants'] = base64.b64encode(image_png).decode('utf-8')
        
        # Graphique des jours de retard
        plt.figure(figsize=(12, 6))
        plt.bar(contrats, retards, color='orange')
        plt.xlabel('Contrats')
        plt.ylabel('Jours de retard')
        plt.title('Jours de retard par contrat')
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()
        
        # Convertir le graphique en image base64
        buffer = io.BytesIO()
        plt.savefig(buffer, format='png')
        buffer.seek(0)
        image_png = buffer.getvalue()
        buffer.close()
        graphiques['retards'] = base64.b64encode(image_png).decode('utf-8')
        
        return graphiques
    
    @staticmethod
    def _generer_pdf(donnees_rapport):
        """Génère un rapport au format PDF"""
        # Cette fonction nécessiterait une bibliothèque comme ReportLab ou WeasyPrint
        # Pour l'instant, on retourne juste un message d'erreur
        return None, "La génération de PDF n'est pas encore implémentée"
    
    @staticmethod
    def _generer_excel(donnees_rapport):
        """Génère un rapport au format Excel"""
        # Convertir les données en DataFrame pandas
        df = pd.DataFrame()
        
        # Ajouter les informations générales
        df['Information'] = ['Titre', 'Période']
        df['Valeur'] = [donnees_rapport['titre'], donnees_rapport['periode']]
        
        # Ajouter les statistiques si présentes
        if 'statistiques' in donnees_rapport:
            stats_df = pd.DataFrame(donnees_rapport['statistiques'].items(), columns=['Statistique', 'Valeur'])
            df = pd.concat([df, stats_df], ignore_index=True)
            
        # Ajouter les performances si présentes
        if 'performances' in donnees_rapport:
            perf_df = pd.DataFrame(donnees_rapport['performances'])
            
        # Ajouter les rentabilités si présentes
        if 'rentabilites' in donnees_rapport:
            rent_df = pd.DataFrame(donnees_rapport['rentabilites'])
            
        # Ajouter l'analyse des impayés si présente
        if 'analyse' in donnees_rapport:
            analyse_df = pd.DataFrame(donnees_rapport['analyse'])
            
        # Utiliser ExportService pour générer le fichier Excel
        nom_fichier = ExportService.generate_filename(donnees_rapport['titre'].replace(' ', '_').lower())
        return ExportService.export_to_excel(df, nom_fichier)
    
    @staticmethod
    def _generer_csv(donnees_rapport):
        """Génère un rapport au format CSV"""
        # Convertir les données en DataFrame pandas
        df = pd.DataFrame()
        
        # Ajouter les informations générales
        df['Information'] = ['Titre', 'Période']
        df['Valeur'] = [donnees_rapport['titre'], donnees_rapport['periode']]
        
        # Ajouter les statistiques si présentes
        if 'statistiques' in donnees_rapport:
            stats_df = pd.DataFrame(donnees_rapport['statistiques'].items(), columns=['Statistique', 'Valeur'])
            df = pd.concat([df, stats_df], ignore_index=True)
            
        # Ajouter les performances si présentes
        if 'performances' in donnees_rapport:
            perf_df = pd.DataFrame(donnees_rapport['performances'])
            
        # Ajouter les rentabilités si présentes
        if 'rentabilites' in donnees_rapport:
            rent_df = pd.DataFrame(donnees_rapport['rentabilites'])
            
        # Ajouter l'analyse des impayés si présente
        if 'analyse' in donnees_rapport:
            analyse_df = pd.DataFrame(donnees_rapport['analyse'])
            
        # Utiliser ExportService pour générer le fichier CSV
        nom_fichier = ExportService.generate_filename(donnees_rapport['titre'].replace(' ', '_').lower())
        return ExportService.export_to_csv(df, nom_fichier)