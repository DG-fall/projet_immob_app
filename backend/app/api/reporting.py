from flask import request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models import User, Bien, Contrat, Paiement, Depense, Reversement, Bailleur, Locataire
from app.api import reporting_bp
from sqlalchemy import func, and_, extract
from datetime import datetime, timedelta

@reporting_bp.route('/dashboard', methods=['GET'])
@jwt_required()
def get_dashboard_data():
    """Récupération des données pour le tableau de bord"""
    current_user_id = get_jwt_identity()
    current_user = User.query.get(current_user_id)

    if not current_user:
        return jsonify({"msg": "User not found"}), 404

    agence_id = current_user.agence_id

    # Statistiques générales
    nb_biens = Bien.query.filter_by(agence_id=agence_id).count()
    nb_biens_loues = Bien.query.filter_by(agence_id=agence_id, statut='LOUE').count()
    nb_biens_disponibles = Bien.query.filter_by(agence_id=agence_id, statut='DISPONIBLE').count()
    nb_bailleurs = Bailleur.query.filter_by(agence_id=agence_id).count()
    nb_locataires = Locataire.query.filter_by(agence_id=agence_id).count()
    nb_contrats_actifs = Contrat.query.filter_by(agence_id=agence_id, statut='ACTIF').count()

    # Calcul des revenus du mois en cours
    debut_mois = datetime.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    fin_mois = (debut_mois.replace(month=debut_mois.month % 12 + 1, day=1) - timedelta(days=1))
    if debut_mois.month == 12:
        fin_mois = debut_mois.replace(year=debut_mois.year + 1, month=1, day=1) - timedelta(days=1)

    revenus_mois = db.session.query(func.sum(Paiement.montant)).filter(
        Paiement.agence_id == agence_id,
        Paiement.statut == 'VALIDE',
        Paiement.date_paiement >= debut_mois,
        Paiement.date_paiement <= fin_mois
    ).scalar() or 0

    depenses_mois = db.session.query(func.sum(Depense.montant)).filter(
        Depense.agence_id == agence_id,
        Depense.statut == 'VALIDE',
        Depense.date_depense >= debut_mois,
        Depense.date_depense <= fin_mois
    ).scalar() or 0

    reversements_mois = db.session.query(func.sum(Reversement.montant_net)).filter(
        Reversement.agence_id == agence_id,
        Reversement.statut == 'VALIDE',
        Reversement.date_reversement >= debut_mois,
        Reversement.date_reversement <= fin_mois
    ).scalar() or 0

    # Taux d'occupation des biens
    taux_occupation = (nb_biens_loues / nb_biens * 100) if nb_biens > 0 else 0

    # Paiements en retard
    contrats_actifs = Contrat.query.filter_by(agence_id=agence_id, statut='ACTIF').all()
    nb_paiements_retard = 0
    for contrat in contrats_actifs:
        # Vérification si le paiement du mois en cours existe
        paiement_mois = Paiement.query.filter(
            Paiement.contrat_id == contrat.id,
            Paiement.periode_debut <= debut_mois,
            Paiement.periode_fin >= fin_mois
        ).first()
        if not paiement_mois:
            nb_paiements_retard += 1

    return jsonify({
        "statistiques_generales": {
            "nb_biens": nb_biens,
            "nb_biens_loues": nb_biens_loues,
            "nb_biens_disponibles": nb_biens_disponibles,
            "nb_bailleurs": nb_bailleurs,
            "nb_locataires": nb_locataires,
            "nb_contrats_actifs": nb_contrats_actifs,
            "taux_occupation": taux_occupation
        },
        "finances": {
            "revenus_mois": revenus_mois,
            "depenses_mois": depenses_mois,
            "reversements_mois": reversements_mois,
            "benefice_mois": revenus_mois - depenses_mois - reversements_mois
        },
        "alertes": {
            "nb_paiements_retard": nb_paiements_retard
        }
    }), 200

@reporting_bp.route('/revenus-mensuels', methods=['GET'])
@jwt_required()
def get_revenus_mensuels():
    """Récupération des revenus mensuels sur une période"""
    current_user_id = get_jwt_identity()
    current_user = User.query.get(current_user_id)

    if not current_user:
        return jsonify({"msg": "User not found"}), 404

    agence_id = current_user.agence_id

    # Paramètres de la requête
    annee = request.args.get('annee', datetime.now().year, type=int)

    # Requête pour obtenir les revenus mensuels
    revenus_mensuels = db.session.query(
        extract('month', Paiement.date_paiement).label('mois'),
        func.sum(Paiement.montant).label('montant')
    ).filter(
        Paiement.agence_id == agence_id,
        Paiement.statut == 'VALIDE',
        extract('year', Paiement.date_paiement) == annee
    ).group_by('mois').all()

    # Formatage des résultats
    resultats = []
    for mois in range(1, 13):
        montant = 0
        for rm in revenus_mensuels:
            if int(rm.mois) == mois:
                montant = float(rm.montant)
                break
        resultats.append({
            "mois": mois,
            "montant": montant
        })

    return jsonify(resultats), 200

@reporting_bp.route('/depenses-mensuelles', methods=['GET'])
@jwt_required()
def get_depenses_mensuelles():
    """Récupération des dépenses mensuelles sur une période"""
    current_user_id = get_jwt_identity()
    current_user = User.query.get(current_user_id)

    if not current_user:
        return jsonify({"msg": "User not found"}), 404

    agence_id = current_user.agence_id

    # Paramètres de la requête
    annee = request.args.get('annee', datetime.now().year, type=int)

    # Requête pour obtenir les dépenses mensuelles
    depenses_mensuelles = db.session.query(
        extract('month', Depense.date_depense).label('mois'),
        func.sum(Depense.montant).label('montant')
    ).filter(
        Depense.agence_id == agence_id,
        Depense.statut == 'VALIDE',
        extract('year', Depense.date_depense) == annee
    ).group_by('mois').all()

    # Formatage des résultats
    resultats = []
    for mois in range(1, 13):
        montant = 0
        for dm in depenses_mensuelles:
            if int(dm.mois) == mois:
                montant = float(dm.montant)
                break
        resultats.append({
            "mois": mois,
            "montant": montant
        })

    return jsonify(resultats), 200

@reporting_bp.route('/revenus-par-type-bien', methods=['GET'])
@jwt_required()
def get_revenus_par_type_bien():
    """Récupération des revenus par type de bien"""
    current_user_id = get_jwt_identity()
    current_user = User.query.get(current_user_id)

    if not current_user:
        return jsonify({"msg": "User not found"}), 404

    agence_id = current_user.agence_id

    # Paramètres de la requête
    annee = request.args.get('annee', datetime.now().year, type=int)

    # Requête pour obtenir les revenus par type de bien
    revenus_par_type = db.session.query(
        Bien.type_bien,
        func.sum(Paiement.montant).label('montant')
    ).join(Contrat, Contrat.bien_id == Bien.id)\
     .join(Paiement, Paiement.contrat_id == Contrat.id)\
     .filter(
        Bien.agence_id == agence_id,
        Paiement.statut == 'VALIDE',
        extract('year', Paiement.date_paiement) == annee
    ).group_by(Bien.type_bien).all()

    # Formatage des résultats
    resultats = []
    for rpt in revenus_par_type:
        resultats.append({
            "type_bien": rpt.type_bien,
            "montant": float(rpt.montant)
        })

    return jsonify(resultats), 200

@reporting_bp.route('/taux-occupation', methods=['GET'])
@jwt_required()
def get_taux_occupation():
    """Récupération du taux d'occupation des biens par mois"""
    current_user_id = get_jwt_identity()
    current_user = User.query.get(current_user_id)

    if not current_user:
        return jsonify({"msg": "User not found"}), 404

    agence_id = current_user.agence_id

    # Paramètres de la requête
    annee = request.args.get('annee', datetime.now().year, type=int)

    # Nombre total de biens
    nb_biens_total = Bien.query.filter_by(agence_id=agence_id).count()

    if nb_biens_total == 0:
        return jsonify([{"mois": m, "taux": 0} for m in range(1, 13)]), 200

    # Requête pour obtenir le nombre de biens loués par mois
    # Cette requête est simplifiée et pourrait ne pas être précise dans tous les cas
    resultats = []
    for mois in range(1, 13):
        debut_mois = datetime(annee, mois, 1)
        fin_mois = (debut_mois.replace(month=mois % 12 + 1, day=1) - timedelta(days=1))
        if mois == 12:
            fin_mois = debut_mois.replace(year=annee + 1, month=1, day=1) - timedelta(days=1)

        nb_biens_loues = Contrat.query.filter(
            Contrat.agence_id == agence_id,
            Contrat.statut == 'ACTIF',
            Contrat.date_debut <= fin_mois,
            or_(Contrat.date_fin.is_(None), Contrat.date_fin >= debut_mois)
        ).distinct(Contrat.bien_id).count()

        taux = (nb_biens_loues / nb_biens_total) * 100

        resultats.append({
            "mois": mois,
            "taux": taux
        })

    return jsonify(resultats), 200

@reporting_bp.route('/performance-bailleurs', methods=['GET'])
@jwt_required()
def get_performance_bailleurs():
    """Récupération des performances des bailleurs (revenus générés)"""
    current_user_id = get_jwt_identity()
    current_user = User.query.get(current_user_id)

    if not current_user:
        return jsonify({"msg": "User not found"}), 404

    agence_id = current_user.agence_id

    # Paramètres de la requête
    annee = request.args.get('annee', datetime.now().year, type=int)

    # Requête pour obtenir les revenus par bailleur
    revenus_par_bailleur = db.session.query(
        Bailleur.id,
        Bailleur.nom,
        Bailleur.prenom,
        func.sum(Paiement.montant).label('revenus_bruts'),
        func.sum(Depense.montant).label('depenses')
    ).join(Bien, Bien.bailleur_id == Bailleur.id)\
     .join(Contrat, Contrat.bien_id == Bien.id)\
     .join(Paiement, Paiement.contrat_id == Contrat.id)\
     .outerjoin(Depense, and_(Depense.bien_id == Bien.id, Depense.imputable_bailleur == True))\
     .filter(
        Bailleur.agence_id == agence_id,
        Paiement.statut == 'VALIDE',
        extract('year', Paiement.date_paiement) == annee
    ).group_by(Bailleur.id, Bailleur.nom, Bailleur.prenom).all()

    # Formatage des résultats
    resultats = []
    for rpb in revenus_par_bailleur:
        revenus_bruts = float(rpb.revenus_bruts) if rpb.revenus_bruts else 0
        depenses = float(rpb.depenses) if rpb.depenses else 0
        
        # Calcul des frais de gérance
        bailleur = Bailleur.query.get(rpb.id)
        taux_gerance = bailleur.taux_gerance or bailleur.agence.taux_gerance_defaut
        frais_gerance = (revenus_bruts * taux_gerance) / 100
        
        # Calcul du revenu net
        revenu_net = revenus_bruts - depenses - frais_gerance
        
        resultats.append({
            "bailleur_id": rpb.id,
            "nom": rpb.nom,
            "prenom": rpb.prenom,
            "revenus_bruts": revenus_bruts,
            "depenses": depenses,
            "frais_gerance": frais_gerance,
            "revenu_net": revenu_net
        })

    return jsonify(resultats), 200