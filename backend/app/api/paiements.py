from flask import request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models import Paiement, User, Contrat
from app.api import paiements_bp
from datetime import datetime

@paiements_bp.route('/', methods=['GET'])
@jwt_required()
def get_paiements():
    """Récupération de la liste des paiements de l'agence de l'utilisateur"""
    current_user_id = get_jwt_identity()
    current_user = User.query.get(current_user_id)

    if not current_user:
        return jsonify({"msg": "User not found"}), 404

    # Filtrage par agence de l'utilisateur
    paiements = Paiement.query.filter_by(agence_id=current_user.agence_id).all()
    return jsonify([paiement.to_dict() for paiement in paiements]), 200

@paiements_bp.route('/<int:id>', methods=['GET'])
@jwt_required()
def get_paiement(id):
    """Récupération des détails d'un paiement"""
    current_user_id = get_jwt_identity()
    current_user = User.query.get(current_user_id)

    if not current_user:
        return jsonify({"msg": "User not found"}), 404

    paiement = Paiement.query.get(id)
    if not paiement:
        return jsonify({"msg": "Payment not found"}), 404

    # Vérification que le paiement appartient à l'agence de l'utilisateur
    if paiement.agence_id != current_user.agence_id:
        return jsonify({"msg": "Unauthorized"}), 403

    return jsonify(paiement.to_dict()), 200

@paiements_bp.route('/', methods=['POST'])
@jwt_required()
def create_paiement():
    """Création d'un nouveau paiement"""
    current_user_id = get_jwt_identity()
    current_user = User.query.get(current_user_id)

    if not current_user:
        return jsonify({"msg": "User not found"}), 404

    if not request.is_json:
        return jsonify({"msg": "Missing JSON in request"}), 400

    data = request.json
    required_fields = ['contrat_id', 'montant', 'periode_debut', 'periode_fin']
    for field in required_fields:
        if field not in data:
            return jsonify({"msg": f"Missing {field}"}), 400

    # Vérification que le contrat existe et appartient à l'agence de l'utilisateur
    contrat = Contrat.query.get(data['contrat_id'])
    if not contrat or contrat.agence_id != current_user.agence_id:
        return jsonify({"msg": "Invalid contract ID"}), 400

    # Vérification que le contrat est actif
    if contrat.statut != 'ACTIF':
        return jsonify({"msg": "Contract is not active"}), 400

    # Parsing des dates
    try:
        periode_debut = datetime.strptime(data['periode_debut'], '%Y-%m-%d').date()
        periode_fin = datetime.strptime(data['periode_fin'], '%Y-%m-%d').date()
        date_paiement = datetime.strptime(data.get('date_paiement'), '%Y-%m-%d').date() if data.get('date_paiement') else datetime.utcnow().date()
    except ValueError:
        return jsonify({"msg": "Invalid date format. Use YYYY-MM-DD"}), 400

    # Génération du numéro de quittance si nécessaire
    numero_quittance = None
    if data.get('quittance_generee', False):
        numero_quittance = f"QUIT-{datetime.now().strftime('%Y%m%d')}-{contrat.id}-{datetime.now().strftime('%H%M%S')}"

    # Création du nouveau paiement
    new_paiement = Paiement(
        agence_id=current_user.agence_id,
        contrat_id=data['contrat_id'],
        montant=data['montant'],
        date_paiement=date_paiement,
        periode_debut=periode_debut,
        periode_fin=periode_fin,
        mode_paiement=data.get('mode_paiement', 'ESPECES'),
        reference_transaction=data.get('reference_transaction'),
        statut=data.get('statut', 'VALIDE'),
        notes=data.get('notes'),
        quittance_generee=data.get('quittance_generee', False),
        numero_quittance=numero_quittance
    )

    db.session.add(new_paiement)
    db.session.commit()

    return jsonify(new_paiement.to_dict()), 201

@paiements_bp.route('/<int:id>', methods=['PUT'])
@jwt_required()
def update_paiement(id):
    """Mise à jour d'un paiement"""
    current_user_id = get_jwt_identity()
    current_user = User.query.get(current_user_id)

    if not current_user:
        return jsonify({"msg": "User not found"}), 404

    paiement = Paiement.query.get(id)
    if not paiement:
        return jsonify({"msg": "Payment not found"}), 404

    # Vérification que le paiement appartient à l'agence de l'utilisateur
    if paiement.agence_id != current_user.agence_id:
        return jsonify({"msg": "Unauthorized"}), 403

    if not request.is_json:
        return jsonify({"msg": "Missing JSON in request"}), 400

    data = request.json

    # Parsing des dates pour la mise à jour
    if 'date_paiement' in data:
        try:
            paiement.date_paiement = datetime.strptime(data['date_paiement'], '%Y-%m-%d').date()
        except ValueError:
            return jsonify({"msg": "Invalid date_paiement format. Use YYYY-MM-DD"}), 400
    if 'periode_debut' in data:
        try:
            paiement.periode_debut = datetime.strptime(data['periode_debut'], '%Y-%m-%d').date()
        except ValueError:
            return jsonify({"msg": "Invalid periode_debut format. Use YYYY-MM-DD"}), 400
    if 'periode_fin' in data:
        try:
            paiement.periode_fin = datetime.strptime(data['periode_fin'], '%Y-%m-%d').date()
        except ValueError:
            return jsonify({"msg": "Invalid periode_fin format. Use YYYY-MM-DD"}), 400

    # Mise à jour des autres champs
    if 'montant' in data:
        paiement.montant = data['montant']
    if 'mode_paiement' in data:
        paiement.mode_paiement = data['mode_paiement']
    if 'reference_transaction' in data:
        paiement.reference_transaction = data['reference_transaction']
    if 'statut' in data:
        paiement.statut = data['statut']
    if 'notes' in data:
        paiement.notes = data['notes']
    
    # Génération de la quittance si demandée et non déjà générée
    if 'quittance_generee' in data and data['quittance_generee'] and not paiement.quittance_generee:
        paiement.quittance_generee = True
        paiement.numero_quittance = f"QUIT-{datetime.now().strftime('%Y%m%d')}-{paiement.contrat_id}-{datetime.now().strftime('%H%M%S')}"

    db.session.commit()

    return jsonify(paiement.to_dict()), 200

@paiements_bp.route('/<int:id>', methods=['DELETE'])
@jwt_required()
def delete_paiement(id):
    """Suppression d'un paiement"""
    current_user_id = get_jwt_identity()
    current_user = User.query.get(current_user_id)

    if not current_user:
        return jsonify({"msg": "User not found"}), 404

    paiement = Paiement.query.get(id)
    if not paiement:
        return jsonify({"msg": "Payment not found"}), 404

    # Vérification que le paiement appartient à l'agence de l'utilisateur
    if paiement.agence_id != current_user.agence_id:
        return jsonify({"msg": "Unauthorized"}), 403

    db.session.delete(paiement)
    db.session.commit()

    return jsonify({"msg": "Payment deleted"}), 200

@paiements_bp.route('/contrat/<int:contrat_id>', methods=['GET'])
@jwt_required()
def get_paiements_by_contrat(contrat_id):
    """Récupération des paiements d'un contrat spécifique"""
    current_user_id = get_jwt_identity()
    current_user = User.query.get(current_user_id)

    if not current_user:
        return jsonify({"msg": "User not found"}), 404

    # Vérification que le contrat appartient à l'agence de l'utilisateur
    contrat = Contrat.query.get(contrat_id)
    if not contrat or contrat.agence_id != current_user.agence_id:
        return jsonify({"msg": "Contract not found or unauthorized"}), 404

    paiements = Paiement.query.filter_by(contrat_id=contrat_id, agence_id=current_user.agence_id).all()
    return jsonify([paiement.to_dict() for paiement in paiements]), 200

@paiements_bp.route('/generer-quittance/<int:id>', methods=['POST'])
@jwt_required()
def generer_quittance(id):
    """Génération d'une quittance pour un paiement"""
    current_user_id = get_jwt_identity()
    current_user = User.query.get(current_user_id)

    if not current_user:
        return jsonify({"msg": "User not found"}), 404

    paiement = Paiement.query.get(id)
    if not paiement:
        return jsonify({"msg": "Payment not found"}), 404

    # Vérification que le paiement appartient à l'agence de l'utilisateur
    if paiement.agence_id != current_user.agence_id:
        return jsonify({"msg": "Unauthorized"}), 403

    # Vérification que le paiement est valide
    if paiement.statut != 'VALIDE':
        return jsonify({"msg": "Cannot generate receipt for non-validated payment"}), 400

    # Génération du numéro de quittance si non existant
    if not paiement.quittance_generee:
        paiement.quittance_generee = True
        paiement.numero_quittance = f"QUIT-{datetime.now().strftime('%Y%m%d')}-{paiement.contrat_id}-{datetime.now().strftime('%H%M%S')}"
        db.session.commit()

    # Ici, on pourrait ajouter la logique pour générer un PDF de quittance
    # Pour l'instant, on renvoie simplement les informations du paiement

    return jsonify({
        "msg": "Receipt generated successfully",
        "paiement": paiement.to_dict()
    }), 200