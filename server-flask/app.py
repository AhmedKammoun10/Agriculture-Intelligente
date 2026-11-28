from flask import Flask, request, jsonify, render_template_string
from datetime import datetime
from config import Config
from database.database import init_database, db
from services.data_service import DataService

# Point d'entrée HTTP : relie le tableau de bord, les routes API et les services.
app = Flask(__name__)

# Initialisation de la base de données
init_database(app)

# Template HTML (le même que précédemment, mais stocké dans un fichier séparé)
with open('templates/index.html', 'r', encoding='utf-8') as f:
    HTML_TEMPLATE = f.read()

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/irrigation', methods=['POST'])
def receive_irrigation_data():
    try:
        data = request.get_json()
        print("🌱 Nouvelles données ESP32-C6 reçues:", data)
        
        # Ajouter un horodatage serveur
        server_time = datetime.now()
        data['server_timestamp'] = server_time.strftime("%Y-%m-%d %H:%M:%S")
        
        # Sauvegarder dans la base de données
        data_id = DataService.save_agriculture_data(data)
        
        if data_id:
            return jsonify({
                "status": "success",
                "message": "Données agricoles sauvegardées avec succès",
                "data_id": data_id,
                "total_readings": DataService.get_total_count()
            })
        else:
            return jsonify({"status": "error", "message": "Erreur sauvegarde"}), 500
            
    except Exception as e:
        print("❌ Erreur:", e)
        return jsonify({"status": "error", "message": str(e)}), 400

@app.route('/api/data', methods=['GET'])
def get_agriculture_data():
    """API pour les mises à jour en temps réel"""
    latest_data = DataService.get_latest_data()
    recent_data = DataService.get_recent_data(6)
    
    # Convertir en dictionnaires
    latest_dict = latest_data.to_dict() if latest_data else None
    recent_dicts = [data.to_dict() for data in recent_data] if recent_data else []
    
    stats = DataService.get_system_stats()
    
    return jsonify({
        "status": "success",
        "total_readings": stats['total_readings'],
        "is_connected": DataService.is_device_connected(),
        "latest_data": latest_dict,
        "recent_data": recent_dicts,
        "irrigation_count": stats['total_irrigations'],
        "avg_moisture": stats['avg_soil_moisture'],
        "last_update_time": latest_dict['timestamp'] if latest_dict else '--:--:--'
    })

@app.route('/api/dashboard')
def get_dashboard_data():
    """API pour le chargement initial du dashboard"""
    return get_agriculture_data()

@app.route('/api/export')
def export_data():
    """Exporte toutes les données en JSON"""
    try:
        export_data = DataService.export_data_to_json()
        return jsonify(export_data)
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/api/stats')
def get_detailed_stats():
    """Retourne des statistiques détaillées"""
    stats = DataService.get_system_stats()
    
    # Statistiques supplémentaires
    latest = DataService.get_latest_data()
    recent_24h = AgricultureData.query.filter(
        AgricultureData.created_at >= datetime.utcnow() - timedelta(days=1)
    ).count()
    
    stats.update({
        'recent_24h': recent_24h,
        'device_connected': DataService.is_device_connected(),
        'latest_timestamp': latest.timestamp if latest else 'N/A'
    })
    
    return jsonify(stats)

@app.route('/debug')
def debug():
    """Page de débogage"""
    debug_info = {
        "total_data": DataService.get_total_count(),
        "recent_data": [data.to_dict() for data in DataService.get_recent_data(5)],
        "system_stats": DataService.get_system_stats(),
        "device_connected": DataService.is_device_connected(),
        "server_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    return jsonify(debug_info)

@app.route('/clear')
def clear_data():
    """Efface toutes les données (pour les tests)"""
    try:
        # Attention: Cette opération supprime toutes les données!
        db.session.query(AgricultureData).delete()
        db.session.query(SystemStats).delete()
        db.session.commit()
        
        # Réinitialiser les stats
        DataService.update_system_stats()
        
        return jsonify({"status": "success", "message": "Toutes les données ont été effacées"})
    except Exception as e:
        db.session.rollback()
        return jsonify({"status": "error", "message": str(e)}), 500

if __name__ == '__main__':
    print("🚀 Tableau de Bord Agriculture Intelligente Démarré")
    print("📍 Tableau de Bord: http://localhost:5001")
    print("📡 Point d'Accès API: http://localhost:5001/api/irrigation")
    print("🐛 Debug: http://localhost:5001/debug")
    print("📊 Stats: http://localhost:5001/api/stats")
    print("💾 Export: http://localhost:5001/api/export")
    print("🧹 Clear Data: http://localhost:5001/clear")
    print("🔧 Avec Base de Données SQLite")
    print("🌱 Agriculture Intelligente - Système Complet")
    
    app.run(host='0.0.0.0', port=5001, debug=True)