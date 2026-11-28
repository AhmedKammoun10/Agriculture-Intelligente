from datetime import datetime, timedelta
from database.database import db
from database.models import AgricultureData, SystemStats
from config import Config

# Couche de service : regroupe les opérations sur les mesures et les statistiques.
class DataService:
    
    @staticmethod
    def save_agriculture_data(data):
        """Sauvegarde les données agricoles dans la base"""
        try:
            # Créer une nouvelle entrée
            new_data = AgricultureData(
                device_id=data.get('device_id', 'esp32c6_field_001'),
                soil_moisture=data.get('soil_moisture', 0.0),
                temperature=data.get('temperature', 0.0),
                air_humidity=data.get('air_humidity', 0.0),
                solar_radiation=data.get('solar_radiation', 0.0),
                irrigation_decision=data.get('irrigation_decision', False),
                probability=data.get('probability', 0.0),
                timestamp=data.get('timestamp', '00:00:00'),
                server_timestamp=datetime.strptime(
                    data.get('server_timestamp'), 
                    '%Y-%m-%d %H:%M:%S'
                ) if data.get('server_timestamp') else datetime.utcnow()
            )
            
            db.session.add(new_data)
            db.session.commit()
            
            # Mettre à jour les statistiques
            DataService.update_system_stats()
            
            # Nettoyer les anciennes données si nécessaire
            if DataService.get_total_count() > Config.MAX_HISTORY_ENTRIES:
                DataService.cleanup_old_entries()
            
            print(f"💾 Donnée sauvegardée - ID: {new_data.id}")
            return new_data.id
            
        except Exception as e:
            db.session.rollback()
            print(f"❌ Erreur sauvegarde données: {e}")
            return None
    
    @staticmethod
    def get_latest_data():
        """Récupère la dernière entrée de données"""
        return AgricultureData.query.order_by(
            AgricultureData.created_at.desc()
        ).first()
    
    @staticmethod
    def get_recent_data(limit=6):
        """Récupère les données récentes"""
        return AgricultureData.query.order_by(
            AgricultureData.created_at.desc()
        ).limit(limit).all()
    
    @staticmethod
    def get_all_data(limit=100):
        """Récupère toutes les données (avec limite)"""
        return AgricultureData.query.order_by(
            AgricultureData.created_at.desc()
        ).limit(limit).all()
    
    @staticmethod
    def get_total_count():
        """Retourne le nombre total d'entrées"""
        return AgricultureData.query.count()
    
    @staticmethod
    def get_irrigation_count():
        """Retourne le nombre total d'irrigations"""
        return AgricultureData.query.filter_by(
            irrigation_decision=True
        ).count()
    
    @staticmethod
    def get_average_moisture():
        """Calcule l'humidité moyenne du sol"""
        from sqlalchemy import func
        result = db.session.query(func.avg(AgricultureData.soil_moisture)).scalar()
        return result if result else 0.0
    
    @staticmethod
    def is_device_connected():
        """Vérifie si l'appareil est connecté (données récentes)"""
        latest = DataService.get_latest_data()
        if latest:
            time_diff = datetime.utcnow() - latest.server_timestamp
            return time_diff < timedelta(minutes=2)
        return False
    
    @staticmethod
    def update_system_stats():
        """Met à jour les statistiques du système"""
        try:
            stats = SystemStats.query.first()
            if not stats:
                stats = SystemStats()
                db.session.add(stats)
            
            stats.total_readings = DataService.get_total_count()
            stats.total_irrigations = DataService.get_irrigation_count()
            stats.avg_soil_moisture = DataService.get_average_moisture()
            stats.last_update = datetime.utcnow()
            
            db.session.commit()
            
        except Exception as e:
            db.session.rollback()
            print(f"❌ Erreur mise à jour stats: {e}")
    
    @staticmethod
    def get_system_stats():
        """Récupère les statistiques du système"""
        stats = SystemStats.query.first()
        if stats:
            return stats.to_dict()
        return {
            'total_readings': 0,
            'total_irrigations': 0,
            'avg_soil_moisture': 0.0,
            'last_update': datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')
        }
    
    @staticmethod
    def cleanup_old_entries():
        """Nettoie les entrées excédentaires"""
        try:
            # Compter le nombre total d'entrées
            total_count = DataService.get_total_count()
            
            if total_count > Config.MAX_HISTORY_ENTRIES:
                # Trouver l'ID de la plus ancienne entrée à conserver
                oldest_to_keep = AgricultureData.query.order_by(
                    AgricultureData.created_at.desc()
                ).offset(Config.MAX_HISTORY_ENTRIES).first()
                
                if oldest_to_keep:
                    # Supprimer les entrées plus anciennes
                    deleted_count = AgricultureData.query.filter(
                        AgricultureData.id < oldest_to_keep.id
                    ).delete()
                    
                    db.session.commit()
                    print(f"🗑️  {deleted_count} anciennes entrées supprimées (limite atteinte)")
                    
        except Exception as e:
            db.session.rollback()
            print(f"❌ Erreur nettoyage entrées: {e}")
    
    @staticmethod
    def export_data_to_json():
        """Exporte toutes les données en JSON"""
        all_data = AgricultureData.query.order_by(
            AgricultureData.created_at.asc()
        ).all()
        
        return {
            'export_date': datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S'),
            'total_entries': len(all_data),
            'data': [item.to_dict() for item in all_data]
        }