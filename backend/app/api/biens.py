from flask import request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from flask import current_app, request, jsonify
from app.models import Bien, User, Bailleur
from app.api import biens_bp

@biens_bp.route('/', methods=['GET'])
@jwt_required()
def get_biens():
    current_app.logger.debug("get_biens function hit.")
    """Récupération de la liste des biens de l'agence de l'utilisateur"""
    current_user_id = get_jwt_identity()
    current_user = User.query.get(current_user_id)

    if not current_user:
        return jsonify({"msg": "User not found"}), 404

    # Filtrage par agence de l'utilisateur
    biens = Bien.query.filter_by(agence_id=current_user.agence_id).all()
    biens_data = [bien.to_dict() for bien in biens]
    current_app.logger.debug(f"Returning biens data: {biens_data}")
    return jsonify({"data": biens_data}), 200

@biens_bp.route('/<int:id>', methods=['GET'])
@jwt_required()
def get_bien(id):
    """Récupération des détails d'un bien"""
    current_user_id = get_jwt_identity()
    current_user = User.query.get(current_user_id)

    if not current_user:
        return jsonify({"msg": "User not found"}), 404

    bien = Bien.query.get(id)
    if not bien:
        return jsonify({"msg": "Property not found"}), 404

    # Vérification que le bien appartient à l'agence de l'utilisateur
    if bien.agence_id != current_user.agence_id:
        return jsonify({"msg": "Unauthorized"}), 403

    return jsonify(bien.to_dict()), 200

@biens_bp.route('/', methods=['POST'])
@jwt_required()
def create_bien():
    """Création d'un nouveau bien"""
    current_user_id = get_jwt_identity()
    current_user = User.query.get(current_user_id)

    if not current_user:
        return jsonify({"msg": "User not found"}), 404

    if not request.is_json:
        return jsonify({"msg": "Missing JSON in request"}), 400

    data = request.json
    required_fields = ['bailleur_id', 'type_bien', 'adresse', 'loyer_base']
    for field in required_fields:
        if field not in data:
            return jsonify({"msg": f"Missing {field}"}), 400

    # Vérification que le bailleur existe et appartient à l'agence de l'utilisateur
    bailleur = Bailleur.query.get(data['bailleur_id'])
    if not bailleur or bailleur.agence_id != current_user.agence_id:
        return jsonify({"msg": "Invalid landlord ID"}), 400

    # Création du nouveau bien
    new_bien = Bien(
        agence_id=current_user.agence_id,
        bailleur_id=data['bailleur_id'],
        reference=data.get('reference'),
        type_bien=data['type_bien'],
        adresse=data['adresse'],
        quartier=data.get('quartier'),
        ville=data.get('ville'),
        surface=data.get('surface'),
        nb_pieces=data.get('nb_pieces'),
        nb_chambres=data.get('nb_chambres'),
        nb_salles_bain=data.get('nb_salles_bain'),
        equipements=data.get('equipements'),
        loyer_base=data['loyer_base'],
        charges=data.get('charges', 0),
        caution=data.get('caution'),
        statut=data.get('statut', 'DISPONIBLE'),
        description=data.get('description'),
        photos_urls=data.get('photos_urls'),
        latitude=data.get('latitude'),
        longitude=data.get('longitude')
    )

    db.session.add(new_bien)
    db.session.commit()

    return jsonify(new_bien.to_dict()), 201

@biens_bp.route('/<int:id>', methods=['PUT'])
@jwt_required()
def update_bien(id):
    """Mise à jour d'un bien"""
    current_user_id = get_jwt_identity()
    current_user = User.query.get(current_user_id)

    if not current_user:
        return jsonify({"msg": "User not found"}), 404

    bien = Bien.query.get(id)
    if not bien:
        return jsonify({"msg": "Property not found"}), 404

    # Vérification que le bien appartient à l'agence de l'utilisateur
    if bien.agence_id != current_user.agence_id:
        return jsonify({"msg": "Unauthorized"}), 403

    if not request.is_json:
        return jsonify({"msg": "Missing JSON in request"}), 400

    data = request.json

    # Si le bailleur_id est modifié, vérifier qu'il est valide
    if 'bailleur_id' in data:
        bailleur = Bailleur.query.get(data['bailleur_id'])
        if not bailleur or bailleur.agence_id != current_user.agence_id:
            return jsonify({"msg": "Invalid landlord ID"}), 400
        bien.bailleur_id = data['bailleur_id']

    # Mise à jour des champs du bien
    if 'reference' in data:
        bien.reference = data['reference']
    if 'type_bien' in data:
        bien.type_bien = data['type_bien']
    if 'adresse' in data:
        bien.adresse = data['adresse']
    if 'quartier' in data:
        bien.quartier = data['quartier']
    if 'ville' in data:
        bien.ville = data['ville']
    if 'surface' in data:
        bien.surface = data['surface']
    if 'nb_pieces' in data:
        bien.nb_pieces = data['nb_pieces']
    if 'nb_chambres' in data:
        bien.nb_chambres = data['nb_chambres']
    if 'nb_salles_bain' in data:
        bien.nb_salles_bain = data['nb_salles_bain']
    if 'equipements' in data:
        bien.equipements = data['equipements']
    if 'loyer_base' in data:
        bien.loyer_base = data['loyer_base']
    if 'charges' in data:
        bien.charges = data['charges']
    if 'caution' in data:
        bien.caution = data['caution']
    if 'statut' in data:
        bien.statut = data['statut']
    if 'description' in data:
        bien.description = data['description']
    if 'photos_urls' in data:
        bien.photos_urls = data['photos_urls']
    if 'latitude' in data:
        bien.latitude = data['latitude']
    if 'longitude' in data:
        bien.longitude = data['longitude']

    db.session.commit()

    return jsonify(bien.to_dict()), 200

@biens_bp.route('/<int:id>', methods=['DELETE'])
@jwt_required()
def delete_bien(id):
    """Suppression d'un bien"""
    current_user_id = get_jwt_identity()
    current_user = User.query.get(current_user_id)

    if not current_user:
        return jsonify({"msg": "User not found"}), 404

    bien = Bien.query.get(id)
    if not bien:
        return jsonify({"msg": "Property not found"}), 404

    # Vérification que le bien appartient à l'agence de l'utilisateur
    if bien.agence_id != current_user.agence_id:
        return jsonify({"msg": "Unauthorized"}), 403

    # Vérification que le bien n'a pas de contrats associés
    if bien.contrats and len(bien.contrats) > 0:
        return jsonify({"msg": "Cannot delete property with associated contracts"}), 400

    db.session.delete(bien)
    db.session.commit()

    return jsonify({"msg": "Property deleted"}), 200

@biens_bp.route('/bailleur/<int:bailleur_id>', methods=['GET'])
@jwt_required()
def get_biens_by_bailleur(bailleur_id):
    """Récupération des biens d'un bailleur spécifique"""
    current_user_id = get_jwt_identity()
    current_user = User.query.get(current_user_id)

    if not current_user:
        return jsonify({"msg": "User not found"}), 404

    # Vérification que le bailleur appartient à l'agence de l'utilisateur
    bailleur = Bailleur.query.get(bailleur_id)
    if not bailleur or bailleur.agence_id != current_user.agence_id:
        return jsonify({"msg": "Landlord not found or unauthorized"}), 404

    biens = Bien.query.filter_by(bailleur_id=bailleur_id, agence_id=current_user.agence_id).all()
    return jsonify([bien.to_dict() for bien in biens]), 200