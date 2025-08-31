from flask import request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from sqlalchemy import or_
from app import db
from app.models import Locataire, User
from app.api import locataires_bp

@locataires_bp.route('/', methods=['GET'])
@jwt_required()
def get_locataires():
    """Récupération de la liste des locataires de l'agence de l'utilisateur avec pagination, tri et filtres"""
    current_user_id = get_jwt_identity()
    current_user = User.query.get(current_user_id)

    if not current_user:
        return jsonify({"msg": "User not found"}), 404

    # Récupération des paramètres de requête
    page = int(request.args.get('page', 1))
    limit = int(request.args.get('limit', 10))
    search = request.args.get('search')
    sort_by = request.args.get('sortBy', 'date_creation')
    sort_order = request.args.get('sortOrder', 'asc')
    statut = request.args.get('statut')

    # Construction de la requête de base
    query = Locataire.query.filter_by(agence_id=current_user.agence_id)

    # Application des filtres de recherche
    if search:
        search_term = f"%{search}%"
        query = query.filter(or_(
            Locataire.nom.ilike(search_term),
            Locataire.prenom.ilike(search_term),
            Locataire.telephone.ilike(search_term),
            Locataire.email.ilike(search_term)
        ))

    # Filtre par statut
    if statut:
        query = query.filter(Locataire.statut == statut)

    # Application du tri
    if sort_by:
        order_column = getattr(Locataire, sort_by, None)
        if order_column:
            if sort_order.lower() == 'desc':
                query = query.order_by(order_column.desc())
            else:
                query = query.order_by(order_column)

    # Pagination
    total = query.count()
    locataires = query.offset((page - 1) * limit).limit(limit).all()

    return jsonify({
        'data': [locataire.to_dict() for locataire in locataires],
        'total': total,
        'page': page,
        'limit': limit
    }), 200

@locataires_bp.route('/<int:id>', methods=['GET'])
@jwt_required()
def get_locataire(id):
    """Récupération des détails d'un locataire"""
    current_user_id = get_jwt_identity()
    current_user = User.query.get(current_user_id)

    if not current_user:
        return jsonify({"msg": "User not found"}), 404

    locataire = Locataire.query.get(id)
    if not locataire:
        return jsonify({"msg": "Tenant not found"}), 404

    # Vérification que le locataire appartient à l'agence de l'utilisateur
    if locataire.agence_id != current_user.agence_id:
        return jsonify({"msg": "Unauthorized"}), 403

    return jsonify(locataire.to_dict()), 200

@locataires_bp.route('/', methods=['POST'])
@jwt_required()
def create_locataire():
    """Création d'un nouveau locataire"""
    current_user_id = get_jwt_identity()
    current_user = User.query.get(current_user_id)

    if not current_user:
        return jsonify({"msg": "User not found"}), 404

    if not request.is_json:
        return jsonify({"msg": "Missing JSON in request"}), 400

    data = request.json
    required_fields = ['nom', 'telephone']
    for field in required_fields:
        if field not in data:
            return jsonify({"msg": f"Missing {field}"}), 400

    # Création du nouveau locataire
    new_locataire = Locataire(
        agence_id=current_user.agence_id,
        nom=data['nom'],
        prenom=data.get('prenom'),
        telephone=data['telephone'],
        email=data.get('email'),
        adresse_precedente=data.get('adresse_precedente'),
        profession=data.get('profession'),
        employeur=data.get('employeur'),
        salaire=data.get('salaire'),
        date_naissance=data.get('date_naissance'),
        lieu_naissance=data.get('lieu_naissance'),
        numero_cni=data.get('numero_cni'),
        statut=data.get('statut', 'ACTIF'),
        notes=data.get('notes'),
        contact_urgence_nom=data.get('contact_urgence_nom'),
        contact_urgence_telephone=data.get('contact_urgence_telephone')
    )

    db.session.add(new_locataire)
    db.session.commit()

    return jsonify(new_locataire.to_dict()), 201

@locataires_bp.route('/<int:id>', methods=['PUT'])
@jwt_required()
def update_locataire(id):
    """Mise à jour d'un locataire"""
    current_user_id = get_jwt_identity()
    current_user = User.query.get(current_user_id)

    if not current_user:
        return jsonify({"msg": "User not found"}), 404

    locataire = Locataire.query.get(id)
    if not locataire:
        return jsonify({"msg": "Tenant not found"}), 404

    # Vérification que le locataire appartient à l'agence de l'utilisateur
    if locataire.agence_id != current_user.agence_id:
        return jsonify({"msg": "Unauthorized"}), 403

    if not request.is_json:
        return jsonify({"msg": "Missing JSON in request"}), 400

    data = request.json

    # Mise à jour des champs du locataire
    if 'nom' in data:
        locataire.nom = data['nom']
    if 'prenom' in data:
        locataire.prenom = data['prenom']
    if 'telephone' in data:
        locataire.telephone = data['telephone']
    if 'email' in data:
        locataire.email = data['email']
    if 'adresse_precedente' in data:
        locataire.adresse_precedente = data['adresse_precedente']
    if 'profession' in data:
        locataire.profession = data['profession']
    if 'employeur' in data:
        locataire.employeur = data['employeur']
    if 'salaire' in data:
        locataire.salaire = data['salaire']
    if 'date_naissance' in data:
        locataire.date_naissance = data['date_naissance']
    if 'lieu_naissance' in data:
        locataire.lieu_naissance = data['lieu_naissance']
    if 'numero_cni' in data:
        locataire.numero_cni = data['numero_cni']
    if 'statut' in data:
        locataire.statut = data['statut']
    if 'notes' in data:
        locataire.notes = data['notes']
    if 'contact_urgence_nom' in data:
        locataire.contact_urgence_nom = data['contact_urgence_nom']
    if 'contact_urgence_telephone' in data:
        locataire.contact_urgence_telephone = data['contact_urgence_telephone']

    db.session.commit()

    return jsonify(locataire.to_dict()), 200

@locataires_bp.route('/<int:id>', methods=['DELETE'])
@jwt_required()
def delete_locataire(id):
    """Suppression d'un locataire"""
    current_user_id = get_jwt_identity()
    current_user = User.query.get(current_user_id)

    if not current_user:
        return jsonify({"msg": "User not found"}), 404

    locataire = Locataire.query.get(id)
    if not locataire:
        return jsonify({"msg": "Tenant not found"}), 404

    # Vérification que le locataire appartient à l'agence de l'utilisateur
    if locataire.agence_id != current_user.agence_id:
        return jsonify({"msg": "Unauthorized"}), 403

    # Vérification que le locataire n'a pas de contrats associés
    if locataire.contrats and len(locataire.contrats) > 0:
        return jsonify({"msg": "Cannot delete tenant with associated contracts"}), 400

    db.session.delete(locataire)
    db.session.commit()

    return jsonify({"msg": "Tenant deleted"}), 200