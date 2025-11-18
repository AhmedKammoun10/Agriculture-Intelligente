from flask_sqlalchemy import SQLAlchemy
from config import Config

db = SQLAlchemy()

def init_database(app):
    """Initialise la base de données avec l'application Flask"""
    app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{Config.DATABASE_PATH}'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    db.init_app(app)
    
    with app.app_context():
        db.create_all()
        print("✅ Base de données initialisée")

def cleanup_old_data():
    """Nettoie les anciennes données selon la configuration"""
    from datetime import datetime, timedelta
    from database.models import AgricultureData
    
    cutoff_date = datetime.utcnow() - timedelta(days=Config.DATA_RETENTION_DAYS)
    
    try:
        # Supprime les données plus anciennes que DATA_RETENTION_DAYS
        deleted_count = AgricultureData.query.filter(
            AgricultureData.created_at < cutoff_date
        ).delete()
        
        db.session.commit()
        print(f"🗑️  {deleted_count} anciennes entrées supprimées")
        
    except Exception as e:
        db.session.rollback()
        print(f"❌ Erreur nettoyage données: {e}")