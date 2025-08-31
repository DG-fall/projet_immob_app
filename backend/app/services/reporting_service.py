from app.models import Bien, Bailleur, Locataire, Contrat, Paiement, Depense, Reversement
from app import db
from datetime import datetime, timedelta
from sqlalchemy import and_, func, extract
from calendar import monthrange

class ReportingService:
    @staticmethod
    def get_dashboard_data(agence_id):
        """Récupère les données pour le tableau de bord"""
        # Statistiques générales
        nb_biens = Bien.query.filter_by(agence_id=agence_id).count()
        nb_biens_loues = Bien.query.filter_by(agence_id=agence_id, statut='loué').count()
        nb_biens_disponibles = Bien.query.filter_by(agence_id=agence_id, statut='disponible').count()
        nb_bailleurs = Bailleur.query.filter_by(agence_id=agence_id).count()
        nb_locataires = Locataire.query.filter_by(agence_id=agence_id).count()
        nb_contrats_actifs = Contrat.query.filter(
            and_(
                Contrat.agence_id == agence_id,
                Contrat.statut.in_(['actif', 'en_cours'])
            )
        ).count()
        
        # Taux d'occupation
        taux_occupation = 0
        if nb_biens > 0:
            taux_occupation = (nb_biens_loues / nb_biens) * 100
        
        # Finances du mois en cours
        today = datetime.utcnow()
        first_day = datetime(today.year, today.month, 1)
        last_day = datetime(today.year, today.month, monthrange(today.year, today.month)[1])
        
        revenus_mois = db.session.query(func.sum(Paiement.montant)).filter(
            and_(
                Paiement.agence_id == agence_id,
                Paiement.date_paiement >= first_day,
                Paiement.date_paiement <= last_day,
                Paiement.statut == 'validé'
            )
        ).scalar() or 0
        
        depenses_mois = db.session.query(func.sum(Depense.montant)).filter(
            and_(
                Depense.agence_id == agence_id,
                Depense.date_depense >= first_day,
                Depense.date_depense <= last_day,
                Depense.statut == 'validée'
            )
        ).scalar() or 0
        
        reversements_mois = db.session.query(func.sum(Reversement.montant_net)).filter(
            and_(
                Reversement.agence_id == agence_id,
                Reversement.date_reversement >= first_day,
                Reversement.date_reversement <= last_day,
                Reversement.statut.in_(['validé', 'payé'])
            )
        ).scalar() or 0
        
        profit_mois = revenus_mois - depenses_mois - reversements_mois
        
        # Alertes (paiements en retard)
        today = datetime.utcnow().date()
        contrats_actifs = Contrat.query.filter(
            and_(
                Contrat.agence_id == agence_id,
                Contrat.statut.in_(['actif', 'en_cours'])
            )
        ).all()
        
        paiements_en_retard = []
        for contrat in contrats_actifs:
            # Vérification si le paiement du mois en cours a été effectué
            paiement_mois = Paiement.query.filter(
                and_(
                    Paiement.contrat_id == contrat.id,
                    Paiement.periode_debut <= today,
                    Paiement.periode_fin >= today,
                    Paiement.statut == 'validé'
                )
            ).first()
            
            if not paiement_mois:
                # Récupération des informations du locataire et du bien
                locataire = Locataire.query.get(contrat.locataire_id)
                bien = Bien.query.get(contrat.bien_id)
                
                if locataire and bien:
                    paiements_en_retard.append({
                        'contrat_id': contrat.id,
                        'numero_contrat': contrat.numero_contrat,
                        'locataire': f"{locataire.nom} {locataire.prenom}",
                        'bien': bien.adresse,
                        'loyer': contrat.loyer_mensuel + contrat.charges_mensuelles,
                        'jours_retard': (today - first_day.date()).days
                    })
        
        return {
            'statistiques': {
                'nb_biens': nb_biens,
                'nb_biens_loues': nb_biens_loues,
                'nb_biens_disponibles': nb_biens_disponibles,
                'nb_bailleurs': nb_bailleurs,
                'nb_locataires': nb_locataires,
                'nb_contrats_actifs': nb_contrats_actifs,
                'taux_occupation': taux_occupation
            },
            'finances': {
                'revenus_mois': revenus_mois,
                'depenses_mois': depenses_mois,
                'reversements_mois': reversements_mois,
                'profit_mois': profit_mois
            },
            'alertes': {
                'paiements_en_retard': paiements_en_retard
            }
        }
    
    @staticmethod
    def get_revenus_mensuels(agence_id, annee):
        """Récupère les revenus mensuels pour une année donnée"""
        revenus = []
        
        for mois in range(1, 13):
            montant = db.session.query(func.sum(Paiement.montant)).filter(
                and_(
                    Paiement.agence_id == agence_id,
                    extract('year', Paiement.date_paiement) == annee,
                    extract('month', Paiement.date_paiement) == mois,
                    Paiement.statut == 'validé'
                )
            ).scalar() or 0
            
            revenus.append({
                'mois': mois,
                'montant': montant
            })
        
        return revenus
    
    @staticmethod
    def get_depenses_mensuelles(agence_id, annee):
        """Récupère les dépenses mensuelles pour une année donnée"""
        depenses = []
        
        for mois in range(1, 13):
            montant = db.session.query(func.sum(Depense.montant)).filter(
                and_(
                    Depense.agence_id == agence_id,
                    extract('year', Depense.date_depense) == annee,
                    extract('month', Depense.date_depense) == mois,
                    Depense.statut == 'validée'
                )
            ).scalar() or 0
            
            depenses.append({
                'mois': mois,
                'montant': montant
            })
        
        return depenses
    
    @staticmethod
    def get_revenus_par_type_bien(agence_id, annee):
        """Récupère les revenus groupés par type de bien pour une année donnée"""
        # Récupération des types de biens distincts
        types_biens = db.session.query(Bien.type_bien).filter(
            Bien.agence_id == agence_id
        ).distinct().all()
        
        revenus_par_type = []
        
        for type_bien in types_biens:
            type_bien = type_bien[0]  # Extraction de la valeur du tuple
            
            # Récupération des biens de ce type
            biens = Bien.query.filter_by(agence_id=agence_id, type_bien=type_bien).all()
            bien_ids = [bien.id for bien in biens]
            
            # Récupération des contrats pour ces biens
            contrats = Contrat.query.filter(
                and_(
                    Contrat.agence_id == agence_id,
                    Contrat.bien_id.in_(bien_ids)
                )
            ).all()
            contrat_ids = [contrat.id for contrat in contrats]
            
            # Calcul des revenus pour ces contrats sur l'année
            montant = db.session.query(func.sum(Paiement.montant)).filter(
                and_(
                    Paiement.agence_id == agence_id,
                    Paiement.contrat_id.in_(contrat_ids),
                    extract('year', Paiement.date_paiement) == annee,
                    Paiement.statut == 'validé'
                )
            ).scalar() or 0
            
            revenus_par_type.append({
                'type_bien': type_bien,
                'montant': montant
            })
        
        return revenus_par_type
    
    @staticmethod
    def get_taux_occupation(agence_id, annee):
        """Récupère le taux d'occupation mensuel des biens pour une année donnée"""
        taux_occupation = []
        
        for mois in range(1, 13):
            # Nombre total de biens à la fin du mois
            date_fin_mois = datetime(annee, mois, monthrange(annee, mois)[1])
            
            nb_biens = Bien.query.filter(
                and_(
                    Bien.agence_id == agence_id,
                    Bien.date_creation <= date_fin_mois
                )
            ).count()
            
            # Nombre de biens loués à la fin du mois
            nb_biens_loues = Bien.query.filter(
                and_(
                    Bien.agence_id == agence_id,
                    Bien.date_creation <= date_fin_mois,
                    Bien.statut == 'loué'
                )
            ).count()
            
            # Calcul du taux d'occupation
            taux = 0
            if nb_biens > 0:
                taux = (nb_biens_loues / nb_biens) * 100
            
            taux_occupation.append({
                'mois': mois,
                'taux': taux
            })
        
        return taux_occupation
    
    @staticmethod
    def get_performance_bailleurs(agence_id, annee):
        """Récupère les données de performance des bailleurs pour une année donnée"""
        # Récupération de tous les bailleurs de l'agence
        bailleurs = Bailleur.query.filter_by(agence_id=agence_id).all()
        
        performance_bailleurs = []
        
        for bailleur in bailleurs:
            # Récupération des biens du bailleur
            biens = Bien.query.filter_by(bailleur_id=bailleur.id, agence_id=agence_id).all()
            bien_ids = [bien.id for bien in biens]
            
            # Si le bailleur n'a pas de biens, on passe au suivant
            if not bien_ids:
                continue
            
            # Récupération des contrats pour ces biens
            contrats = Contrat.query.filter(
                and_(
                    Contrat.agence_id == agence_id,
                    Contrat.bien_id.in_(bien_ids)
                )
            ).all()
            contrat_ids = [contrat.id for contrat in contrats]
            
            # Calcul des revenus bruts (loyers perçus)
            revenus_bruts = db.session.query(func.sum(Paiement.montant)).filter(
                and_(
                    Paiement.agence_id == agence_id,
                    Paiement.contrat_id.in_(contrat_ids),
                    extract('year', Paiement.date_paiement) == annee,
                    Paiement.statut == 'validé'
                )
            ).scalar() or 0
            
            # Calcul des dépenses
            depenses = db.session.query(func.sum(Depense.montant)).filter(
                and_(
                    Depense.agence_id == agence_id,
                    Depense.bien_id.in_(bien_ids),
                    extract('year', Depense.date_depense) == annee,
                    Depense.statut == 'validée',
                    Depense.imputable_bailleur == True
                )
            ).scalar() or 0
            
            # Calcul des frais de gestion
            taux_commission = bailleur.taux_commission or 0.08  # 8% par défaut
            frais_gerance = revenus_bruts * taux_commission
            
            # Calcul du revenu net
            revenu_net = revenus_bruts - depenses - frais_gerance
            
            performance_bailleurs.append({
                'bailleur_id': bailleur.id,
                'bailleur_nom': f"{bailleur.nom} {bailleur.prenom}",
                'revenus_bruts': revenus_bruts,
                'depenses': depenses,
                'frais_gerance': frais_gerance,
                'revenu_net': revenu_net
            })
        
        return performance_bailleurs