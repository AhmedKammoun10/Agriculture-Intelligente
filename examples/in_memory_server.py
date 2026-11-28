from flask import Flask, request, jsonify, render_template_string
from datetime import datetime, timedelta
import json

app = Flask(__name__)

# Stockage des données agricoles
agriculture_data = []

# Dernière mise à jour
last_update_time = None

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>🌿 Agriculture Intelligente | Tableau de Bord</title>
    <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css" rel="stylesheet">
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">
    <style>
        :root {
            --primary: #10B981;
            --primary-dark: #059669;
            --primary-light: #34D399;
            --secondary: #F59E0B;
            --accent: #3B82F6;
            --dark: #1F2937;
            --darker: #111827;
            --light: #F9FAFB;
            --gray: #6B7280;
            --gray-light: #E5E7EB;
            --success: #10B981;
            --warning: #F59E0B;
            --error: #EF4444;
            --card-bg: rgba(255, 255, 255, 0.95);
            --glass: rgba(255, 255, 255, 0.1);
        }

        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: 'Inter', sans-serif;
            background: linear-gradient(135deg, var(--darker) 0%, var(--dark) 50%, var(--primary-dark) 100%);
            color: var(--dark);
            min-height: 100vh;
            padding: 20px;
            position: relative;
            overflow-x: hidden;
        }

        body::before {
            content: '';
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background:
                radial-gradient(circle at 20% 80%, rgba(16, 185, 129, 0.1) 0%, transparent 50%),
                radial-gradient(circle at 80% 20%, rgba(59, 130, 246, 0.1) 0%, transparent 50%),
                radial-gradient(circle at 40% 40%, rgba(245, 158, 11, 0.05) 0%, transparent 50%);
            pointer-events: none;
            z-index: -1;
        }

        .container {
            max-width: 1400px;
            margin: 0 auto;
        }

        /* Header */
        .header {
            text-align: center;
            margin-bottom: 40px;
            padding: 40px 20px;
        }

        .logo {
            display: inline-flex;
            align-items: center;
            gap: 15px;
            background: var(--glass);
            backdrop-filter: blur(20px);
            padding: 20px 40px;
            border-radius: 20px;
            border: 1px solid rgba(255, 255, 255, 0.2);
        }

        .logo-icon {
            font-size: 2.5em;
            color: var(--primary-light);
            animation: float 3s ease-in-out infinite;
        }

        @keyframes float {
            0%, 100% { transform: translateY(0px); }
            50% { transform: translateY(-10px); }
        }

        .logo h1 {
            font-size: 2.8em;
            font-weight: 700;
            background: linear-gradient(135deg, var(--primary-light), var(--accent));
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }

        .logo p {
            color: var(--light);
            font-size: 1.1em;
            opacity: 0.9;
            font-weight: 300;
        }

        /* Connection Status */
        .connection-status {
            text-align: center;
            margin-bottom: 20px;
        }

        .status-indicator {
            display: inline-flex;
            align-items: center;
            gap: 10px;
            padding: 12px 24px;
            border-radius: 50px;
            font-weight: 600;
            background: var(--success);
            color: white;
            box-shadow: 0 4px 15px rgba(16, 185, 129, 0.3);
        }

        .status-indicator.offline {
            background: var(--error);
            box-shadow: 0 4px 15px rgba(239, 68, 68, 0.3);
        }

        .status-indicator.pulse {
            animation: pulse 2s infinite;
        }

        /* Real-time indicator */
        .real-time-indicator {
            text-align: center;
            margin-bottom: 10px;
            color: var(--light);
            font-size: 0.9em;
        }

        /* Main Grid */
        .dashboard {
            display: grid;
            grid-template-columns: 1fr 400px;
            gap: 30px;
            margin-bottom: 40px;
        }

        /* Status Card */
        .status-card {
            background: var(--card-bg);
            border-radius: 24px;
            padding: 40px;
            box-shadow:
                0 20px 40px rgba(0, 0, 0, 0.1),
                0 0 0 1px rgba(255, 255, 255, 0.1);
            backdrop-filter: blur(20px);
            border: 1px solid rgba(255, 255, 255, 0.2);
        }

        .status-header {
            display: flex;
            align-items: center;
            justify-content: between;
            margin-bottom: 30px;
        }

        .status-title {
            font-size: 1.6em;
            font-weight: 600;
            color: var(--dark);
            display: flex;
            align-items: center;
            gap: 12px;
        }

        .status-badge {
            padding: 10px 20px;
            border-radius: 50px;
            font-size: 0.9em;
            font-weight: 600;
            display: flex;
            align-items: center;
            gap: 8px;
            background: var(--success);
            color: white;
            box-shadow: 0 4px 15px rgba(16, 185, 129, 0.3);
        }

        .status-badge.inactive {
            background: var(--warning);
            box-shadow: 0 4px 15px rgba(245, 158, 11, 0.3);
        }

        .device-info {
            background: var(--light);
            padding: 15px 20px;
            border-radius: 12px;
            margin: 20px 0;
            font-family: 'Monaco', 'Consolas', monospace;
            font-size: 0.9em;
            color: var(--gray);
            border-left: 4px solid var(--primary);
        }

        /* Stats Grid */
        .stats-grid {
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 20px;
            margin: 30px 0;
        }

        .stat-card {
            background: linear-gradient(135deg, var(--light), #ffffff);
            padding: 25px;
            border-radius: 16px;
            text-align: center;
            box-shadow: 0 8px 25px rgba(0, 0, 0, 0.08);
            border: 1px solid var(--gray-light);
            transition: all 0.3s ease;
        }

        .stat-card:hover {
            transform: translateY(-5px);
            box-shadow: 0 15px 35px rgba(0, 0, 0, 0.15);
        }

        .stat-icon {
            font-size: 2em;
            margin-bottom: 15px;
            color: var(--primary);
        }

        .stat-number {
            font-size: 2.2em;
            font-weight: 700;
            color: var(--dark);
            margin-bottom: 5px;
        }

        .stat-label {
            color: var(--gray);
            font-size: 0.9em;
            font-weight: 500;
        }

        /* Sensors Grid */
        .sensors-grid {
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: 25px;
        }

        .sensor-card {
            background: linear-gradient(135deg, var(--card-bg), #ffffff);
            border-radius: 20px;
            padding: 30px;
            text-align: center;
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.08);
            border: 1px solid rgba(255, 255, 255, 0.3);
            transition: all 0.3s ease;
            position: relative;
            overflow: hidden;
        }

        .sensor-card::before {
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            width: 100%;
            height: 4px;
            background: linear-gradient(90deg, var(--primary), var(--accent));
        }

        .sensor-card:hover {
            transform: translateY(-8px);
            box-shadow: 0 20px 40px rgba(0, 0, 0, 0.15);
        }

        .sensor-icon {
            font-size: 3em;
            margin-bottom: 20px;
            background: linear-gradient(135deg, var(--primary), var(--accent));
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }

        .sensor-value {
            font-size: 2.5em;
            font-weight: 700;
            color: var(--dark);
            margin-bottom: 8px;
            font-feature-settings: 'tnum';
            transition: all 0.5s ease;
        }

        .sensor-value.updating {
            color: var(--primary);
            transform: scale(1.05);
        }

        .sensor-unit {
            font-size: 0.7em;
            color: var(--gray);
            margin-left: 2px;
        }

        .sensor-label {
            color: var(--gray);
            font-size: 1em;
            font-weight: 500;
        }

        /* History Sidebar */
        .history-sidebar {
            background: var(--card-bg);
            border-radius: 24px;
            padding: 30px;
            box-shadow:
                0 20px 40px rgba(0, 0, 0, 0.1),
                0 0 0 1px rgba(255, 255, 255, 0.1);
            backdrop-filter: blur(20px);
            border: 1px solid rgba(255, 255, 255, 0.2);
            height: fit-content;
        }

        .history-title {
            font-size: 1.4em;
            font-weight: 600;
            color: var(--dark);
            margin-bottom: 25px;
            display: flex;
            align-items: center;
            gap: 12px;
        }

        .history-list {
            display: flex;
            flex-direction: column;
            gap: 12px;
        }

        .history-item {
            background: var(--light);
            padding: 18px;
            border-radius: 12px;
            border-left: 4px solid var(--primary);
            transition: all 0.3s ease;
        }

        .history-item:hover {
            transform: translateX(5px);
            background: white;
        }

        .history-time {
            font-weight: 600;
            color: var(--dark);
            margin-bottom: 8px;
            font-size: 0.95em;
        }

        .history-data {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 10px;
            font-size: 0.85em;
            color: var(--gray);
        }

        .history-decision {
            display: inline-flex;
            align-items: center;
            gap: 6px;
            padding: 6px 12px;
            border-radius: 20px;
            font-size: 0.8em;
            font-weight: 600;
            margin-top: 8px;
            background: var(--success);
            color: white;
            transition: all 0.5s ease;
        }

        .history-decision.waiting {
            background: var(--warning);
        }

        .history-decision.updating {
            transform: scale(1.05);
        }

        /* Empty State */
        .empty-state {
            text-align: center;
            padding: 60px 40px;
            background: var(--card-bg);
            border-radius: 24px;
            box-shadow: 0 20px 40px rgba(0, 0, 0, 0.1);
        }

        .empty-icon {
            font-size: 4em;
            margin-bottom: 20px;
            color: var(--gray-light);
        }

        /* Refresh Button */
        .refresh-btn {
            background: linear-gradient(135deg, var(--primary), var(--accent));
            color: white;
            border: none;
            padding: 12px 24px;
            border-radius: 50px;
            font-weight: 600;
            cursor: pointer;
            display: inline-flex;
            align-items: center;
            gap: 8px;
            transition: all 0.3s ease;
            box-shadow: 0 4px 15px rgba(16, 185, 129, 0.3);
        }

        .refresh-btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 8px 25px rgba(16, 185, 129, 0.4);
        }

        /* Responsive */
        @media (max-width: 1200px) {
            .dashboard {
                grid-template-columns: 1fr;
            }

            .stats-grid {
                grid-template-columns: repeat(2, 1fr);
            }
        }

        @media (max-width: 768px) {
            .sensors-grid {
                grid-template-columns: 1fr;
            }

            .stats-grid {
                grid-template-columns: 1fr;
            }

            .logo h1 {
                font-size: 2.2em;
            }
        }

        /* Animations */
        .fade-in {
            animation: fadeIn 0.8s ease-in-out;
        }

        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(30px); }
            to { opacity: 1; transform: translateY(0); }
        }

        @keyframes pulse {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.7; }
        }

        .smooth-update {
            transition: all 0.5s ease;
        }
    </style>
</head>
<body>
    <div class="container">
        <!-- Header -->
        <div class="header">
            <div class="logo">
                <i class="fas fa-seedling logo-icon"></i>
                <div>
                    <h1>Agriculture Intelligente</h1>
                    <p>Système de Monitoring d'Irrigation Intelligent</p>
                </div>
            </div>
        </div>

        <!-- Real-time Indicator -->
        <div class="real-time-indicator">
            <i class="fas fa-broadcast-tower"></i> Mode Temps Réel - Mise à jour automatique silencieuse
        </div>

        <!-- Connection Status -->
        <div class="connection-status">
            <div id="connection-status" class="status-indicator offline">
                <i class="fas fa-plug"></i>
                ESP32-C6 DÉCONNECTÉ
            </div>
        </div>

        <!-- Main Dashboard -->
        <div class="dashboard fade-in">
            <!-- Left Column -->
            <div>
                <!-- Status Card -->
                <div class="status-card fade-in">
                    <div class="status-header">
                        <div class="status-title">
                            <i class="fas fa-tint"></i>
                            Statut d'Irrigation
                        </div>
                        <div id="irrigation-badge" class="status-badge inactive">
                            <i class="fas fa-pause"></i>
                            IRRIGATION PAUSÉE
                        </div>
                    </div>

                    <div id="device-info" class="device-info">
                        <i class="fas fa-microchip"></i> <span id="device-id">esp32c6_field_001</span> |
                        <i class="fas fa-clock"></i> <span id="data-timestamp">--:--:--</span> |
                        <i class="fas fa-brain"></i> Confiance IA: <span id="probability">0.000</span>%
                    </div>

                    <!-- Stats Grid -->
                    <div class="stats-grid">
                        <div class="stat-card">
                            <i class="fas fa-database stat-icon"></i>
                            <div id="total-readings" class="stat-number">0</div>
                            <div class="stat-label">Lectures Total</div>
                        </div>
                        <div class="stat-card">
                            <i class="fas fa-water stat-icon"></i>
                            <div id="irrigation-count" class="stat-number">0</div>
                            <div class="stat-label">Irrigations</div>
                        </div>
                        <div class="stat-card">
                            <i class="fas fa-chart-line stat-icon"></i>
                            <div id="avg-moisture" class="stat-number">0.0<span class="sensor-unit">%</span></div>
                            <div class="stat-label">Humidité Moy</div>
                        </div>
                        <div class="stat-card">
                            <i class="fas fa-brain stat-icon"></i>
                            <div id="ai-confidence" class="stat-number">0.000</div>
                            <div class="stat-label">Confiance IA</div>
                        </div>
                    </div>

                    <!-- Sensors Grid -->
                    <div class="sensors-grid">
                        <div class="sensor-card">
                            <i class="fas fa-cloud-rain sensor-icon"></i>
                            <div id="soil-moisture-value" class="sensor-value">
                                0.0<span class="sensor-unit">%</span>
                            </div>
                            <div class="sensor-label">Humidité du Sol</div>
                        </div>

                        <div class="sensor-card">
                            <i class="fas fa-thermometer-half sensor-icon"></i>
                            <div id="temperature-value" class="sensor-value">
                                0.0<span class="sensor-unit">°C</span>
                            </div>
                            <div class="sensor-label">Température</div>
                        </div>

                        <div class="sensor-card">
                            <i class="fas fa-wind sensor-icon"></i>
                            <div id="humidity-value" class="sensor-value">
                                0.0<span class="sensor-unit">%</span>
                            </div>
                            <div class="sensor-label">Humidité de l'Air</div>
                        </div>

                        <div class="sensor-card">
                            <i class="fas fa-sun sensor-icon"></i>
                            <div id="radiation-value" class="sensor-value">
                                0.0<span class="sensor-unit">MJ/m²/j</span>
                            </div>
                            <div class="sensor-label">Radiation Solaire</div>
                        </div>
                    </div>

                    <!-- Last Update -->
                    <div style="text-align: center; margin-top: 20px; color: var(--gray); font-size: 0.9em;">
                        <i class="fas fa-clock"></i> Dernière mise à jour: <span id="last-update">--:--:--</span>
                    </div>

                    <!-- Auto Update Indicator -->
                    <div style="text-align: center; margin-top: 10px; color: var(--primary); font-size: 0.8em;">
                        <i class="fas fa-sync-alt fa-spin"></i> Mise à jour automatique active
                    </div>
                </div>
            </div>

            <!-- Right Column - History -->
            <div class="history-sidebar fade-in">
                <div class="history-title">
                    <i class="fas fa-history"></i>
                    Activité Récente
                </div>
                <div id="history-list" class="history-list">
                    <div class="history-item">
                        <div class="history-time">En attente de données...</div>
                        <div class="history-data">
                            <div><i class="fas fa-cloud-rain"></i> --%</div>
                            <div><i class="fas fa-thermometer-half"></i> --°C</div>
                            <div><i class="fas fa-sun"></i> -- MJ/m²/j</div>
                        </div>
                        <div class="history-decision waiting">
                            <i class="fas fa-pause"></i>
                            ATTENTE
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </div>

    <script>
        let currentDataCount = 0;

        // Mettre à jour les données silencieusement
        function updateDataSilently() {
            fetch('/api/data')
                .then(response => response.json())
                .then(data => {
                    if (data.total_readings > currentDataCount) {
                        // Nouvelles données disponibles
                        currentDataCount = data.total_readings;
                        updateUI(data);
                        showSubtleNotification('Données mises à jour');
                    }

                    // Mettre à jour le statut de connexion
                    updateConnectionStatus(data.is_connected);
                })
                .catch(error => {
                    console.error('Erreur:', error);
                    updateConnectionStatus(false);
                });
        }

        // Mettre à jour le statut de connexion
        function updateConnectionStatus(isConnected) {
            const statusElement = document.getElementById('connection-status');
            if (isConnected) {
                statusElement.className = 'status-indicator pulse';
                statusElement.innerHTML = '<i class="fas fa-wifi"></i> ESP32-C6 CONNECTÉ - Données en temps réel';
            } else {
                statusElement.className = 'status-indicator offline';
                statusElement.innerHTML = '<i class="fas fa-plug"></i> ESP32-C6 DÉCONNECTÉ';
            }
        }

        // Mettre à jour l'interface utilisateur silencieusement
        function updateUI(data) {
            if (data.latest_data) {
                const latest = data.latest_data;

                // Mettre à jour les valeurs des capteurs avec animation subtile
                updateValueWithAnimation('soil-moisture-value', `${latest.soil_moisture.toFixed(1)}<span class="sensor-unit">%</span>`);
                updateValueWithAnimation('temperature-value', `${latest.temperature.toFixed(1)}<span class="sensor-unit">°C</span>`);
                updateValueWithAnimation('humidity-value', `${latest.air_humidity.toFixed(1)}<span class="sensor-unit">%</span>`);
                updateValueWithAnimation('radiation-value', `${latest.solar_radiation.toFixed(1)}<span class="sensor-unit">MJ/m²/j</span>`);

                // Mettre à jour les statistiques
                document.getElementById('total-readings').textContent = data.total_readings;
                document.getElementById('irrigation-count').textContent = data.irrigation_count;
                document.getElementById('avg-moisture').innerHTML = `${data.avg_moisture.toFixed(1)}<span class="sensor-unit">%</span>`;
                document.getElementById('ai-confidence').textContent = latest.probability.toFixed(3);

                // Mettre à jour le statut d'irrigation
                updateIrrigationStatus(latest.irrigation_decision);

                // Mettre à jour les informations de l'appareil
                document.getElementById('device-id').textContent = latest.device_id;
                document.getElementById('data-timestamp').textContent = latest.timestamp;
                document.getElementById('probability').textContent = (latest.probability * 100).toFixed(1);
                document.getElementById('last-update').textContent = data.last_update_time;

                // Mettre à jour l'historique
                updateHistory(data.recent_data);
            }
        }

        // Mettre à jour une valeur avec animation subtile
        function updateValueWithAnimation(elementId, newValue) {
            const element = document.getElementById(elementId);
            if (element.innerHTML !== newValue) {
                element.classList.add('updating');
                setTimeout(() => {
                    element.innerHTML = newValue;
                    setTimeout(() => {
                        element.classList.remove('updating');
                    }, 500);
                }, 100);
            }
        }

        // Mettre à jour le statut d'irrigation
        function updateIrrigationStatus(irrigationDecision) {
            const badge = document.getElementById('irrigation-badge');
            if (irrigationDecision) {
                badge.className = 'status-badge';
                badge.innerHTML = '<i class="fas fa-play"></i> IRRIGATION ACTIVE';
            } else {
                badge.className = 'status-badge inactive';
                badge.innerHTML = '<i class="fas fa-pause"></i> IRRIGATION PAUSÉE';
            }
        }

        // Mettre à jour l'historique
        function updateHistory(recentData) {
            const historyList = document.getElementById('history-list');

            if (recentData && recentData.length > 0) {
                historyList.innerHTML = recentData.map(item => `
                    <div class="history-item">
                        <div class="history-time">${item.timestamp}</div>
                        <div class="history-data">
                            <div><i class="fas fa-cloud-rain"></i> ${item.soil_moisture.toFixed(1)}%</div>
                            <div><i class="fas fa-thermometer-half"></i> ${item.temperature.toFixed(1)}°C</div>
                            <div><i class="fas fa-sun"></i> ${item.solar_radiation.toFixed(1)} MJ/m²/j</div>
                        </div>
                        <div class="history-decision ${item.irrigation_decision ? '' : 'waiting'}">
                            <i class="fas fa-${item.irrigation_decision ? 'check' : 'pause'}"></i>
                            ${item.irrigation_decision ? 'IRRIGUER' : 'ATTENTE'}
                        </div>
                    </div>
                `).join('');
            }
        }

        // Notification subtile (optionnelle)
        function showSubtleNotification(message) {
            // Créer une notification très discrète
            const notification = document.createElement('div');
            notification.style.cssText = `
                position: fixed;
                top: 10px;
                right: 10px;
                background: var(--primary);
                color: white;
                padding: 8px 12px;
                border-radius: 6px;
                font-size: 0.8em;
                opacity: 0.9;
                z-index: 1000;
                transition: all 0.3s ease;
            `;
            notification.textContent = message;
            document.body.appendChild(notification);

            // Supprimer automatiquement après 2 secondes
            setTimeout(() => {
                notification.style.opacity = '0';
                setTimeout(() => {
                    if (notification.parentNode) {
                        notification.parentNode.removeChild(notification);
                    }
                }, 300);
            }, 2000);
        }

        // Charger les données initiales
        function loadInitialData() {
            fetch('/api/data')
                .then(response => response.json())
                .then(data => {
                    currentDataCount = data.total_readings;
                    updateUI(data);
                    updateConnectionStatus(data.is_connected);
                })
                .catch(error => {
                    console.error('Erreur:', error);
                });
        }

        // Démarrer les mises à jour automatiques
        function startAutoUpdate() {
            // Mise à jour immédiate
            loadInitialData();

            // Mise à jour toutes les 3 secondes
            setInterval(updateDataSilently, 3000);
        }

        // Démarrer quand la page est chargée
        document.addEventListener('DOMContentLoaded', function() {
            startAutoUpdate();
        });
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/irrigation', methods=['POST'])
def receive_irrigation_data():
    global last_update_time

    try:
        data = request.get_json()
        print("🌱 Nouvelles données ESP32-C6 reçues:", data)

        # Ajouter un horodatage serveur FIABLE
        server_time = datetime.now()
        data['server_timestamp'] = server_time.strftime("%Y-%m-%d %H:%M:%S")
        data['server_timestamp_unix'] = server_time.timestamp()

        # Stocker les données
        agriculture_data.append(data)

        # Mettre à jour le temps de dernière mise à jour
        last_update_time = data.get('timestamp', 'N/A')

        print(f"✅ Données stockées. Total: {len(agriculture_data)}")
        print(f"🕒 Timestamp serveur: {data['server_timestamp']}")

        # Garder seulement les 50 dernières entrées
        if len(agriculture_data) > 50:
            agriculture_data.pop(0)

        return jsonify({
            "status": "success",
            "message": "Données agricoles reçues avec succès",
            "data_received": data,
            "total_readings": len(agriculture_data)
        })

    except Exception as e:
        print("❌ Erreur:", e)
        return jsonify({"status": "error", "message": str(e)}), 400

@app.route('/api/data', methods=['GET'])
def get_agriculture_data():
    # Vérifier la connexion pour l'API aussi
    is_connected_api = False
    latest_data = None
    recent_data = []

    if agriculture_data:
        latest_data = agriculture_data[-1]
        try:
            server_ts = latest_data.get('server_timestamp', '')
            if server_ts:
                data_time = datetime.strptime(server_ts, "%Y-%m-%d %H:%M:%S")
                is_connected_api = (datetime.now() - data_time) < timedelta(minutes=2)
            else:
                is_connected_api = True
        except:
            is_connected_api = len(agriculture_data) > 0

        recent_data = agriculture_data[-6:][::-1]

    total_readings = len(agriculture_data)
    irrigation_count = sum(1 for data in agriculture_data if data.get('irrigation_decision', 0))
    avg_moisture = sum(data.get('soil_moisture', 0) for data in agriculture_data) / total_readings if total_readings > 0 else 0

    return jsonify({
        "status": "success",
        "total_readings": total_readings,
        "is_connected": is_connected_api,
        "latest_data": latest_data,
        "recent_data": recent_data,
        "irrigation_count": irrigation_count,
        "avg_moisture": avg_moisture,
        "last_update_time": last_update_time
    })

@app.route('/debug')
def debug():
    debug_info = {
        "total_data": len(agriculture_data),
        "agriculture_data": agriculture_data,
        "last_update_time": last_update_time,
        "server_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    return jsonify(debug_info)

@app.route('/clear')
def clear_data():
    global agriculture_data, last_update_time
    agriculture_data = []
    last_update_time = None
    return jsonify({"status": "success", "message": "Données effacées"})

if __name__ == '__main__':
    print("🚀 Tableau de Bord Agriculture Intelligente Démarré")
    print("📍 Tableau de Bord: http://localhost:5001")
    print("📡 Point d'Accès API: http://localhost:5001/api/irrigation")
    print("🐛 Debug: http://localhost:5001/debug")
    print("🧹 Clear Data: http://localhost:5001/clear")
    print("🌞 Unité Radiation: MJ/m²/jour (compatible avec le modèle ML)")
    print("🔇 Mode: Mise à jour SILENCIEUSE - Pas de refresh visible")
    print("⏰ ESP32 envoie des données toutes les 30 secondes")
    print("🔄 Interface: Mise à jour toutes les 3 secondes sans rechargement")
    app.run(host='0.0.0.0', port=5001, debug=True)