from flask import Flask, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from flask_mail import Mail
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
import os

from config import config

db = SQLAlchemy()
migrate = Migrate()
jwt = JWTManager()
cors = CORS()
mail = Mail()
limiter = Limiter(
    key_func=get_remote_address,
    default_limits=["200 per day", "50 per hour"],
    storage_uri="memory://",
)

def create_app(config_name):
    # Création de l'application Flask
    app = Flask(__name__)
    app.config.from_object(config[config_name])
    app.url_map.strict_slashes = False
    app.logger.debug('App created and logger initialized.')

    # Initialisation des extensions avec l'application
    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    # Configuration CORS avec les origines définies dans la configuration
    cors_origins = app.config.get('CORS_ORIGINS', 'http://localhost:8082')
    if isinstance(cors_origins, str):
        cors_origins = [origin.strip().strip('"') for origin in cors_origins.split(',')]
    # Autoriser explicitement les entêtes/méthodes nécessaires aux requêtes authentifiées (préflight)
    cors.init_app(
        app,
        resources={r"/api/*": {"origins": "*"}},
        supports_credentials=True,
        allow_headers=["Content-Type", "Authorization"],
        expose_headers=["Content-Type", "Authorization"],
        methods=["GET", "POST", "PUT", "DELETE", "OPTIONS", "PATCH"],
    )
    mail.init_app(app)
    limiter.init_app(app)

    # Création du dossier d'upload si nécessaire
    if not os.path.exists(app.config['UPLOAD_FOLDER']):
        os.makedirs(app.config['UPLOAD_FOLDER'])

    app.logger.debug('Registering blueprints...')
    # Enregistrement des blueprints
    from app.api.auth import auth_bp
    from app.api.agences import agences_bp
    from app.api.bailleurs import bailleurs_bp
    from app.api.biens import biens_bp
    from app.api.locataires import locataires_bp
    from app.api.contrats import contrats_bp
    from app.api.paiements import paiements_bp
    from app.api.depenses import depenses_bp
    from app.api.reversements import reversements_bp
    from app.api.reporting import reporting_bp

    app.register_blueprint(auth_bp)
    app.logger.debug(f'Blueprint auth_bp registered with URL prefix: {auth_bp.url_prefix}')
    app.register_blueprint(agences_bp)
    app.register_blueprint(bailleurs_bp)
    app.register_blueprint(biens_bp)
    app.register_blueprint(locataires_bp)
    app.register_blueprint(contrats_bp)
    app.register_blueprint(paiements_bp)
    app.register_blueprint(depenses_bp)
    app.register_blueprint(reversements_bp)
    app.register_blueprint(reporting_bp)

    # Route de base pour l'API
    @app.route('/api', methods=['GET'])
    def api_info():
        return jsonify({
            'success': True,
            'message': 'API Gestion Immobilière v1.0',
            'endpoints': {
                'auth': '/api/auth',
                'agences': '/api/agences',
                'bailleurs': '/api/bailleurs',
                'biens': '/api/biens',
                'locataires': '/api/locataires',
                'contrats': '/api/contrats',
                'paiements': '/api/paiements',
                'depenses': '/api/depenses',
                'reversements': '/api/reversements',
                'reporting': '/api/reporting'
            }
        }), 200

    # Gestion des erreurs
    @app.errorhandler(404)
    def not_found(error):
        return {'success': False, 'error': 'Not found'}, 404

    @app.errorhandler(500)
    def internal_error(error):
        return {'success': False, 'error': 'Internal server error'}, 500

    # Route de santé pour vérifier la connectivité
    @app.route('/api/health', methods=['GET'])
    def health():
        return jsonify({'status': 'OK', 'message': 'Backend is running'}), 200

    app.logger.debug(f'URL Map: {app.url_map}')
    return app