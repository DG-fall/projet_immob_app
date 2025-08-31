from flask import request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models import Agence, User
from app.api import agences_bp
from sqlalchemy import or_

@agences_bp.route('/', methods=['GET'])
@jwt_required()
def get_agences():
    """Récupération de la liste des agences (réservé aux super-admins)"""
    current_user_id = get_jwt_identity()
    current_user = User.query.get(current_user_id)
    if not current_user:
        return jsonify({"msg": "Unauthorized"}), 401
    # Récupération des paramètres de requête
    page = request.args.get('page', 1, type=int)
    limit = request.args.get('limit', 10, type=int)
    search = request.args.get('search', '')
    sort_by = request.args.get('sortBy', 'nom')
    sort_order = request.args.get('sortOrder', 'asc')
    statut = request.args.get('statut')
    ville = request.args.get('ville')
    if current_user.role != 'SUPER_ADMIN':
        # Pour les utilisateurs non super-admin, renvoyer uniquement leur agence
        agence = Agence.query.get(current_user.agence_id)
        if not agence:
            return jsonify({"msg": "Agency not found"}), 404
        return jsonify({
            'data': [agence.to_dict()],
            'total': 1,
            'page': 1,
            'limit': 1
        }), 200
    # Pour les super-admins, liste paginée avec filtres
    query = Agence.query
    if search:
        search_term = f"%{search}%"
        query = query.filter(or_(
            Agence.nom.ilike(search_term),
            Agence.adresse.ilike(search_term),
            Agence.telephone.ilike(search_term),
            Agence.email.ilike(search_term),
            Agence.ville.ilike(search_term)
        ))
    if statut:
        query = query.filter(Agence.statut == statut)
    if ville:
        query = query.filter(Agence.ville.ilike(f"%{ville}%"))
    # Tri
    order_column = getattr(Agence, sort_by, None)
    if order_column:
        if sort_order.lower() == 'desc':
            query = query.order_by(order_column.desc())
        else:
            query = query.order_by(order_column)
    # Pagination
    total = query.count()
    agences = query.offset((page - 1) * limit).limit(limit).all()
    return jsonify({
        'data': [agence.to_dict() for agence in agences],
        'total': total,
        'page': page,
        'limit': limit
    }), 200

@agences_bp.route('/<int:id>', methods=['GET'])
@jwt_required()
def get_agence(id):
    """Récupération des détails d'une agence"""
    current_user_id = get_jwt_identity()
    current_user = User.query.get(current_user_id)

    # Vérification que l'utilisateur a accès à cette agence
    if current_user.role != 'SUPER_ADMIN' and current_user.agence_id != id:
        return jsonify({"msg": "Unauthorized"}), 403

    agence = Agence.query.get(id)
    if not agence:
        return jsonify({"msg": "Agency not found"}), 404

    return jsonify(agence.to_dict()), 200

@agences_bp.route('/', methods=['POST'])
@jwt_required()
def create_agence():
    """Création d'une nouvelle agence (réservé aux super-admins)"""
    current_user_id = get_jwt_identity()
    current_user = User.query.get(current_user_id)

    # Vérification que l'utilisateur est un super-admin
    if not current_user or current_user.role != 'SUPER_ADMIN':
        return jsonify({"msg": "Unauthorized"}), 403

    if not request.is_json:
        return jsonify({"msg": "Missing JSON in request"}), 400

    data = request.json
    required_fields = ['nom']
    for field in required_fields:
        if field not in data:
            return jsonify({"msg": f"Missing {field}"}), 400

    # Création de la nouvelle agence
    new_agence = Agence(
        nom=data['nom'],
        adresse=data.get('adresse'),
        telephone=data.get('telephone'),
        email=data.get('email'),
        taux_gerance_defaut=data.get('taux_gerance_defaut', 10.00),
        statut=data.get('statut', 'ACTIF'),
        logo_url=data.get('logo_url'),
        siret=data.get('siret'),
        code_postal=data.get('code_postal'),
        ville=data.get('ville'),
        pays=data.get('pays', 'Sénégal')
    )

    db.session.add(new_agence)
    db.session.commit()

    return jsonify(new_agence.to_dict()), 201

@agences_bp.route('/<int:id>', methods=['PUT'])
@jwt_required()
def update_agence(id):
    """Mise à jour d'une agence"""
    current_user_id = get_jwt_identity()
    current_user = User.query.get(current_user_id)

    # Vérification que l'utilisateur a les droits pour modifier cette agence
    if current_user.role != 'SUPER_ADMIN' and (current_user.role != 'ADMIN' or current_user.agence_id != id):
        return jsonify({"msg": "Unauthorized"}), 403

    agence = Agence.query.get(id)
    if not agence:
        return jsonify({"msg": "Agency not found"}), 404

    if not request.is_json:
        return jsonify({"msg": "Missing JSON in request"}), 400

    data = request.json

    # Mise à jour des champs de l'agence
    if 'nom' in data:
        agence.nom = data['nom']
    if 'adresse' in data:
        agence.adresse = data['adresse']
    if 'telephone' in data:
        agence.telephone = data['telephone']
    if 'email' in data:
        agence.email = data['email']
    if 'taux_gerance_defaut' in data:
        agence.taux_gerance_defaut = data['taux_gerance_defaut']
    if 'statut' in data:
        agence.statut = data['statut']
    if 'logo_url' in data:
        agence.logo_url = data['logo_url']
    if 'siret' in data:
        agence.siret = data['siret']
    if 'code_postal' in data:
        agence.code_postal = data['code_postal']
    if 'ville' in data:
        agence.ville = data['ville']
    if 'pays' in data:
        agence.pays = data['pays']

    db.session.commit()

    return jsonify(agence.to_dict()), 200

@agences_bp.route('/<int:id>', methods=['DELETE'])
@jwt_required()
def delete_agence(id):
    """Suppression d'une agence (réservé aux super-admins)"""
    current_user_id = get_jwt_identity()
    current_user = User.query.get(current_user_id)

    # Vérification que l'utilisateur est un super-admin
    if not current_user or current_user.role != 'SUPER_ADMIN':
        return jsonify({"msg": "Unauthorized"}), 403

    agence = Agence.query.get(id)
    if not agence:
        return jsonify({"msg": "Agency not found"}), 404

    # Suppression de l'agence (et de toutes ses données associées grâce aux cascades)
    db.session.delete(agence)
    db.session.commit()

    return jsonify({"msg": "Agency deleted"}), 200