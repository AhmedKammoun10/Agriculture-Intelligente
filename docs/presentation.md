# Présenter le projet

## Résumé en une phrase

Un prototype IoT d’irrigation intelligente qui calcule une décision à partir de mesures agricoles sur ESP32-C6 et visualise les résultats dans un tableau de bord web alimenté par Flask et SQLite.

## Plan de présentation suggéré

1. **Problème et objectif** — surveiller des conditions agricoles et rendre la décision d’irrigation visible.
2. **Architecture** — présenter le trajet ESP32-C6 → API Flask → SQLite → navigateur.
3. **Calcul embarqué** — décrire les quatre entrées, la normalisation, le MLP et sa probabilité de décision.
4. **API et stockage** — montrer la réception `POST /api/irrigation`, l’enregistrement et la consultation `GET /api/data`.
5. **Démonstration** — démarrer le serveur, lancer le client ESP-IDF sur le même réseau, puis observer les mesures dans le tableau de bord.
6. **Limites et suite** — distinguer les mesures simulées des capteurs réels et la décision logicielle d’une commande physique de pompe.

## Schéma en blocs

```mermaid
flowchart LR
    A[Mesures agricoles<br/>actuellement simulées] --> B[ESP32-C6]
    B --> C[Modèle MLP embarqué]
    C --> D[Décision et probabilité]
    D --> E[API Flask]
    E --> F[(Base SQLite)]
    E --> G[Tableau de bord web]
    F --> G
```

## Démonstration pas à pas

1. Lancer `python app.py` depuis `server-flask`.
2. Ouvrir `http://localhost:5001` depuis un navigateur qui peut joindre le serveur.
3. Configurer dans le client ESP32 le réseau Wi-Fi et l’adresse IP du serveur.
4. Compiler, flasher et ouvrir le moniteur série avec `idf.py build`, `idf.py flash monitor`.
5. Observer les journaux série, puis les nouvelles mesures, la décision et l’historique dans le tableau de bord.

## Formulation exacte de l’état actuel

Le client visible dans le dépôt génère des mesures de démonstration et exécute le modèle embarqué. Le tableau de bord montre les valeurs transmises et la décision calculée. Les capteurs physiques et l’actionneur d’irrigation sont des extensions à réaliser ; la sortie de pompe affichée dans les journaux est simulée.

## Questions fréquentes

- **Où est calculée la décision ?** Dans `client-esp32-c6/main/irrigation_model.c`, sur l’ESP32.
- **Où sont conservées les mesures ?** Dans SQLite via SQLAlchemy, avec le serveur `server-flask/app.py`.
- **Le serveur pilote-t-il la pompe ?** Non. Le dépôt montre une simulation de l’action, pas une commande matérielle.
- **Pourquoi existe-t-il `examples/in_memory_server.py` ?** C’est une variante Flask autonome qui garde les mesures en mémoire ; elle n’utilise pas la base de données de `server-flask`.
