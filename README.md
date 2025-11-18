# 🌱 Agriculture Intelligente

Système de monitoring agricole avec ESP32-C6 et serveur Flask pour l'irrigation intelligente.

## 🚀 Démarrage Rapide

### ESP32-C6
```bash
cd client-esp32-c6
idf.py build flash monitor


Serveur Flask
cd server-flask
pip install -r requirements.txt
python app.py


Agriculture-Intelligente/
├── client-esp32-c6/     # Code ESP32
├── server-flask/        # Serveur web
└── docs/               # Documentation

🔧 Fonctionnalités
✅ Monitoring temps réel (humidité, température, radiation)

✅ Décision d'irrigation intelligente

✅ Interface web responsive

✅ Base de données SQLite

✅ API RESTful