from flask import request, jsonify, current_app
from flask_jwt_extended import create_access_token, create_refresh_token, jwt_required, get_jwt_identity
from app import db
from app.models import User
from app.api import auth_bp
from datetime import datetime, timedelta

@auth_bp.route('/login', methods=['POST'])
def login():
    current_app.logger.debug('Login function hit.')
    current_app.logger.debug(f'Request URL: {request.url}')
    current_app.logger.debug(f'Request Path: {request.path}')
    """Authentification d'un utilisateur et génération des tokens JWT"""
    if not request.is_json:
        return jsonify({"msg": "Missing JSON in request"}), 400

    username = request.json.get('username', None)
    password = request.json.get('password', None)

    if not username or not password:
        return jsonify({"msg": "Missing username or password"}), 400

    user = User.query.filter_by(username=username).first()
    if not user or not user.check_password(password):
        return jsonify({"msg": "Bad username or password"}), 401

    if not user.is_active:
        return jsonify({"msg": "Account is disabled"}), 403

    # Mise à jour de la date de dernière connexion
    user.last_login = datetime.utcnow()
    db.session.commit()

    # Création des tokens
    access_token = create_access_token(identity=user.id)
    refresh_token = create_refresh_token(identity=user.id)

    return jsonify({
        "access_token": access_token,
        "refresh_token": refresh_token,
        "user": user.to_dict()
    }), 200

@auth_bp.route('/refresh', methods=['POST'])
@jwt_required(refresh=True)
def refresh():
    """Rafraîchissement du token d'accès"""
    current_user_id = get_jwt_identity()
    user = User.query.get(current_user_id)

    if not user or not user.is_active:
        return jsonify({"msg": "User not found or inactive"}), 404

    access_token = create_access_token(identity=current_user_id)
    return jsonify({"access_token": access_token}), 200

@auth_bp.route('/me', methods=['GET'])
@jwt_required()
def get_user_info():
    """Récupération des informations de l'utilisateur connecté"""
    current_user_id = get_jwt_identity()
    user = User.query.get(current_user_id)

    if not user:
        return jsonify({"msg": "User not found"}), 404

    return jsonify(user.to_dict()), 200

@auth_bp.route('/register', methods=['POST'])
@jwt_required()
def register():
    """Enregistrement d'un nouvel utilisateur (réservé aux administrateurs)"""
    current_user_id = get_jwt_identity()
    current_user = User.query.get(current_user_id)

    # Vérification que l'utilisateur actuel est un administrateur
    if not current_user or current_user.role != 'ADMIN':
        return jsonify({"msg": "Unauthorized"}), 403

    if not request.is_json:
        return jsonify({"msg": "Missing JSON in request"}), 400

    data = request.json
    required_fields = ['username', 'email', 'password', 'agence_id', 'role']
    for field in required_fields:
        if field not in data:
            return jsonify({f"msg": "Missing {field}"}), 400

    # Vérification que l'utilisateur n'existe pas déjà
    if User.query.filter_by(username=data['username']).first():
        return jsonify({"msg": "Username already exists"}), 409

    if User.query.filter_by(email=data['email']).first():
        return jsonify({"msg": "Email already exists"}), 409

    # Création du nouvel utilisateur
    new_user = User(
        username=data['username'],
        email=data['email'],
        nom=data.get('nom'),
        prenom=data.get('prenom'),
        telephone=data.get('telephone'),
        role=data['role'],
        agence_id=data['agence_id'],
        is_active=data.get('is_active', True)
    )
    new_user.set_password(data['password'])

    db.session.add(new_user)
    db.session.commit()

    return jsonify(new_user.to_dict()), 201

@auth_bp.route('/change-password', methods=['POST'])
@jwt_required()
def change_password():
    """Modification du mot de passe de l'utilisateur connecté"""
    current_user_id = get_jwt_identity()
    user = User.query.get(current_user_id)

    if not user:
        return jsonify({"msg": "User not found"}), 404

    if not request.is_json:
        return jsonify({"msg": "Missing JSON in request"}), 400

    old_password = request.json.get('old_password', None)
    new_password = request.json.get('new_password', None)

    if not old_password or not new_password:
        return jsonify({"msg": "Missing old_password or new_password"}), 400

    if not user.check_password(old_password):
        return jsonify({"msg": "Incorrect old password"}), 401

    user.set_password(new_password)
    db.session.commit()

    return jsonify({"msg": "Password updated successfully"}), 200