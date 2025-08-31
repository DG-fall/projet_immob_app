import logging
import os

logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logging.getLogger('app').setLevel(logging.DEBUG)

from dotenv import load_dotenv
from app import create_app, db

# Chargement des variables d'environnement depuis le fichier .env
load_dotenv()

# Création de l'application avec la configuration appropriée
app = create_app(os.getenv('FLASK_CONFIG') or 'default')
logging.debug('This is a test debug message from run.py')

@app.shell_context_processor
def make_shell_context():
    """Permet d'importer automatiquement ces objets dans le shell Flask."""
    return {'db': db}

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)