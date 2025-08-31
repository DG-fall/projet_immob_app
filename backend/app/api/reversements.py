from flask import request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models import Reversement, User, Bailleur, Paiement, Depense, Contrat, Bien
from app.api import reversements_bp
from datetime import datetime
from sqlalchemy import and_, func

@reversements_bp.route('/', methods=['GET'])
@jwt_required()
def get_reversements():
    """Récupération de la liste des reversements de l'agence de l'utilisateur"""
    current_user_id = get_jwt_identity()
    current_user = User.query.get(current_user_id)

    if not current_user:
        return jsonify({"msg": "User not found"}), 404

    # Filtrage par agence de l'utilisateur
    reversements = Reversement.query.filter_by(agence_id=current_user.agence_id).all()
    return jsonify([reversement.to_dict() for reversement in reversements]), 200

@reversements_bp.route('/<int:id>', methods=['GET'])
@jwt_required()
def get_reversement(id):
    """Récupération des détails d'un reversement"""
    current_user_id = get_jwt_identity()
    current_user = User.query.get(current_user_id)

    if not current_user:
        return jsonify({"msg": "User not found"}), 404

    reversement = Reversement.query.get(id)
    if not reversement:
        return jsonify({"msg": "Transfer not found"}), 404

    # Vérification que le reversement appartient à l'agence de l'utilisateur
    if reversement.agence_id != current_user.agence_id:
        return jsonify({"msg": "Unauthorized"}), 403

    return jsonify(reversement.to_dict()), 200

@reversements_bp.route('/calculer/<int:bailleur_id>', methods=['POST'])
@jwt_required()
def calculer_reversement(bailleur_id):
    """Calcul du montant à reverser pour un bailleur sur une période donnée"""
    current_user_id = get_jwt_identity()
    current_user = User.query.get(current_user_id)

    if not current_user:
        return jsonify({"msg": "User not found"}), 404

    # Vérification que le bailleur existe et appartient à l'agence de l'utilisateur
    bailleur = Bailleur.query.get(bailleur_id)
    if not bailleur or bailleur.agence_id != current_user.agence_id:
        return jsonify({"msg": "Invalid landlord ID"}), 400

    if not request.is_json:
        return jsonify({"msg": "Missing JSON in request"}), 400

    data = request.json
    required_fields = ['periode_debut', 'periode_fin']
    for field in required_fields:
        if field not in data:
            return jsonify({"msg": f"Missing {field}"}), 400

    periode_debut = data['periode_debut']
    periode_fin = data['periode_fin']

    # Récupération des biens du bailleur
    biens = Bien.query.filter_by(bailleur_id=bailleur_id, agence_id=current_user.agence_id).all()
    biens_ids = [bien.id for bien in biens]

    # Si le bailleur n'a pas de biens, on renvoie un montant de 0
    if not biens_ids:
        return jsonify({
            "montant_loyers": 0,
            "montant_frais_gerance": 0,
            "montant_depenses": 0,
            "montant_remboursement_pret": 0,
            "montant_net": 0
        }), 200

    # Récupération des contrats associés aux biens
    contrats = Contrat.query.filter(Contrat.bien_id.in_(biens_ids), Contrat.agence_id == current_user.agence_id).all()
    contrats_ids = [contrat.id for contrat in contrats]

    # Calcul du montant total des loyers perçus sur la période
    montant_loyers = 0
    if contrats_ids:
        paiements = Paiement.query.filter(
            Paiement.contrat_id.in_(contrats_ids),
            Paiement.agence_id == current_user.agence_id,
            Paiement.statut == 'VALIDE',
            Paiement.date_paiement >= periode_debut,
            Paiement.date_paiement <= periode_fin
        ).all()
        montant_loyers = sum(paiement.montant for paiement in paiements)

    # Calcul des frais de gérance
    taux_gerance = bailleur.taux_gerance or bailleur.agence.taux_gerance_defaut
    montant_frais_gerance = (montant_loyers * taux_gerance) / 100

    # Calcul des dépenses imputables au bailleur sur la période
    montant_depenses = 0
    if biens_ids:
        depenses = Depense.query.filter(
            Depense.bien_id.in_(biens_ids),
            Depense.agence_id == current_user.agence_id,
            Depense.statut == 'VALIDE',
            Depense.imputable_bailleur == True,
            Depense.date_depense >= periode_debut,
            Depense.date_depense <= periode_fin
        ).all()
        montant_depenses = sum(depense.montant for depense in depenses)

    # Calcul du remboursement des prêts (si applicable)
    montant_remboursement_pret = 0
    # Cette partie pourrait être implémentée si le modèle de prêt est disponible

    # Calcul du montant net à reverser
    montant_net = montant_loyers - montant_frais_gerance - montant_depenses - montant_remboursement_pret

    return jsonify({
        "montant_loyers": montant_loyers,
        "montant_frais_gerance": montant_frais_gerance,
        "montant_depenses": montant_depenses,
        "montant_remboursement_pret": montant_remboursement_pret,
        "montant_net": montant_net
    }), 200

@reversements_bp.route('/', methods=['POST'])
@jwt_required()
def create_reversement():
    """Création d'un nouveau reversement"""
    current_user_id = get_jwt_identity()
    current_user = User.query.get(current_user_id)

    if not current_user:
        return jsonify({"msg": "User not found"}), 404

    if not request.is_json:
        return jsonify({"msg": "Missing JSON in request"}), 400

    data = request.json
    required_fields = ['bailleur_id', 'periode_debut', 'periode_fin', 'montant_loyers', 'montant_frais_gerance', 'montant_net']
    for field in required_fields:
        if field not in data:
            return jsonify({"msg": f"Missing {field}"}), 400

    # Vérification que le bailleur existe et appartient à l'agence de l'utilisateur
    bailleur = Bailleur.query.get(data['bailleur_id'])
    if not bailleur or bailleur.agence_id != current_user.agence_id:
        return jsonify({"msg": "Invalid landlord ID"}), 400

    # Parsing des dates YYYY-MM-DD vers objets date (SQLAlchemy Date attend un date)
    try:
        periode_debut = datetime.strptime(data['periode_debut'], '%Y-%m-%d').date()
        periode_fin = datetime.strptime(data['periode_fin'], '%Y-%m-%d').date()
    except Exception:
        return jsonify({"msg": "Invalid date format for periode_debut or periode_fin. Use YYYY-MM-DD"}), 400

    date_reversement = None
    if data.get('date_reversement'):
        try:
            date_reversement = datetime.strptime(data['date_reversement'], '%Y-%m-%d').date()
        except Exception:
            return jsonify({"msg": "Invalid date format for date_reversement. Use YYYY-MM-DD"}), 400

    # Création du nouveau reversement
    new_reversement = Reversement(
        agence_id=current_user.agence_id,
        bailleur_id=data['bailleur_id'],
        periode_debut=periode_debut,
        periode_fin=periode_fin,
        montant_loyers=data['montant_loyers'],
        montant_frais_gerance=data['montant_frais_gerance'],
        montant_depenses=data.get('montant_depenses', 0),
        montant_remboursement_pret=data.get('montant_remboursement_pret', 0),
        montant_net=data['montant_net'],
        date_reversement=date_reversement,
        mode_reversement=data.get('mode_reversement', 'VIREMENT'),
        reference_virement=data.get('reference_virement'),
        statut=data.get('statut', 'CALCULE'),
        notes=data.get('notes')
    )

    try:
        db.session.add(new_reversement)
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return jsonify({"msg": "create_reversement_failed", "error": str(e)}), 500

    return jsonify(new_reversement.to_dict()), 201

@reversements_bp.route('/<int:id>', methods=['PUT'])
@jwt_required()
def update_reversement(id):
    """Mise à jour d'un reversement"""
    current_user_id = get_jwt_identity()
    current_user = User.query.get(current_user_id)

    if not current_user:
        return jsonify({"msg": "User not found"}), 404

    reversement = Reversement.query.get(id)
    if not reversement:
        return jsonify({"msg": "Transfer not found"}), 404

    # Vérification que le reversement appartient à l'agence de l'utilisateur
    if reversement.agence_id != current_user.agence_id:
        return jsonify({"msg": "Unauthorized"}), 403

    if not request.is_json:
        return jsonify({"msg": "Missing JSON in request"}), 400

    data = request.json

    # Mise à jour des champs du reversement (avec parsing des dates)
    if 'periode_debut' in data:
        try:
            reversement.periode_debut = datetime.strptime(data['periode_debut'], '%Y-%m-%d').date()
        except Exception:
            return jsonify({"msg": "Invalid date format for periode_debut. Use YYYY-MM-DD"}), 400
    if 'periode_fin' in data:
        try:
            reversement.periode_fin = datetime.strptime(data['periode_fin'], '%Y-%m-%d').date()
        except Exception:
            return jsonify({"msg": "Invalid date format for periode_fin. Use YYYY-MM-DD"}), 400
    if 'montant_loyers' in data:
        reversement.montant_loyers = data['montant_loyers']
    if 'montant_frais_gerance' in data:
        reversement.montant_frais_gerance = data['montant_frais_gerance']
    if 'montant_depenses' in data:
        reversement.montant_depenses = data['montant_depenses']
    if 'montant_remboursement_pret' in data:
        reversement.montant_remboursement_pret = data['montant_remboursement_pret']
    if 'montant_net' in data:
        reversement.montant_net = data['montant_net']
    if 'date_reversement' in data:
        try:
            reversement.date_reversement = datetime.strptime(data['date_reversement'], '%Y-%m-%d').date() if data['date_reversement'] else None
        except Exception:
            return jsonify({"msg": "Invalid date format for date_reversement. Use YYYY-MM-DD"}), 400
    if 'mode_reversement' in data:
        reversement.mode_reversement = data['mode_reversement']
    if 'reference_virement' in data:
        reversement.reference_virement = data['reference_virement']
    if 'statut' in data:
        reversement.statut = data['statut']
    if 'notes' in data:
        reversement.notes = data['notes']

    try:
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        return jsonify({"msg": "update_reversement_failed", "error": str(e)}), 500

    return jsonify(reversement.to_dict()), 200

@reversements_bp.route('/<int:id>', methods=['DELETE'])
@jwt_required()
def delete_reversement(id):
    """Suppression d'un reversement"""
    current_user_id = get_jwt_identity()
    current_user = User.query.get(current_user_id)

    if not current_user:
        return jsonify({"msg": "User not found"}), 404

    reversement = Reversement.query.get(id)
    if not reversement:
        return jsonify({"msg": "Transfer not found"}), 404

    # Vérification que le reversement appartient à l'agence de l'utilisateur
    if reversement.agence_id != current_user.agence_id:
        return jsonify({"msg": "Unauthorized"}), 403

    db.session.delete(reversement)
    db.session.commit()

    return jsonify({"msg": "Transfer deleted"}), 200

@reversements_bp.route('/bailleur/<int:bailleur_id>', methods=['GET'])
@jwt_required()
def get_reversements_by_bailleur(bailleur_id):
    """Récupération des reversements d'un bailleur spécifique"""
    current_user_id = get_jwt_identity()
    current_user = User.query.get(current_user_id)

    if not current_user:
        return jsonify({"msg": "User not found"}), 404

    # Vérification que le bailleur appartient à l'agence de l'utilisateur
    bailleur = Bailleur.query.get(bailleur_id)
    if not bailleur or bailleur.agence_id != current_user.agence_id:
        return jsonify({"msg": "Landlord not found or unauthorized"}), 404

    reversements = Reversement.query.filter_by(bailleur_id=bailleur_id, agence_id=current_user.agence_id).all()
    return jsonify([reversement.to_dict() for reversement in reversements]), 200