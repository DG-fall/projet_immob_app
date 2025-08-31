from app.models import Bien, Contrat, Paiement, Depense, Reversement, Locataire, Bailleur
from app import db
from datetime import datetime, timedelta
from sqlalchemy import func, and_, or_, extract
import calendar

class StatistiqueService:
    @staticmethod
    def get_statistiques_generales(agence_id):
        """Récupère les statistiques générales de l'agence"""
        # Nombre total de biens
        total_biens = Bien.query.filter_by(agence_id=agence_id).count()
        
        # Nombre de biens loués
        biens_loues = Bien.query.filter_by(agence_id=agence_id, statut='loué').count()
        
        # Nombre de biens disponibles
        biens_disponibles = Bien.query.filter_by(agence_id=agence_id, statut='disponible').count()
        
        # Nombre de bailleurs
        total_bailleurs = Bailleur.query.filter_by(agence_id=agence_id).count()
        
        # Nombre de locataires
        total_locataires = Locataire.query.filter_by(agence_id=agence_id).count()
        
        # Nombre de contrats actifs
        contrats_actifs = Contrat.query.filter_by(agence_id=agence_id, statut='actif').count()
        
        # Taux d'occupation
        taux_occupation = (biens_loues / total_biens * 100) if total_biens > 0 else 0
        
        return {
            'total_biens': total_biens,
            'biens_loues': biens_loues,
            'biens_disponibles': biens_disponibles,
            'total_bailleurs': total_bailleurs,
            'total_locataires': total_locataires,
            'contrats_actifs': contrats_actifs,
            'taux_occupation': round(taux_occupation, 2)
        }
    
    @staticmethod
    def get_statistiques_financieres(agence_id, annee=None, mois=None):
        """Récupère les statistiques financières de l'agence"""
        if not annee:
            annee = datetime.utcnow().year
            
        if not mois:
            mois = datetime.utcnow().month
            
        # Début et fin du mois
        debut_mois = datetime(annee, mois, 1)
        dernier_jour = calendar.monthrange(annee, mois)[1]
        fin_mois = datetime(annee, mois, dernier_jour, 23, 59, 59)
        
        # Total des paiements reçus
        total_paiements = db.session.query(func.sum(Paiement.montant)).filter(
            Paiement.agence_id == agence_id,
            Paiement.date_paiement >= debut_mois,
            Paiement.date_paiement <= fin_mois
        ).scalar() or 0
        
        # Total des dépenses
        total_depenses = db.session.query(func.sum(Depense.montant)).filter(
            Depense.agence_id == agence_id,
            Depense.date_depense >= debut_mois,
            Depense.date_depense <= fin_mois
        ).scalar() or 0
        
        # Total des reversements aux bailleurs
        total_reversements = db.session.query(func.sum(Reversement.montant)).filter(
            Reversement.agence_id == agence_id,
            Reversement.date_reversement >= debut_mois,
            Reversement.date_reversement <= fin_mois
        ).scalar() or 0
        
        # Bénéfice net
        benefice_net = total_paiements - total_depenses - total_reversements
        
        return {
            'total_paiements': total_paiements,
            'total_depenses': total_depenses,
            'total_reversements': total_reversements,
            'benefice_net': benefice_net
        }
    
    @staticmethod
    def get_evolution_revenus(agence_id, annee=None):
        """Récupère l'évolution des revenus par mois pour une année donnée"""
        if not annee:
            annee = datetime.utcnow().year
            
        revenus_mensuels = []
        
        for mois in range(1, 13):
            # Début et fin du mois
            debut_mois = datetime(annee, mois, 1)
            dernier_jour = calendar.monthrange(annee, mois)[1]
            fin_mois = datetime(annee, mois, dernier_jour, 23, 59, 59)
            
            # Total des paiements reçus pour le mois
            total_paiements = db.session.query(func.sum(Paiement.montant)).filter(
                Paiement.agence_id == agence_id,
                Paiement.date_paiement >= debut_mois,
                Paiement.date_paiement <= fin_mois
            ).scalar() or 0
            
            revenus_mensuels.append({
                'mois': mois,
                'nom_mois': calendar.month_name[mois],
                'montant': total_paiements
            })
            
        return revenus_mensuels
    
    @staticmethod
    def get_evolution_depenses(agence_id, annee=None):
        """Récupère l'évolution des dépenses par mois pour une année donnée"""
        if not annee:
            annee = datetime.utcnow().year
            
        depenses_mensuelles = []
        
        for mois in range(1, 13):
            # Début et fin du mois
            debut_mois = datetime(annee, mois, 1)
            dernier_jour = calendar.monthrange(annee, mois)[1]
            fin_mois = datetime(annee, mois, dernier_jour, 23, 59, 59)
            
            # Total des dépenses pour le mois
            total_depenses = db.session.query(func.sum(Depense.montant)).filter(
                Depense.agence_id == agence_id,
                Depense.date_depense >= debut_mois,
                Depense.date_depense <= fin_mois
            ).scalar() or 0
            
            depenses_mensuelles.append({
                'mois': mois,
                'nom_mois': calendar.month_name[mois],
                'montant': total_depenses
            })
            
        return depenses_mensuelles
    
    @staticmethod
    def get_repartition_biens_par_type(agence_id):
        """Récupère la répartition des biens par type"""
        types_biens = db.session.query(
            Bien.type_bien,
            func.count(Bien.id).label('count')
        ).filter(
            Bien.agence_id == agence_id
        ).group_by(Bien.type_bien).all()
        
        return [{'type': type_bien, 'count': count} for type_bien, count in types_biens]
    
    @staticmethod
    def get_repartition_revenus_par_type_bien(agence_id, annee=None):
        """Récupère la répartition des revenus par type de bien"""
        if not annee:
            annee = datetime.utcnow().year
            
        debut_annee = datetime(annee, 1, 1)
        fin_annee = datetime(annee, 12, 31, 23, 59, 59)
        
        revenus_par_type = db.session.query(
            Bien.type_bien,
            func.sum(Paiement.montant).label('total')
        ).join(
            Contrat, Contrat.bien_id == Bien.id
        ).join(
            Paiement, Paiement.contrat_id == Contrat.id
        ).filter(
            Bien.agence_id == agence_id,
            Paiement.date_paiement >= debut_annee,
            Paiement.date_paiement <= fin_annee
        ).group_by(Bien.type_bien).all()
        
        return [{'type': type_bien, 'montant': total} for type_bien, total in revenus_par_type]
    
    @staticmethod
    def get_evolution_taux_occupation(agence_id, annee=None):
        """Récupère l'évolution du taux d'occupation par mois pour une année donnée"""
        if not annee:
            annee = datetime.utcnow().year
            
        taux_occupation_mensuel = []
        
        for mois in range(1, 13):
            # Dernier jour du mois
            dernier_jour = calendar.monthrange(annee, mois)[1]
            date_reference = datetime(annee, mois, dernier_jour)
            
            # Nombre total de biens à cette date
            total_biens = Bien.query.filter(
                Bien.agence_id == agence_id,
                Bien.date_creation <= date_reference
            ).count()
            
            # Nombre de biens loués à cette date
            biens_loues = Contrat.query.join(Bien).filter(
                Bien.agence_id == agence_id,
                Contrat.date_debut <= date_reference,
                or_(
                    Contrat.date_fin >= date_reference,
                    Contrat.date_fin == None
                ),
                Contrat.statut == 'actif'
            ).count()
            
            # Calcul du taux d'occupation
            taux = (biens_loues / total_biens * 100) if total_biens > 0 else 0
            
            taux_occupation_mensuel.append({
                'mois': mois,
                'nom_mois': calendar.month_name[mois],
                'taux': round(taux, 2)
            })
            
        return taux_occupation_mensuel
    
    @staticmethod
    def get_performance_bailleurs(agence_id, annee=None):
        """Récupère les performances des bailleurs pour une année donnée"""
        if not annee:
            annee = datetime.utcnow().year
            
        debut_annee = datetime(annee, 1, 1)
        fin_annee = datetime(annee, 12, 31, 23, 59, 59)
        
        # Récupération de tous les bailleurs
        bailleurs = Bailleur.query.filter_by(agence_id=agence_id).all()
        
        performances = []
        
        for bailleur in bailleurs:
            # Revenus bruts (paiements des locataires)
            revenus_bruts = db.session.query(func.sum(Paiement.montant)).join(
                Contrat, Paiement.contrat_id == Contrat.id
            ).join(
                Bien, Contrat.bien_id == Bien.id
            ).filter(
                Bien.bailleur_id == bailleur.id,
                Paiement.date_paiement >= debut_annee,
                Paiement.date_paiement <= fin_annee
            ).scalar() or 0
            
            # Dépenses (charges imputables au bailleur)
            depenses = db.session.query(func.sum(Depense.montant)).join(
                Bien, Depense.bien_id == Bien.id
            ).filter(
                Bien.bailleur_id == bailleur.id,
                Depense.imputable_bailleur == True,
                Depense.date_depense >= debut_annee,
                Depense.date_depense <= fin_annee
            ).scalar() or 0
            
            # Frais de gestion (montant des reversements - revenus bruts)
            reversements = db.session.query(func.sum(Reversement.montant)).filter(
                Reversement.bailleur_id == bailleur.id,
                Reversement.date_reversement >= debut_annee,
                Reversement.date_reversement <= fin_annee
            ).scalar() or 0
            
            frais_gestion = revenus_bruts - reversements
            
            # Revenus nets (reversements)
            revenus_nets = reversements
            
            performances.append({
                'bailleur_id': bailleur.id,
                'nom': f"{bailleur.nom} {bailleur.prenom}",
                'revenus_bruts': revenus_bruts,
                'depenses': depenses,
                'frais_gestion': frais_gestion,
                'revenus_nets': revenus_nets
            })
            
        return performances
    
    @staticmethod
    def get_rentabilite_biens(agence_id, annee=None):
        """Calcule la rentabilité des biens pour une année donnée"""
        if not annee:
            annee = datetime.utcnow().year
            
        debut_annee = datetime(annee, 1, 1)
        fin_annee = datetime(annee, 12, 31, 23, 59, 59)
        
        # Récupération de tous les biens
        biens = Bien.query.filter_by(agence_id=agence_id).all()
        
        rentabilites = []
        
        for bien in biens:
            # Revenus (paiements des locataires)
            revenus = db.session.query(func.sum(Paiement.montant)).join(
                Contrat, Paiement.contrat_id == Contrat.id
            ).filter(
                Contrat.bien_id == bien.id,
                Paiement.date_paiement >= debut_annee,
                Paiement.date_paiement <= fin_annee
            ).scalar() or 0
            
            # Dépenses
            depenses = db.session.query(func.sum(Depense.montant)).filter(
                Depense.bien_id == bien.id,
                Depense.date_depense >= debut_annee,
                Depense.date_depense <= fin_annee
            ).scalar() or 0
            
            # Bénéfice net
            benefice_net = revenus - depenses
            
            # Rentabilité (bénéfice net / valeur du bien * 100)
            rentabilite = (benefice_net / bien.valeur_achat * 100) if bien.valeur_achat and bien.valeur_achat > 0 else 0
            
            # Taux d'occupation (nombre de jours loués / 365 * 100)
            jours_loues = 0
            contrats = Contrat.query.filter(
                Contrat.bien_id == bien.id,
                or_(
                    and_(Contrat.date_debut <= debut_annee, Contrat.date_fin >= debut_annee),
                    and_(Contrat.date_debut >= debut_annee, Contrat.date_debut <= fin_annee)
                )
            ).all()
            
            for contrat in contrats:
                date_debut_effective = max(contrat.date_debut, debut_annee)
                date_fin_effective = min(contrat.date_fin, fin_annee) if contrat.date_fin else fin_annee
                jours_loues += (date_fin_effective - date_debut_effective).days + 1
            
            taux_occupation = (jours_loues / 365 * 100) if jours_loues > 0 else 0
            
            rentabilites.append({
                'bien_id': bien.id,
                'reference': bien.reference,
                'adresse': bien.adresse,
                'type_bien': bien.type_bien,
                'revenus': revenus,
                'depenses': depenses,
                'benefice_net': benefice_net,
                'rentabilite': round(rentabilite, 2),
                'taux_occupation': round(taux_occupation, 2)
            })
            
        return rentabilites
    
    @staticmethod
    def get_analyse_impayés(agence_id):
        """Analyse les impayés et les retards de paiement"""
        aujourd_hui = datetime.utcnow().date()
        
        # Récupération des contrats actifs
        contrats_actifs = Contrat.query.filter_by(agence_id=agence_id, statut='actif').all()
        
        impayés = []
        
        for contrat in contrats_actifs:
            # Calcul du montant dû jusqu'à aujourd'hui
            mois_ecoules = (aujourd_hui.year - contrat.date_debut.year) * 12 + aujourd_hui.month - contrat.date_debut.month
            if aujourd_hui.day < contrat.date_debut.day:
                mois_ecoules -= 1
                
            montant_du = mois_ecoules * contrat.loyer_mensuel
            
            # Montant total payé
            montant_paye = db.session.query(func.sum(Paiement.montant)).filter(
                Paiement.contrat_id == contrat.id
            ).scalar() or 0
            
            # Calcul de l'impayé
            impaye = montant_du - montant_paye
            
            if impaye > 0:
                # Récupération du dernier paiement
                dernier_paiement = Paiement.query.filter_by(contrat_id=contrat.id).order_by(Paiement.date_paiement.desc()).first()
                
                # Calcul du retard en jours
                retard_jours = 0
                if dernier_paiement:
                    date_dernier_paiement = dernier_paiement.date_paiement.date()
                    date_paiement_attendue = date_dernier_paiement.replace(month=date_dernier_paiement.month + 1)
                    if date_paiement_attendue.month == 1:
                        date_paiement_attendue = date_paiement_attendue.replace(year=date_paiement_attendue.year + 1)
                    retard_jours = (aujourd_hui - date_paiement_attendue).days
                else:
                    # Si aucun paiement, le retard est calculé depuis la date de début du contrat
                    retard_jours = (aujourd_hui - contrat.date_debut.date()).days
                
                impayés.append({
                    'contrat_id': contrat.id,
                    'reference_contrat': contrat.numero_contrat,
                    'locataire': Locataire.query.get(contrat.locataire_id).nom + ' ' + Locataire.query.get(contrat.locataire_id).prenom,
                    'bien': Bien.query.get(contrat.bien_id).reference,
                    'montant_du': montant_du,
                    'montant_paye': montant_paye,
                    'impaye': impaye,
                    'retard_jours': max(0, retard_jours)
                })
            
        return impayés