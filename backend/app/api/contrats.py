from flask import request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models import Contrat, User, Bien, Locataire
from app.api import contrats_bp
from datetime import datetime

@contrats_bp.route('/', methods=['GET'])
@jwt_required()
def get_contrats():
    """Récupération de la liste des contrats de l'agence de l'utilisateur avec pagination, tri et filtres"""
    current_user_id = get_jwt_identity()
    current_user = User.query.get(current_user_id)

    if not current_user:
        return jsonify({"msg": "User not found"}), 404

    # Récupération des paramètres de requête
    page = int(request.args.get('page', 1))
    limit = int(request.args.get('limit', 10))
    search = request.args.get('search')
    sort_by = request.args.get('sortBy', 'date_creation')
    sort_order = request.args.get('sortOrder', 'desc')
    statut = request.args.get('statut')

    # Construction de la requête de base
    query = Contrat.query.filter_by(agence_id=current_user.agence_id)

    # Application des filtres de recherche
    if search:
        search_term = f"%{search}%"
        query = query.filter(or_(
            Contrat.numero_contrat.ilike(search_term),
            Contrat.statut.ilike(search_term)
        ))

    # Filtre par statut
    if statut:
        query = query.filter(Contrat.statut == statut)

    # Application du tri
    if sort_by:
        order_column = getattr(Contrat, sort_by, None)
        if order_column:
            if sort_order.lower() == 'desc':
                query = query.order_by(order_column.desc())
            else:
                query = query.order_by(order_column)

    # Pagination
    total = query.count()
    contrats = query.offset((page - 1) * limit).limit(limit).all()

    return jsonify({
        'data': [contrat.to_dict() for contrat in contrats],
        'total': total,
        'page': page,
        'limit': limit
    }), 200

@contrats_bp.route('/<int:id>', methods=['GET'])
@jwt_required()
def get_contrat(id):
    """Récupération des détails d'un contrat"""
    current_user_id = get_jwt_identity()
    current_user = User.query.get(current_user_id)

    if not current_user:
        return jsonify({"msg": "User not found"}), 404

    contrat = Contrat.query.get(id)
    if not contrat:
        return jsonify({"msg": "Contract not found"}), 404

    # Vérification que le contrat appartient à l'agence de l'utilisateur
    if contrat.agence_id != current_user.agence_id:
        return jsonify({"msg": "Unauthorized"}), 403

    return jsonify(contrat.to_dict()), 200

@contrats_bp.route('/', methods=['POST'])
@jwt_required()
def create_contrat():
    """Création d'un nouveau contrat"""
    current_user_id = get_jwt_identity()
    current_user = User.query.get(current_user_id)

    if not current_user:
        return jsonify({"msg": "User not found"}), 404

    if not request.is_json:
        return jsonify({"msg": "Missing JSON in request"}), 400

    data = request.json
    required_fields = ['bien_id', 'locataire_id', 'date_debut', 'loyer_mensuel']
    for field in required_fields:
        if field not in data:
            return jsonify({"msg": f"Missing {field}"}), 400

    try:
        # Vérification que le bien existe et appartient à l'agence de l'utilisateur
        bien = Bien.query.get(data['bien_id'])
        if not bien or bien.agence_id != current_user.agence_id:
            return jsonify({"msg": "Invalid property ID"}), 400

        # Vérification que le locataire existe et appartient à l'agence de l'utilisateur
        locataire = Locataire.query.get(data['locataire_id'])
        if not locataire or locataire.agence_id != current_user.agence_id:
            return jsonify({"msg": "Invalid tenant ID"}), 400

        # Vérification que le bien est disponible
        if bien.statut != 'DISPONIBLE':
            return jsonify({"msg": "Property is not available"}), 400

        # Génération du numéro de contrat
        numero_contrat = f"CONT-{datetime.now().strftime('%Y%m%d')}-{bien.id}-{locataire.id}"

        # Parse dates
        date_debut = datetime.strptime(data['date_debut'], '%Y-%m-%d').date()
        date_fin = datetime.strptime(data['date_fin'], '%Y-%m-%d').date() if 'date_fin' in data else None
        date_signature = datetime.strptime(data.get('date_signature', datetime.now().strftime('%Y-%m-%d')), '%Y-%m-%d').date()

        # Création du nouveau contrat
        new_contrat = Contrat(
            agence_id=current_user.agence_id,
            bien_id=data['bien_id'],
            locataire_id=data['locataire_id'],
            numero_contrat=numero_contrat,
            date_debut=date_debut,
            date_fin=date_fin,
            loyer_mensuel=data['loyer_mensuel'],
            charges_mensuelles=data.get('charges_mensuelles', bien.charges),
            caution_versee=data.get('caution_versee', bien.caution),
            date_signature=date_signature,
            type_contrat=data.get('type_contrat', 'BAIL'),
            duree_mois=data.get('duree_mois', 12),
            statut=data.get('statut', 'ACTIF'),
            conditions_particulieres=data.get('conditions_particulieres')
        )

        # Mise à jour du statut du bien
        bien.statut = 'LOUE'

        db.session.add(new_contrat)
        db.session.commit()

        return jsonify(new_contrat.to_dict()), 201
    except ValueError as ve:
        print(f'ValueError: {str(ve)}')
        return jsonify({"msg": f"Invalid data format: {str(ve)}"}), 400
    except Exception as e:
        print(f'Error creating contract: {str(e)}')
        db.session.rollback()
        return jsonify({"msg": "Internal server error", "error": str(e)}), 500

@contrats_bp.route('/<int:id>', methods=['PUT'])
@jwt_required()
def update_contrat(id):
    """Mise à jour d'un contrat"""
    current_user_id = get_jwt_identity()
    current_user = User.query.get(current_user_id)

    if not current_user:
        return jsonify({"msg": "User not found"}), 404

    contrat = Contrat.query.get(id)
    if not contrat:
        return jsonify({"msg": "Contract not found"}), 404

    # Vérification que le contrat appartient à l'agence de l'utilisateur
    if contrat.agence_id != current_user.agence_id:
        return jsonify({"msg": "Unauthorized"}), 403

    if not request.is_json:
        return jsonify({"msg": "Missing JSON in request"}), 400

    data = request.json

    # Mise à jour des champs du contrat
    if 'date_debut' in data:
        contrat.date_debut = data['date_debut']
    if 'date_fin' in data:
        contrat.date_fin = data['date_fin']
    if 'loyer_mensuel' in data:
        contrat.loyer_mensuel = data['loyer_mensuel']
    if 'charges_mensuelles' in data:
        contrat.charges_mensuelles = data['charges_mensuelles']
    if 'caution_versee' in data:
        contrat.caution_versee = data['caution_versee']
    if 'date_signature' in data:
        contrat.date_signature = data['date_signature']
    if 'type_contrat' in data:
        contrat.type_contrat = data['type_contrat']
    if 'duree_mois' in data:
        contrat.duree_mois = data['duree_mois']
    if 'statut' in data:
        old_statut = contrat.statut
        contrat.statut = data['statut']
        
        # Si le contrat passe de ACTIF à TERMINE, mettre à jour le statut du bien
        if old_statut == 'ACTIF' and data['statut'] == 'TERMINE':
            bien = Bien.query.get(contrat.bien_id)
            if bien:
                bien.statut = 'DISPONIBLE'
    if 'conditions_particulieres' in data:
        contrat.conditions_particulieres = data['conditions_particulieres']

    db.session.commit()

    return jsonify(contrat.to_dict()), 200

@contrats_bp.route('/<int:id>', methods=['DELETE'])
@jwt_required()
def delete_contrat(id):
    """Suppression d'un contrat"""
    current_user_id = get_jwt_identity()
    current_user = User.query.get(current_user_id)

    if not current_user:
        return jsonify({"msg": "User not found"}), 404

    contrat = Contrat.query.get(id)
    if not contrat:
        return jsonify({"msg": "Contract not found"}), 404

    # Vérification que le contrat appartient à l'agence de l'utilisateur
    if contrat.agence_id != current_user.agence_id:
        return jsonify({"msg": "Unauthorized"}), 403

    # Vérification que le contrat n'a pas de paiements associés
    if contrat.paiements and len(contrat.paiements) > 0:
        return jsonify({"msg": "Cannot delete contract with associated payments"}), 400

    # Mise à jour du statut du bien si le contrat était actif
    if contrat.statut == 'ACTIF':
        bien = Bien.query.get(contrat.bien_id)
        if bien:
            bien.statut = 'DISPONIBLE'

    db.session.delete(contrat)
    db.session.commit()

    return jsonify({"msg": "Contract deleted"}), 200

@contrats_bp.route('/bien/<int:bien_id>', methods=['GET'])
@jwt_required()
def get_contrats_by_bien(bien_id):
    """Récupération des contrats d'un bien spécifique"""
    current_user_id = get_jwt_identity()
    current_user = User.query.get(current_user_id)

    if not current_user:
        return jsonify({"msg": "User not found"}), 404

    # Vérification que le bien appartient à l'agence de l'utilisateur
    bien = Bien.query.get(bien_id)
    if not bien or bien.agence_id != current_user.agence_id:
        return jsonify({"msg": "Property not found or unauthorized"}), 404

    contrats = Contrat.query.filter_by(bien_id=bien_id, agence_id=current_user.agence_id).all()
    return jsonify([contrat.to_dict() for contrat in contrats]), 200

@contrats_bp.route('/locataire/<int:locataire_id>', methods=['GET'])
@jwt_required()
def get_contrats_by_locataire(locataire_id):
    """Récupération des contrats d'un locataire spécifique"""
    current_user_id = get_jwt_identity()
    current_user = User.query.get(current_user_id)

    if not current_user:
        return jsonify({"msg": "User not found"}), 404

    # Vérification que le locataire appartient à l'agence de l'utilisateur
    locataire = Locataire.query.get(locataire_id)
    if not locataire or locataire.agence_id != current_user.agence_id:
        return jsonify({"msg": "Tenant not found or unauthorized"}), 404

    contrats = Contrat.query.filter_by(locataire_id=locataire_id, agence_id=current_user.agence_id).all()
    return jsonify([contrat.to_dict() for contrat in contrats]), 200