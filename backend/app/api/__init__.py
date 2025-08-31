# Ce fichier initialise le package API et définit les blueprints
from flask import Blueprint

# Création des blueprints pour chaque ressource
auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')
agences_bp = Blueprint('agences', __name__, url_prefix='/api/agences')
bailleurs_bp = Blueprint('bailleurs', __name__, url_prefix='/api/bailleurs')
biens_bp = Blueprint('biens', __name__, url_prefix='/api/biens')
locataires_bp = Blueprint('locataires', __name__, url_prefix='/api/locataires')
contrats_bp = Blueprint('contrats', __name__, url_prefix='/api/contrats')
paiements_bp = Blueprint('paiements', __name__, url_prefix='/api/paiements')
depenses_bp = Blueprint('depenses', __name__, url_prefix='/api/depenses')
reversements_bp = Blueprint('reversements', __name__, url_prefix='/api/reversements')
reporting_bp = Blueprint('reporting', __name__, url_prefix='/api/reporting')

# Import des routes après la création des blueprints pour éviter les imports circulaires
from app.api import auth, agences, bailleurs, biens, locataires, contrats, paiements, depenses, reversements, reporting