from datetime import datetime
from database.database import db

# Une ligne représente une mesure reçue, avec les horodatages du client et du serveur.
class AgricultureData(db.Model):
    __tablename__ = 'agriculture_data'
    
    id = db.Column(db.Integer, primary_key=True)
    device_id = db.Column(db.String(50), nullable=False)
    soil_moisture = db.Column(db.Float, nullable=False)
    temperature = db.Column(db.Float, nullable=False)
    air_humidity = db.Column(db.Float, nullable=False)
    solar_radiation = db.Column(db.Float, nullable=False)
    irrigation_decision = db.Column(db.Boolean, nullable=False)
    probability = db.Column(db.Float, nullable=False)
    timestamp = db.Column(db.String(20), nullable=False)
    server_timestamp = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    
    def to_dict(self):
        """Convertit l'objet en dictionnaire pour JSON"""
        return {
            'id': self.id,
            'device_id': self.device_id,
            'soil_moisture': self.soil_moisture,
            'temperature': self.temperature,
            'air_humidity': self.air_humidity,
            'solar_radiation': self.solar_radiation,
            'irrigation_decision': self.irrigation_decision,
            'probability': self.probability,
            'timestamp': self.timestamp,
            'server_timestamp': self.server_timestamp.strftime('%Y-%m-%d %H:%M:%S'),
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S')
        }

class SystemStats(db.Model):
    __tablename__ = 'system_stats'
    
    id = db.Column(db.Integer, primary_key=True)
    total_readings = db.Column(db.Integer, default=0)
    total_irrigations = db.Column(db.Integer, default=0)
    avg_soil_moisture = db.Column(db.Float, default=0.0)
    last_update = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'total_readings': self.total_readings,
            'total_irrigations': self.total_irrigations,
            'avg_soil_moisture': self.avg_soil_moisture,
            'last_update': self.last_update.strftime('%Y-%m-%d %H:%M:%S')
        }