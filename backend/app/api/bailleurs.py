from flask import request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models import Bailleur, User
from sqlalchemy import or_
from app.api import bailleurs_bp
from datetime import datetime

@bailleurs_bp.route('/', methods=['GET'])
@jwt_required()
def get_bailleurs():
    """Récupération de la liste des bailleurs de l'agence de l'utilisateur avec pagination, recherche et filtres"""
    current_user_id = get_jwt_identity()
    current_user = User.query.get(current_user_id)

    if not current_user:
        return jsonify({"msg": "User not found"}), 404

    agence_id = current_user.agence_id

    # Récupération des paramètres de requête
    page = request.args.get('page', 1, type=int)
    limit = request.args.get('limit', 10, type=int)
    search = request.args.get('search', None)
    sort_by = request.args.get('sortBy', 'nom')
    sort_order = request.args.get('sortOrder', 'asc')
    statut = request.args.get('statut', None)
    type_personne = request.args.get('typePersonne', None)
    taux_gerance_min = request.args.get('tauxGeranceMin', None, type=float)
    taux_gerance_max = request.args.get('tauxGeranceMax', None, type=float)

    # Construction de la requête de base
    query = Bailleur.query.filter_by(agence_id=agence_id)

    # Application de la recherche
    if search:
        search_term = f"%{search}%"
        query = query.filter(or_(
            Bailleur.nom.ilike(search_term),
            Bailleur.prenom.ilike(search_term),
            Bailleur.email.ilike(search_term),
            Bailleur.telephone.ilike(search_term)
        ))

    # Application des filtres
    if statut:
        query = query.filter(Bailleur.statut == statut)
    if type_personne:
        query = query.filter(Bailleur.type_personne == type_personne)
    if taux_gerance_min is not None:
        query = query.filter(Bailleur.taux_gerance >= taux_gerance_min)
    if taux_gerance_max is not None:
        query = query.filter(Bailleur.taux_gerance <= taux_gerance_max)

    # Application du tri
    if sort_by:
        order = getattr(Bailleur, sort_by)
        if sort_order.lower() == 'desc':
            order = order.desc()
        query = query.order_by(order)

    # Pagination
    total = query.count()
    bailleurs = query.limit(limit).offset((page - 1) * limit).all()

    # Calcul du nombre total de pages
    total_pages = (total + limit - 1) // limit

    # Format de réponse paginée
    return jsonify({
        "data": [bailleur.to_dict() for bailleur in bailleurs],
        "total": total,
        "page": page,
        "limit": limit,
        "totalPages": total_pages
    }), 200

@bailleurs_bp.route('/<int:id>', methods=['GET'])
@jwt_required()
def get_bailleur(id):
    """Récupération des détails d'un bailleur"""
    current_user_id = get_jwt_identity()
    current_user = User.query.get(current_user_id)

    if not current_user:
        return jsonify({"msg": "User not found"}), 404

    bailleur = Bailleur.query.get(id)
    if not bailleur:
        return jsonify({"msg": "Landlord not found"}), 404

    # Vérification que le bailleur appartient à l'agence de l'utilisateur
    if bailleur.agence_id != current_user.agence_id:
        return jsonify({"msg": "Unauthorized"}), 403

    return jsonify(bailleur.to_dict()), 200

@bailleurs_bp.route('/test', methods=['GET'])
def test_route():
    return jsonify({"msg": "Test route reached successfully"}), 200

@bailleurs_bp.route('/', methods=['POST'])
@jwt_required()
def create_bailleur():
    """Création d'un nouveau bailleur"""
    current_user_id = get_jwt_identity()
    current_user = User.query.get(current_user_id)

    if not current_user:
        return jsonify({"msg": "User not found"}), 404

    if not request.is_json:
        return jsonify({"msg": "Missing JSON in request"}), 400

    data = request.json

    required_fields = ['nom', 'prenom', 'email', 'telephone', 'taux_gerance']
    for field in required_fields:
        if field not in data:
            return jsonify({"msg": f"Missing field: {field}"}), 400

    try:
        date_naissance = datetime.strptime(data['date_naissance'], '%Y-%m-%d').date() if data.get('date_naissance') else None
    except (ValueError, TypeError):
        return jsonify({"msg": "Invalid date_naissance format. Use YYYY-MM-DD"}), 400

    new_bailleur = Bailleur(
        nom=data['nom'],
        prenom=data['prenom'],
        telephone=data['telephone'],
        email=data['email'],
        adresse=data.get('adresse'),
        date_naissance=date_naissance,
        profession=data.get('profession'),
        taux_gerance=data['taux_gerance'], # taux_gerance est obligatoire
        iban=data.get('iban'),
        banque=data.get('banque'),
        statut=data.get('statut', 'ACTIF'), # Valeur par défaut si non fourni
        notes=data.get('notes'),
        type_personne=data.get('type_personne', 'PHYSIQUE'), # Valeur par défaut si non fourni
        agence_id=current_user.agence_id
    )

    db.session.add(new_bailleur)
    db.session.commit()

    return jsonify(new_bailleur.to_dict()), 201

@bailleurs_bp.route('/<int:id>', methods=['PUT'])
@jwt_required()
def update_bailleur(id):
    """Mise à jour d'un bailleur"""
    current_user_id = get_jwt_identity()
    current_user = User.query.get(current_user_id)

    if not current_user:
        return jsonify({"msg": "User not found"}), 404

    bailleur = Bailleur.query.get(id)
    if not bailleur:
        return jsonify({"msg": "Landlord not found"}), 404

    # Vérification que le bailleur appartient à l'agence de l'utilisateur
    if bailleur.agence_id != current_user.agence_id:
        return jsonify({"msg": "Unauthorized"}), 403

    if not request.is_json:
        return jsonify({"msg": "Missing JSON in request"}), 400

    data = request.json

    # Mise à jour des champs du bailleur
    if 'nom' in data:
        bailleur.nom = data['nom']
    if 'prenom' in data:
        bailleur.prenom = data['prenom']
    if 'telephone' in data:
        bailleur.telephone = data['telephone']
    if 'email' in data:
        bailleur.email = data['email']
    if 'adresse' in data:
        bailleur.adresse = data['adresse']
    if 'date_naissance' in data:
        bailleur.date_naissance = datetime.strptime(data['date_naissance'], '%Y-%m-%d').date() if data.get('date_naissance') else None
    if 'profession' in data:
        bailleur.profession = data['profession']
    if 'taux_gerance' in data:
        bailleur.taux_gerance = data['taux_gerance']
    if 'iban' in data:
        bailleur.iban = data['iban']
    if 'banque' in data:
        bailleur.banque = data['banque']
    if 'statut' in data:
        bailleur.statut = data['statut']
    if 'notes' in data:
        bailleur.notes = data['notes']
    if 'type_personne' in data:
        bailleur.type_personne = data['type_personne']

    db.session.commit()

    return jsonify(bailleur.to_dict()), 200

@bailleurs_bp.route('/<int:id>', methods=['DELETE'])
@jwt_required()
def delete_bailleur(id):
    """Suppression d'un bailleur"""
    current_user_id = get_jwt_identity()
    current_user = User.query.get(current_user_id)

    if not current_user:
        return jsonify({"msg": "User not found"}), 404

    bailleur = Bailleur.query.get(id)
    if not bailleur:
        return jsonify({"msg": "Landlord not found"}), 404

    # Vérification que le bailleur appartient à l'agence de l'utilisateur
    if bailleur.agence_id != current_user.agence_id:
        return jsonify({"msg": "Unauthorized"}), 403

    # Vérification que le bailleur n'a pas de biens associés
    if bailleur.biens and len(bailleur.biens) > 0:
        return jsonify({"msg": "Cannot delete landlord with associated properties"}), 400

    db.session.delete(bailleur)
    db.session.commit()

    return jsonify({"msg": "Landlord deleted"}), 200