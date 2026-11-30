import os

class Config:
    # Configuration de la base de données
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    DATABASE_PATH = os.path.join(BASE_DIR, 'agriculture.db')
    
    # Configuration Flask
    SECRET_KEY = os.environ.get('FLASK_SECRET_KEY')
    DEBUG = True
    
    # Configuration des données
    MAX_HISTORY_ENTRIES = 1000  # Nombre maximum d'entrées dans l'historique
    DATA_RETENTION_DAYS = 30    # Conservation des données en jours
