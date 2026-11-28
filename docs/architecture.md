# Architecture du système

## Vue d’ensemble

Le dépôt contient un client embarqué, un serveur Flask avec persistance SQLite, une interface web, ainsi qu’un serveur de démonstration alternatif à la racine. Le flux principal documenté ici passe par `server-flask/app.py`.

```mermaid
flowchart LR
    subgraph Edge[Équipement de terrain — ESP32-C6]
        A[Génération des mesures simulées] --> B[Normalisation des entrées]
        B --> C[Modèle MLP embarqué]
        C --> D[Décision et probabilité]
        D --> E[Construction du JSON]
    end
    E -->|HTTP POST /api/irrigation| F[Flask — routes HTTP]
    F --> G[DataService]
    G --> H[Modèles SQLAlchemy]
    H --> I[(SQLite)]
    J[Navigateur] -->|GET /api/data| F
    F -->|Mesure récente et statistiques en JSON| J
    J --> K[Tableau de bord HTML/JavaScript]
```

## Responsabilités

| Élément | Responsabilité observée dans le code |
| --- | --- |
| `client-esp32-c6/main/main.c` | Initialise le Wi-Fi, génère les données de démonstration, appelle la prédiction, construit une requête HTTP et l’envoie au serveur. |
| `client-esp32-c6/main/irrigation_model.c` | Normalise les quatre entrées, calcule les couches du MLP, applique sigmoid et compare la probabilité au seuil de décision. |
| `server-flask/app.py` | Initialise Flask et la base, sert le tableau de bord et expose les routes de réception et de consultation. |
| `server-flask/services/data_service.py` | Centralise l’enregistrement, les agrégations, les statistiques, l’état de connexion, l’export et le nettoyage des mesures. |
| `server-flask/database/models.py` | Déclare les entités `AgricultureData` et `SystemStats` et leur représentation JSON. |
| `server-flask/database/database.py` | Configure SQLAlchemy et crée les tables au démarrage. |
| `server-flask/templates/index.html` | Affiche les mesures et statistiques et interroge l’API périodiquement depuis le navigateur. |
| `examples/in_memory_server.py` | Variante distincte : Flask et stockage temporaire en mémoire, sans service SQLite. |

## Séquence de traitement

1. `agriculture_management_task` prépare les mesures de démonstration dans le client.
2. `predict_irrigation` reçoit humidité du sol, température, humidité de l’air et rayonnement solaire ; la probabilité calculée est comparée à `0.5`.
3. `send_agriculture_data_socket` ouvre une connexion TCP, écrit une requête HTTP avec un corps JSON vers `/api/irrigation`, puis ferme la socket.
4. Flask ajoute `server_timestamp` à la charge utile et appelle `DataService.save_agriculture_data`.
5. Le service enregistre la mesure, met à jour les statistiques, puis applique la limite d’historique configurée.
6. Le navigateur appelle `/api/data` toutes les trois secondes et met à jour l’affichage sans recharger la page.

## Frontières et limites actuelles

- Le code client génère des valeurs simulées ; aucune lecture de capteur physique n’est visible dans le flux actuel.
- La décision d’irrigation est calculée et affichée, mais le code ne pilote pas de relais ni de pompe réelle.
- Le client utilise des paramètres Wi-Fi et une adresse serveur codés dans `main.c`.
- Le modèle est exécuté sur l’ESP32 : le serveur reçoit le résultat et les mesures, il ne réalise pas l’inférence.
- `examples/in_memory_server.py` et `server-flask/app.py` sont deux implémentations alternatives avec des modes de stockage différents.
- La carte utilise les données stockées par Flask ; elle ne communique pas directement avec l’ESP32.
