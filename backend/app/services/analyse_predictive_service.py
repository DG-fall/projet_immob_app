import logging
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from app.models import Agence, Bien, Contrat, Paiement, Depense
from app import db

logger = logging.getLogger(__name__)

class AnalysePredictiveService:
    @staticmethod
    def predire_evolution_loyers(agence_id, periode_mois=12):
        """Prédit l'évolution des loyers pour les prochains mois"""
        try:
            # Récupérer l'historique des loyers
            contrats = Contrat.query.filter_by(agence_id=agence_id).all()
            
            # Préparer les données
            data = []
            for contrat in contrats:
                # Récupérer les paiements associés au contrat
                paiements = Paiement.query.filter_by(contrat_id=contrat.id).all()
                
                for paiement in paiements:
                    data.append({
                        'date': paiement.date_paiement,
                        'montant': paiement.montant,
                        'bien_id': contrat.bien_id,
                        'type_bien': Bien.query.get(contrat.bien_id).type if Bien.query.get(contrat.bien_id) else 'inconnu'
                    })
            
            if not data:
                return None, "Données insuffisantes pour l'analyse prédictive"
            
            # Convertir en DataFrame
            df = pd.DataFrame(data)
            df['mois'] = df['date'].apply(lambda x: x.strftime('%Y-%m'))
            
            # Agréger par mois
            monthly_data = df.groupby('mois')['montant'].sum().reset_index()
            monthly_data['mois_num'] = range(len(monthly_data))
            
            # S'assurer qu'il y a suffisamment de données
            if len(monthly_data) < 6:  # Au moins 6 mois de données
                return None, "Historique insuffisant pour une prédiction fiable"
            
            # Préparer les données pour le modèle
            X = monthly_data[['mois_num']]
            y = monthly_data['montant']
            
            # Créer et entraîner le modèle
            model = LinearRegression()
            model.fit(X, y)
            
            # Générer les prédictions
            future_months = range(len(monthly_data), len(monthly_data) + periode_mois)
            future_X = pd.DataFrame({'mois_num': future_months})
            predictions = model.predict(future_X)
            
            # Générer les dates pour les prédictions
            last_date = datetime.strptime(monthly_data['mois'].iloc[-1], '%Y-%m')
            future_dates = []
            for i in range(1, periode_mois + 1):
                next_date = last_date + timedelta(days=32 * i)  # Approximation d'un mois
                next_date = datetime(next_date.year, next_date.month, 1)  # Premier jour du mois
                future_dates.append(next_date.strftime('%Y-%m'))
            
            # Préparer les résultats
            resultats = {
                'historique': [
                    {'mois': row['mois'], 'montant': float(row['montant'])}
                    for _, row in monthly_data.iterrows()
                ],
                'predictions': [
                    {'mois': future_dates[i], 'montant': float(predictions[i])}
                    for i in range(len(predictions))
                ],
                'tendance': 'hausse' if model.coef_[0] > 0 else 'baisse',
                'fiabilite': min(0.95, max(0.5, 1 - (1 / len(monthly_data))))  # Plus de données = plus fiable
            }
            
            return resultats, None
        except Exception as e:
            logger.error(f"Erreur lors de la prédiction de l'évolution des loyers: {str(e)}")
            return None, f"Erreur lors de la prédiction: {str(e)}"
    
    @staticmethod
    def predire_taux_occupation(agence_id, periode_mois=12):
        """Prédit le taux d'occupation des biens pour les prochains mois"""
        try:
            # Récupérer l'historique des contrats
            contrats = Contrat.query.filter_by(agence_id=agence_id).all()
            biens = Bien.query.filter_by(agence_id=agence_id).all()
            
            if not contrats or not biens:
                return None, "Données insuffisantes pour l'analyse prédictive"
            
            # Préparer les données mensuelles
            start_date = datetime.now() - timedelta(days=365 * 2)  # 2 ans d'historique
            end_date = datetime.now()
            
            # Générer tous les mois de la période
            current_date = start_date
            months = []
            while current_date <= end_date:
                months.append(current_date.strftime('%Y-%m'))
                next_month = current_date.month + 1
                next_year = current_date.year
                if next_month > 12:
                    next_month = 1
                    next_year += 1
                current_date = datetime(next_year, next_month, 1)
            
            # Calculer le taux d'occupation pour chaque mois
            occupation_data = []
            for month in months:
                year, month_num = map(int, month.split('-'))
                month_start = datetime(year, month_num, 1)
                if month_num == 12:
                    month_end = datetime(year + 1, 1, 1) - timedelta(days=1)
                else:
                    month_end = datetime(year, month_num + 1, 1) - timedelta(days=1)
                
                # Compter les biens occupés ce mois-ci
                occupied_count = 0
                for bien in biens:
                    for contrat in contrats:
                        if contrat.bien_id == bien.id:
                            # Vérifier si le contrat était actif pendant ce mois
                            if (contrat.date_debut <= month_end and 
                                (contrat.date_fin is None or contrat.date_fin >= month_start)):
                                occupied_count += 1
                                break
                
                # Calculer le taux d'occupation
                occupation_rate = occupied_count / len(biens) if biens else 0
                occupation_data.append({
                    'mois': month,
                    'taux': occupation_rate,
                    'mois_num': len(occupation_data)
                })
            
            # Convertir en DataFrame
            df = pd.DataFrame(occupation_data)
            
            # S'assurer qu'il y a suffisamment de données
            if len(df) < 6:  # Au moins 6 mois de données
                return None, "Historique insuffisant pour une prédiction fiable"
            
            # Préparer les données pour le modèle
            X = df[['mois_num']]
            y = df['taux']
            
            # Créer et entraîner le modèle
            model = LinearRegression()
            model.fit(X, y)
            
            # Générer les prédictions
            future_months = range(len(df), len(df) + periode_mois)
            future_X = pd.DataFrame({'mois_num': future_months})
            predictions = model.predict(future_X)
            
            # Ajuster les prédictions pour qu'elles restent entre 0 et 1
            predictions = np.clip(predictions, 0, 1)
            
            # Générer les dates pour les prédictions
            last_date = datetime.strptime(df['mois'].iloc[-1], '%Y-%m')
            future_dates = []
            for i in range(1, periode_mois + 1):
                next_date = last_date + timedelta(days=32 * i)  # Approximation d'un mois
                next_date = datetime(next_date.year, next_date.month, 1)  # Premier jour du mois
                future_dates.append(next_date.strftime('%Y-%m'))
            
            # Préparer les résultats
            resultats = {
                'historique': [
                    {'mois': row['mois'], 'taux': float(row['taux'])}
                    for _, row in df.iterrows()
                ],
                'predictions': [
                    {'mois': future_dates[i], 'taux': float(predictions[i])}
                    for i in range(len(predictions))
                ],
                'tendance': 'hausse' if model.coef_[0] > 0 else 'baisse',
                'fiabilite': min(0.95, max(0.5, 1 - (1 / len(df))))  # Plus de données = plus fiable
            }
            
            return resultats, None
        except Exception as e:
            logger.error(f"Erreur lors de la prédiction du taux d'occupation: {str(e)}")
            return None, f"Erreur lors de la prédiction: {str(e)}"
    
    @staticmethod
    def predire_rentabilite_biens(agence_id, bien_id=None):
        """Prédit la rentabilité future des biens immobiliers"""
        try:
            # Filtrer par bien spécifique si demandé
            if bien_id:
                biens = Bien.query.filter_by(id=bien_id, agence_id=agence_id).all()
            else:
                biens = Bien.query.filter_by(agence_id=agence_id).all()
            
            if not biens:
                return None, "Bien(s) non trouvé(s) ou données insuffisantes"
            
            resultats = []
            for bien in biens:
                # Récupérer les contrats associés au bien
                contrats = Contrat.query.filter_by(bien_id=bien.id).all()
                
                # Récupérer les paiements associés aux contrats
                revenus = []
                for contrat in contrats:
                    paiements = Paiement.query.filter_by(contrat_id=contrat.id).all()
                    for paiement in paiements:
                        revenus.append({
                            'date': paiement.date_paiement,
                            'montant': paiement.montant
                        })
                
                # Récupérer les dépenses associées au bien
                depenses_data = []
                depenses = Depense.query.filter_by(bien_id=bien.id).all()
                for depense in depenses:
                    depenses_data.append({
                        'date': depense.date,
                        'montant': depense.montant
                    })
                
                # S'il n'y a pas assez de données, passer au bien suivant
                if len(revenus) < 6 or len(depenses_data) < 3:
                    continue
                
                # Convertir en DataFrame
                df_revenus = pd.DataFrame(revenus)
                df_revenus['mois'] = df_revenus['date'].apply(lambda x: x.strftime('%Y-%m'))
                df_revenus = df_revenus.groupby('mois')['montant'].sum().reset_index()
                df_revenus['mois_num'] = range(len(df_revenus))
                
                df_depenses = pd.DataFrame(depenses_data)
                df_depenses['mois'] = df_depenses['date'].apply(lambda x: x.strftime('%Y-%m'))
                df_depenses = df_depenses.groupby('mois')['montant'].sum().reset_index()
                df_depenses['mois_num'] = range(len(df_depenses))
                
                # Préparer les modèles
                model_revenus = LinearRegression()
                model_revenus.fit(df_revenus[['mois_num']], df_revenus['montant'])
                
                model_depenses = LinearRegression()
                model_depenses.fit(df_depenses[['mois_num']], df_depenses['montant'])
                
                # Prédire pour les 12 prochains mois
                future_months = range(12)
                future_X = pd.DataFrame({'mois_num': future_months})
                
                pred_revenus = model_revenus.predict(future_X)
                pred_depenses = model_depenses.predict(future_X)
                
                # Calculer la rentabilité prédite
                rentabilite = []
                for i in range(12):
                    if pred_depenses[i] > 0:  # Éviter division par zéro
                        ratio = (pred_revenus[i] - pred_depenses[i]) / pred_depenses[i]
                    else:
                        ratio = 1.0 if pred_revenus[i] > 0 else 0.0
                    
                    rentabilite.append({
                        'mois': i + 1,
                        'revenus': float(pred_revenus[i]),
                        'depenses': float(pred_depenses[i]),
                        'rentabilite': float(ratio)
                    })
                
                # Calculer la rentabilité moyenne prédite
                rentabilite_moyenne = sum(item['rentabilite'] for item in rentabilite) / len(rentabilite)
                
                # Ajouter aux résultats
                resultats.append({
                    'bien_id': bien.id,
                    'reference': bien.reference,
                    'adresse': bien.adresse,
                    'type': bien.type,
                    'rentabilite_actuelle': bien.rentabilite if hasattr(bien, 'rentabilite') else None,
                    'rentabilite_predite': float(rentabilite_moyenne),
                    'predictions_mensuelles': rentabilite,
                    'fiabilite': min(0.9, max(0.5, len(revenus) / 24))  # Plus de données = plus fiable
                })
            
            if not resultats:
                return None, "Données insuffisantes pour l'analyse prédictive"
            
            return resultats, None
        except Exception as e:
            logger.error(f"Erreur lors de la prédiction de la rentabilité: {str(e)}")
            return None, f"Erreur lors de la prédiction: {str(e)}"
    
    @staticmethod
    def predire_risque_impayes(agence_id, contrat_id=None):
        """Prédit le risque d'impayés pour les contrats"""
        try:
            # Filtrer par contrat spécifique si demandé
            if contrat_id:
                contrats = Contrat.query.filter_by(id=contrat_id, agence_id=agence_id).all()
            else:
                contrats = Contrat.query.filter_by(agence_id=agence_id, statut='actif').all()
            
            if not contrats:
                return None, "Contrat(s) non trouvé(s) ou données insuffisantes"
            
            # Préparer les données d'entraînement
            data = []
            for contrat in contrats:
                # Récupérer les paiements associés au contrat
                paiements = Paiement.query.filter_by(contrat_id=contrat.id).order_by(Paiement.date_paiement).all()
                
                if len(paiements) < 3:  # Au moins 3 paiements pour l'analyse
                    continue
                
                # Calculer les caractéristiques
                retards = []
                montants = []
                for i in range(1, len(paiements)):
                    # Calculer le retard en jours
                    date_attendue = paiements[i-1].date_paiement + timedelta(days=30)  # Approximation
                    retard = (paiements[i].date_paiement - date_attendue).days
                    retards.append(max(0, retard))  # Seulement les retards positifs
                    
                    # Montant du paiement par rapport au loyer
                    ratio_montant = paiements[i].montant / contrat.loyer if contrat.loyer > 0 else 1.0
                    montants.append(ratio_montant)
                
                # Calculer les indicateurs
                retard_moyen = sum(retards) / len(retards) if retards else 0
                retard_max = max(retards) if retards else 0
                ratio_montant_moyen = sum(montants) / len(montants) if montants else 1.0
                nb_retards_significatifs = sum(1 for r in retards if r > 5)  # Retards de plus de 5 jours
                
                # Déterminer si le dernier paiement était en retard
                dernier_retard = retards[-1] if retards else 0
                
                # Ajouter aux données d'entraînement
                data.append({
                    'contrat_id': contrat.id,
                    'retard_moyen': retard_moyen,
                    'retard_max': retard_max,
                    'ratio_montant_moyen': ratio_montant_moyen,
                    'nb_retards_significatifs': nb_retards_significatifs,
                    'dernier_retard': dernier_retard,
                    # La cible est 1 si le dernier paiement était en retard de plus de 10 jours
                    'risque_impaye': 1 if dernier_retard > 10 else 0
                })
            
            if len(data) < 5:  # Au moins 5 contrats pour l'analyse
                return None, "Données insuffisantes pour l'analyse prédictive"
            
            # Convertir en DataFrame
            df = pd.DataFrame(data)
            
            # Préparer les données pour le modèle
            X = df[['retard_moyen', 'retard_max', 'ratio_montant_moyen', 'nb_retards_significatifs']]
            y = df['risque_impaye']
            
            # Normaliser les données
            scaler = StandardScaler()
            X_scaled = scaler.fit_transform(X)
            
            # Créer et entraîner le modèle
            model = RandomForestRegressor(n_estimators=50, random_state=42)
            model.fit(X_scaled, y)
            
            # Prédire le risque pour chaque contrat
            resultats = []
            for contrat in contrats:
                # Récupérer les paiements associés au contrat
                paiements = Paiement.query.filter_by(contrat_id=contrat.id).order_by(Paiement.date_paiement).all()
                
                if len(paiements) < 3:  # Au moins 3 paiements pour l'analyse
                    continue
                
                # Calculer les caractéristiques
                retards = []
                montants = []
                for i in range(1, len(paiements)):
                    date_attendue = paiements[i-1].date_paiement + timedelta(days=30)  # Approximation
                    retard = (paiements[i].date_paiement - date_attendue).days
                    retards.append(max(0, retard))
                    
                    ratio_montant = paiements[i].montant / contrat.loyer if contrat.loyer > 0 else 1.0
                    montants.append(ratio_montant)
                
                retard_moyen = sum(retards) / len(retards) if retards else 0
                retard_max = max(retards) if retards else 0
                ratio_montant_moyen = sum(montants) / len(montants) if montants else 1.0
                nb_retards_significatifs = sum(1 for r in retards if r > 5)
                
                # Préparer les données pour la prédiction
                X_pred = np.array([[retard_moyen, retard_max, ratio_montant_moyen, nb_retards_significatifs]])
                X_pred_scaled = scaler.transform(X_pred)
                
                # Prédire le risque
                risque = float(model.predict(X_pred_scaled)[0])
                
                # Déterminer la catégorie de risque
                categorie_risque = 'faible'
                if risque > 0.7:
                    categorie_risque = 'élevé'
                elif risque > 0.3:
                    categorie_risque = 'moyen'
                
                # Ajouter aux résultats
                resultats.append({
                    'contrat_id': contrat.id,
                    'reference': contrat.reference,
                    'locataire': f"{contrat.locataire.prenom} {contrat.locataire.nom}" if hasattr(contrat, 'locataire') and contrat.locataire else "Inconnu",
                    'bien': Bien.query.get(contrat.bien_id).reference if Bien.query.get(contrat.bien_id) else "Inconnu",
                    'risque_impaye': risque,
                    'categorie_risque': categorie_risque,
                    'indicateurs': {
                        'retard_moyen': float(retard_moyen),
                        'retard_max': float(retard_max),
                        'ratio_montant_moyen': float(ratio_montant_moyen),
                        'nb_retards_significatifs': int(nb_retards_significatifs)
                    },
                    'fiabilite': min(0.9, max(0.5, len(paiements) / 12))  # Plus de paiements = plus fiable
                })
            
            if not resultats:
                return None, "Données insuffisantes pour l'analyse prédictive"
            
            return resultats, None
        except Exception as e:
            logger.error(f"Erreur lors de la prédiction du risque d'impayés: {str(e)}")
            return None, f"Erreur lors de la prédiction: {str(e)}"
    
    @staticmethod
    def predire_valeur_marche(agence_id, bien_id=None):
        """Prédit la valeur de marché des biens immobiliers"""
        try:
            # Filtrer par bien spécifique si demandé
            if bien_id:
                biens = Bien.query.filter_by(id=bien_id, agence_id=agence_id).all()
            else:
                biens = Bien.query.filter_by(agence_id=agence_id).all()
            
            if not biens:
                return None, "Bien(s) non trouvé(s) ou données insuffisantes"
            
            # Préparer les données d'entraînement
            data = []
            for bien in biens:
                # Récupérer les contrats associés au bien
                contrats = Contrat.query.filter_by(bien_id=bien.id).order_by(Contrat.date_debut.desc()).all()
                
                if not contrats:
                    continue
                
                # Utiliser le loyer du contrat le plus récent
                loyer_actuel = contrats[0].loyer if contrats[0].loyer > 0 else None
                
                if loyer_actuel is None:
                    continue
                
                # Calculer les caractéristiques
                surface = bien.surface if hasattr(bien, 'surface') and bien.surface else 0
                nb_pieces = bien.nb_pieces if hasattr(bien, 'nb_pieces') and bien.nb_pieces else 0
                
                # Ajouter aux données d'entraînement
                data.append({
                    'bien_id': bien.id,
                    'type': bien.type,
                    'surface': surface,
                    'nb_pieces': nb_pieces,
                    'loyer': loyer_actuel,
                    # Estimation de la valeur basée sur le loyer (approximation)
                    'valeur': loyer_actuel * 12 * 20  # 20 ans de loyer comme approximation
                })
            
            if len(data) < 5:  # Au moins 5 biens pour l'analyse
                return None, "Données insuffisantes pour l'analyse prédictive"
            
            # Convertir en DataFrame
            df = pd.DataFrame(data)
            
            # Encoder les types de biens
            df['type_appartement'] = (df['type'] == 'appartement').astype(int)
            df['type_maison'] = (df['type'] == 'maison').astype(int)
            df['type_commerce'] = (df['type'] == 'commerce').astype(int)
            df['type_bureau'] = (df['type'] == 'bureau').astype(int)
            
            # Préparer les données pour le modèle
            X = df[['surface', 'nb_pieces', 'loyer', 'type_appartement', 'type_maison', 'type_commerce', 'type_bureau']]
            y = df['valeur']
            
            # Créer et entraîner le modèle
            model = RandomForestRegressor(n_estimators=50, random_state=42)
            model.fit(X, y)
            
            # Prédire la valeur pour chaque bien
            resultats = []
            for bien in biens:
                # Récupérer les contrats associés au bien
                contrats = Contrat.query.filter_by(bien_id=bien.id).order_by(Contrat.date_debut.desc()).all()
                
                if not contrats:
                    continue
                
                # Utiliser le loyer du contrat le plus récent
                loyer_actuel = contrats[0].loyer if contrats[0].loyer > 0 else None
                
                if loyer_actuel is None:
                    continue
                
                # Calculer les caractéristiques
                surface = bien.surface if hasattr(bien, 'surface') and bien.surface else 0
                nb_pieces = bien.nb_pieces if hasattr(bien, 'nb_pieces') and bien.nb_pieces else 0
                
                # Encoder le type de bien
                type_appartement = 1 if bien.type == 'appartement' else 0
                type_maison = 1 if bien.type == 'maison' else 0
                type_commerce = 1 if bien.type == 'commerce' else 0
                type_bureau = 1 if bien.type == 'bureau' else 0
                
                # Préparer les données pour la prédiction
                X_pred = np.array([[surface, nb_pieces, loyer_actuel, type_appartement, type_maison, type_commerce, type_bureau]])
                
                # Prédire la valeur
                valeur_predite = float(model.predict(X_pred)[0])
                
                # Calculer la valeur au m²
                valeur_m2 = valeur_predite / surface if surface > 0 else 0
                
                # Ajouter aux résultats
                resultats.append({
                    'bien_id': bien.id,
                    'reference': bien.reference,
                    'adresse': bien.adresse,
                    'type': bien.type,
                    'surface': surface,
                    'nb_pieces': nb_pieces,
                    'loyer_actuel': float(loyer_actuel),
                    'valeur_predite': float(valeur_predite),
                    'valeur_m2': float(valeur_m2),
                    'fiabilite': min(0.85, max(0.5, len(data) / 20))  # Plus de données = plus fiable
                })
            
            if not resultats:
                return None, "Données insuffisantes pour l'analyse prédictive"
            
            return resultats, None
        except Exception as e:
            logger.error(f"Erreur lors de la prédiction de la valeur de marché: {str(e)}")
            return None, f"Erreur lors de la prédiction: {str(e)}"