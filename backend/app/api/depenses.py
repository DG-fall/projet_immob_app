from flask import request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models import Depense, User, Bien
from app.api import depenses_bp
from datetime import datetime

@depenses_bp.route('/', methods=['GET'])
@jwt_required()
def get_depenses():
    """Récupération de la liste des dépenses de l'agence de l'utilisateur"""
    current_user_id = get_jwt_identity()
    current_user = User.query.get(current_user_id)

    if not current_user:
        return jsonify({"msg": "User not found"}), 404

    # Filtrage par agence de l'utilisateur
    depenses = Depense.query.filter_by(agence_id=current_user.agence_id).all()
    return jsonify([depense.to_dict() for depense in depenses]), 200

@depenses_bp.route('/<int:id>', methods=['GET'])
@jwt_required()
def get_depense(id):
    """Récupération des détails d'une dépense"""
    current_user_id = get_jwt_identity()
    current_user = User.query.get(current_user_id)

    if not current_user:
        return jsonify({"msg": "User not found"}), 404

    depense = Depense.query.get(id)
    if not depense:
        return jsonify({"msg": "Expense not found"}), 404

    # Vérification que la dépense appartient à l'agence de l'utilisateur
    if depense.agence_id != current_user.agence_id:
        return jsonify({"msg": "Unauthorized"}), 403

    return jsonify(depense.to_dict()), 200

@depenses_bp.route('/', methods=['POST'])
@jwt_required()
def create_depense():
    """Création d'une nouvelle dépense"""
    current_user_id = get_jwt_identity()
    current_user = User.query.get(current_user_id)

    if not current_user:
        return jsonify({"msg": "User not found"}), 404

    if not request.is_json:
        return jsonify({"msg": "Missing JSON in request"}), 400

    data = request.json
    print(f"Received POST data: {data}")
    required_fields = ['bienId', 'montant', 'typeDepense']
    for field in required_fields:
        if field not in data:
            print(f"Missing field: {field}")
            return jsonify({"msg": f"Missing {field}"}), 400

    # Vérification que le bien existe et appartient à l'agence de l'utilisateur
    bien = Bien.query.get(data['bienId'])
    if not bien:
        print(f"Bien not found for id: {data['bienId']}")
    elif bien.agence_id != current_user.agence_id:
        print(f"Bien {data['bienId']} does not belong to agency {current_user.agence_id}")
    if not bien or bien.agence_id != current_user.agence_id:
        return jsonify({"msg": "Invalid property ID"}), 400

    # Création de la nouvelle dépense
    date_str = data.get('dateDepense')
    date_depense = datetime.strptime(date_str, '%Y-%m-%d').date() if date_str else datetime.now().date()
    
    new_depense = Depense(
        agence_id=current_user.agence_id,
        bien_id=data['bienId'],
        montant=data['montant'],
        date_depense=date_depense,
        type_depense=data['typeDepense'],
        description=data.get('description'),
        fournisseur=data.get('fournisseur'),
        numero_facture=data.get('numeroFacture'),
        statut=data.get('statut', 'ENREGISTRE'),
        justificatif_url=data.get('justificatifUrl'),
        imputable_bailleur=data.get('imputableBailleur', True)
    )

    db.session.add(new_depense)
    db.session.commit()

    return jsonify(new_depense.to_dict()), 201

@depenses_bp.route('/<int:id>', methods=['PUT'])
@jwt_required()
def update_depense(id):
    """Mise à jour d'une dépense"""
    current_user_id = get_jwt_identity()
    current_user = User.query.get(current_user_id)

    if not current_user:
        return jsonify({"msg": "User not found"}), 404

    depense = Depense.query.get(id)
    if not depense:
        return jsonify({"msg": "Expense not found"}), 404

    # Vérification que la dépense appartient à l'agence de l'utilisateur
    if depense.agence_id != current_user.agence_id:
        return jsonify({"msg": "Unauthorized"}), 403

    if not request.is_json:
        return jsonify({"msg": "Missing JSON in request"}), 400

    data = request.json

    # Mise à jour des champs de la dépense
    if 'montant' in data:
        depense.montant = data['montant']
    if 'date_depense' in data:
        date_str = data['date_depense']
        depense.date_depense = datetime.strptime(date_str, '%Y-%m-%d').date() if date_str else None
    if 'type_depense' in data:
        depense.type_depense = data['type_depense']
    if 'description' in data:
        depense.description = data['description']
    if 'fournisseur' in data:
        depense.fournisseur = data['fournisseur']
    if 'numero_facture' in data:
        depense.numero_facture = data['numero_facture']
    if 'statut' in data:
        depense.statut = data['statut']
    if 'justificatif_url' in data:
        depense.justificatif_url = data['justificatif_url']
    if 'imputable_bailleur' in data:
        depense.imputable_bailleur = data['imputable_bailleur']

    db.session.commit()

    return jsonify(depense.to_dict()), 200

@depenses_bp.route('/<int:id>', methods=['DELETE'])
@jwt_required()
def delete_depense(id):
    """Suppression d'une dépense"""
    current_user_id = get_jwt_identity()
    current_user = User.query.get(current_user_id)

    if not current_user:
        return jsonify({"msg": "User not found"}), 404

    depense = Depense.query.get(id)
    if not depense:
        return jsonify({"msg": "Expense not found"}), 404

    # Vérification que la dépense appartient à l'agence de l'utilisateur
    if depense.agence_id != current_user.agence_id:
        return jsonify({"msg": "Unauthorized"}), 403

    db.session.delete(depense)
    db.session.commit()

    return jsonify({"msg": "Expense deleted"}), 200

@depenses_bp.route('/bien/<int:bien_id>', methods=['GET'])
@jwt_required()
def get_depenses_by_bien(bien_id):
    """Récupération des dépenses d'un bien spécifique"""
    current_user_id = get_jwt_identity()
    current_user = User.query.get(current_user_id)

    if not current_user:
        return jsonify({"msg": "User not found"}), 404

    # Vérification que le bien appartient à l'agence de l'utilisateur
    bien = Bien.query.get(bien_id)
    if not bien or bien.agence_id != current_user.agence_id:
        return jsonify({"msg": "Property not found or unauthorized"}), 404

    depenses = Depense.query.filter_by(bien_id=bien_id, agence_id=current_user.agence_id).all()
    return jsonify([depense.to_dict() for depense in depenses]), 200