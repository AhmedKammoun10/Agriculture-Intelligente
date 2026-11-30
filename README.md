# 🌱 Système d'Irrigation Intelligent (Smart Agriculture IoT & Edge ML)

[![ESP-IDF](https://img.shields.io/badge/ESP--IDF-v5.0+-E7352C?style=for-the-badge&logo=espressif&logoColor=white)](https://docs.espressif.com/projects/esp-idf/)
[![Hardware](https://img.shields.io/badge/Hardware-ESP32--C6-black?style=for-the-badge&logo=espressif)](https://www.espressif.com/en/products/socs/esp32-c6)
[![Machine Learning](https://img.shields.io/badge/Edge_ML-MLP_Classifier-FF6F00?style=for-the-badge&logo=scikitlearn&logoColor=white)](https://scikit-learn.org/)
[![Flask](https://img.shields.io/badge/Flask-API_Server-000000?style=for-the-badge&logo=flask&logoColor=white)](https://palletsprojects.com/p/flask/)
[![SQLite](https://img.shields.io/badge/SQLite-Database-003B57?style=for-the-badge&logo=sqlite&logoColor=white)](https://www.sqlite.org/)
[![C](https://img.shields.io/badge/Firmware-C-A8B9CC?style=for-the-badge&logo=c&logoColor=white)](https://en.wikipedia.org/wiki/C_(programming_language))

Système embarqué IoT et Edge Machine Learning conçu pour l'agriculture de précision. Le projet intègre un microcontrôleur **ESP32-C6 (RISC-V)** exécutant un modèle de réseau de neurones (**MLP**) directement sur la cible pour décider de l'irrigation en temps réel, couplé à un serveur **Flask** et une base **SQLite** pour la persistance et la supervision web.

---

## 📌 Architecture Globale

Le système fonctionne en boucle fermée distribuée :
1. **Acquisition & Traitement Embarqué (ESP32-C6)** : Évaluation locale de 4 paramètres agronomiques par normalisation et inférence directe dans le firmware C.
2. **Communication Réseau (Wi-Fi / HTTP)** : Transmission périodique des mesures et de la décision calculée en payload JSON.
3. **Persistance & Dashboard (Flask / SQLite)** : Réception par API REST, stockage horodaté et visualisation dynamique sur tableau de bord web.

```mermaid
flowchart LR
    subgraph Edge ["⚡ Nœud Embarqué (ESP32-C6 / RISC-V)"]
        SENS["Capteurs Agronomiques<br/>(Humidité sol, T°, Humidité air, Radiation)"] --> SCALE["Normalisation des entrées<br/>(SCALER_MEAN & SCALER_SCALE)"]
        SCALE --> MLP["Modèle MLP Embarqué (C)<br/>Couches 4 -> 8 -> 4 -> 1 (ReLU + Sigmoïde)"]
        MLP --> DEC["Décision d'Irrigation<br/>(0 = Non / 1 = Oui + Probabilité)"]
    end

    subgraph Server ["🌐 Serveur & Supervision (Flask)"]
        DEC -->|Wi-Fi / HTTP POST<br/>/api/irrigation| API["API REST (app.py)"]
        API --> DB[("SQLite Database<br/>(agriculture.db)")]
        DB --> DASH["Tableau de bord Web<br/>(HTML5 / CSS / JavaScript)"]
    end
```

---

## 🧠 Modèle Machine Learning Embarqué (MLP)

Le modèle d'inférence est directement implémenté en langage **C** (`client-esp32-c6/main/irrigation_model.c`) pour garantir une exécution ultra-rapide sans dépendance externe :
- **Entrées (4 variables)** :
  - `soil_moisture` : Humidité du sol (%)
  - `temperature` : Température ambiante (°C)
  - `air_humidity` : Humidité relative de l'air (%)
  - `solar_radiation` : Rayonnement solaire ($MJ/m^2$ ou équivalent)
- **Architecture Réseau** :
  - **Couche d'entrée** : 4 neurones
  - **Couche cachée 1** : 8 neurones avec activation **ReLU**
  - **Couche cachée 2** : 4 neurones avec activation **ReLU**
  - **Couche de sortie** : 1 neurone avec fonction **Sigmoïde** retournant la probabilité d'arrosage
- **Seuil de décision** : Déclenchement de l'irrigation si `probability >= 0.5`.

---

## 🌐 Endpoints de l'API REST (Flask)

Le serveur Flask écoute sur le port `5001` :

| Méthode | Endpoint | Description | Payload Exemple |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/irrigation` | Réception et stockage des mesures transmises par l'ESP32 | `{"soil_moisture": 42.5, "temperature": 29.0, "air_humidity": 55.0, "solar_radiation": 18.2, "irrigation_decision": 1, "probability": 0.73, "timestamp": "12:30:00", "device_id": "esp32c6_field_001"}` |
| `GET` | `/api/data` | Récupération des dernières mesures et statistiques agrégées | Réponse JSON complète |
| `GET` | `/api/export` | Export des enregistrements au format JSON | Liste complète |
| `GET` | `/` | Dashboard de supervision en temps réel | Page web interactive |

---

## 📂 Structure du Répertoire

```text
Agriculture-Intelligente/
├── assets/
│   └── demo/                 # Vidéos de démonstration du système en fonctionnement
├── client-esp32-c6/          # Projet firmware ESP-IDF
│   ├── main/
│   │   ├── CMakeLists.txt
│   │   ├── irrigation_model.c # Implémentation C du réseau de neurones MLP
│   │   ├── irrigation_model.h # Déclarations & poids du modèle
│   │   └── main.c             # Logique d'acquisition, Wi-Fi & requêtes HTTP
│   ├── CMakeLists.txt
│   ├── sdkconfig              # Configuration matérielle ESP-IDF
│   └── README.md
├── docs/                     # Documentation d'architecture & contrats d'API
│   ├── api.md
│   ├── architecture.md
│   └── presentation.md
├── server-flask/             # Serveur backend & supervision web
│   ├── database/             # Modèles SQLAlchemy & gestion SQLite
│   ├── services/             # Logique métier et agrégation de données
│   ├── templates/            # Interface graphique HTML/CSS
│   ├── app.py                # Point d'entrée de l'application Flask
│   └── config.py             # Configuration des ports et base de données
├── examples/                 # Serveur léger de test en mémoire (sans base)
├── requirements.txt          # Dépendances Python (Flask, Flask-SQLAlchemy, etc.)
└── README.md                 # Documentation principale
```

---

## 🚀 Démarrage Rapide

### 1. Démarrage du Serveur Flask
```bash
# Créer et activer l'environnement virtuel
python -m venv .venv
source .venv/bin/activate    # Sur Windows : .venv\Scripts\activate

# Installer les dépendances
pip install -r requirements.txt

# Lancer le serveur
cd server-flask
python app.py
```
Le tableau de bord est accessible sur **`http://localhost:5001`**. La base de données `agriculture.db` s'initialise automatiquement.

### 2. Compilation et Flash du Firmware ESP32-C6
Prérequis : Avoir installé la chaîne d'outils **ESP-IDF v5.x**.

```bash
cd client-esp32-c6

# Configuration du Wi-Fi et de l'IP du serveur Flask (via menuconfig si nécessaire)
idf.py set-target esp32c6
idf.py build

# Flash et affichage du moniteur série
idf.py -p COMx flash monitor   # Remplacer COMx par votre port série
```

---

## 🛠️ Stack Technique

- **Microcontrôleur** : ESP32-C6 (32-bit RISC-V, 160 MHz, Wi-Fi 6, BLE 5).
- **Firmware** : C embarqué, framework ESP-IDF, FreeRTOS tasks, esp_http_client.
- **Machine Learning** : Modèle Multi-Layer Perceptron (MLP) compilé en C (ReLU, Sigmoid).
- **Backend & Données** : Python 3.9+, Flask, Flask-SQLAlchemy, SQLite.
- **Frontend** : Dashboard HTML5, CSS3, JavaScript avec actualisation périodique.

---

## 👨‍💻 Auteur

- **Ahmed KAMMOUN** — *Ingénieur en Systèmes Embarqués*
- [GitHub](https://github.com/AhmedKammoun10) • [LinkedIn](https://www.linkedin.com/in/ahmed-kammoun-b79196308) • [Portfolio](https://ahmedkammoun10.github.io/portfilio-Ahmed-KAMMOUN/)
