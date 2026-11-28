# API HTTP — serveur Flask avec SQLite

Base URL locale par défaut : `http://<adresse-du-serveur>:5001`.

## Réception d’une mesure

`POST /api/irrigation` reçoit les données produites par l’ESP32. Le client définit le corps JSON et le serveur ajoute `server_timestamp` avant l’enregistrement.

Exemple de corps envoyé par le client :

```json
{
  "soil_moisture": 42.5,
  "temperature": 29.0,
  "air_humidity": 55.0,
  "solar_radiation": 18.2,
  "irrigation_decision": 1,
  "probability": 0.73,
  "timestamp": "12:30:00",
  "device_id": "esp32c6_field_001"
}
```

Réponse de succès observée :

```json
{
  "status": "success",
  "message": "Données agricoles sauvegardées avec succès",
  "data_id": 1,
  "total_readings": 1
}
```

Une erreur de sauvegarde retourne un statut HTTP 500 ; les exceptions de traitement de la route sont retournées avec HTTP 400.

## Lecture du tableau de bord

`GET /api/data` retourne les statistiques et les mesures les plus récentes :

```json
{
  "status": "success",
  "total_readings": 1,
  "is_connected": true,
  "latest_data": {},
  "recent_data": [],
  "irrigation_count": 0,
  "avg_moisture": 42.5,
  "last_update_time": "12:30:00"
}
```

La route `GET /api/dashboard` délègue à la même fonction de lecture.

## Routes complémentaires présentes dans le code

| Route | Fonction observée |
| --- | --- |
| `GET /` | Sert le tableau de bord HTML. |
| `GET /api/export` | Retourne les mesures exportées en JSON. |
| `GET /api/stats` | Retourne les statistiques détaillées et le nombre de mesures récentes. |
| `GET /debug` | Retourne des informations de diagnostic. |
| `GET /clear` | Efface les mesures et statistiques ; route destructive destinée au développement. |

## Contrat des données

Les champs de mesure persistés sont `device_id`, `soil_moisture`, `temperature`, `air_humidity`, `solar_radiation`, `irrigation_decision`, `probability`, `timestamp` et `server_timestamp`. Le modèle ajoute aussi `id` et `created_at`.

Limite vérifiée dans le code : `/api/stats` référence `AgricultureData` et `timedelta` sans les importer dans `app.py`, et `/clear` référence des modèles qui ne sont pas importés non plus. Ces deux routes sont donc présentes, mais ne fonctionnent pas dans leur état présent.

Le serveur Flask avec SQLite est implémenté dans `server-flask/app.py`. `examples/in_memory_server.py` est une variante séparée en mémoire, avec son propre comportement et sans persistance SQLite.
