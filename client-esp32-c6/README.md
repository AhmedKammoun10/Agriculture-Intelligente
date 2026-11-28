# Client ESP32-C6

Ce composant embarqué génère actuellement des mesures agricoles simulées, les transmet au modèle MLP local pour obtenir une décision d’irrigation, puis envoie les valeurs et la décision au serveur Flask.

## Prérequis

- ESP-IDF installé et configuré dans le terminal.
- ESP32-C6 relié au même réseau local que le serveur Flask.
- Le serveur SQLite démarré et accessible sur le port `5001`.

## Configuration réseau

Dans `main/main.c`, configurez les constantes `WIFI_SSID`, `WIFI_PASS` et `SERVER_HOST` pour votre environnement local. Les identifiants fournis dans le dépôt sont masqués par `****`. Ne commitez pas de véritables identifiants Wi-Fi.

## Compilation et démarrage

Depuis ce dossier :

```bash
idf.py build
idf.py flash monitor
```

Le client envoie les mesures à `POST /api/irrigation`. Les détails de la charge utile sont documentés dans [`../docs/api.md`](../docs/api.md).

## Limites du prototype

Les entrées sont générées par le code de démonstration ; aucun pilote de capteur physique n’est utilisé dans le parcours actuel. La commande de pompe est également simulée dans les journaux, sans actionneur matériel.
