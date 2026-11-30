# Agriculture intelligente

Projet de démonstration d’un système d’irrigation assisté par une décision calculée sur ESP32-C6. Le client génère des mesures agricoles, évalue ces mesures avec un modèle MLP embarqué et transmet le résultat à un serveur Flask. Le tableau de bord affiche les dernières mesures et l’historique enregistré.

> **État du prototype :** le code ESP32 fourni génère des mesures simulées. Les valeurs ne proviennent pas encore de capteurs physiques et la commande de pompe est simulée dans les journaux. Le projet démontre le flux de décision et de visualisation ; il ne commande pas actuellement un dispositif d’irrigation réel.

## Architecture

```mermaid
flowchart LR
    A[ESP32-C6<br/>Génération des mesures] --> B[Modèle MLP embarqué<br/>Normalisation et prédiction]
    B --> C[Requête HTTP POST<br/>JSON sur le réseau local]
    C --> D[Serveur Flask<br/>API et logique applicative]
    D --> E[(SQLite<br/>Mesures et statistiques)]
    F[Navigateur web] -->|GET /api/data| D
    D -->|JSON| F
    F --> G[Tableau de bord<br/>Mise à jour périodique]
```

Consultez [la documentation d’architecture](docs/architecture.md), [les API](docs/api.md) et [le guide de présentation](docs/presentation.md).
Voir aussi [les consignes de contribution et de préparation GitHub](CONTRIBUTING.md).

## Structure du dépôt

- `client-esp32-c6/main/main.c` : initialisation du client, génération des mesures, calcul de décision et envoi réseau.
- `client-esp32-c6/main/irrigation_model.c` et `.h` : inférence du modèle MLP embarqué.
- `server-flask/app.py` : serveur Flask et routes HTTP.
- `server-flask/services/data_service.py` : persistance, agrégation et récupération des données.
- `server-flask/database/` : modèles SQLAlchemy et initialisation SQLite.
- `server-flask/templates/index.html` : interface web et actualisation des données.
- `examples/in_memory_server.py` : serveur de démonstration alternatif qui conserve les mesures en mémoire, sans SQLite.
- `assets/demo/` : enregistrement vidéo de démonstration.
- `docs/` : architecture, contrat des API et support de présentation.

## Démarrage

### Serveur Flask avec SQLite

Depuis le dossier du serveur, installez Flask et Flask-SQLAlchemy dans votre environnement Python, puis lancez l’application :

```bash
python -m pip install -r requirements.txt
cd server-flask
python app.py
```

Le tableau de bord est servi sur `http://localhost:5001`. La base `agriculture.db` est créée dans `server-flask` au premier démarrage. L’ESP32 doit pouvoir joindre l’adresse réseau du serveur sur le port `5001`.

### Client ESP32-C6

Avec ESP-IDF installé et configuré :

```bash
cd client-esp32-c6
idf.py build
idf.py flash monitor
```

Les paramètres réseau et l’adresse du serveur sont définis dans `client-esp32-c6/main/main.c`. Ils doivent correspondre au réseau local utilisé. Le client contacte l’API `POST /api/irrigation`.

### Serveur de démonstration en mémoire

À la racine du dépôt, `python examples/in_memory_server.py` démarre une variante distincte. Elle conserve au plus 50 lectures en mémoire et ne partage pas la base SQLite du serveur situé dans `server-flask`.

## Parcours d’une mesure

1. Le client ESP32 produit quatre valeurs : humidité du sol, température, humidité de l’air et rayonnement solaire.
2. Le modèle embarqué normalise ces entrées, applique ses couches MLP et retourne une probabilité ainsi qu’une décision au seuil codé dans le modèle.
3. Le client envoie les valeurs, la décision et l’identifiant de l’appareil sous forme de JSON.
4. Flask ajoute l’horodatage serveur et délègue la sauvegarde à `DataService`.
5. SQLAlchemy enregistre la mesure dans SQLite et actualise les statistiques.
6. Le navigateur interroge périodiquement `GET /api/data` et actualise le tableau de bord.

## Limites connues à présenter

- Les entrées sont simulées dans le client actuel ; les capteurs physiques restent à intégrer.
- La sortie « irrigation » est une décision logicielle et une simulation dans les journaux, sans commande électrique de pompe.
- Le client ESP32 contient des marqueurs Wi-Fi et une adresse IP de documentation (`192.0.2.1`) ; remplacez-les localement par les paramètres de votre réseau avant l’utilisation.
- `server-flask/app.py` et `examples/in_memory_server.py` sont deux serveurs alternatifs, pas deux composants à lancer simultanément sur le même port.
- Le mode debug Flask convient au développement local et doit être désactivé pour un déploiement.
