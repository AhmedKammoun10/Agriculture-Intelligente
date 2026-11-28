# Contribuer au projet

Ce dépôt contient un prototype ESP32-C6 et deux variantes de serveur Flask. Gardez chaque changement concentré sur un sujet et décrivez précisément ce qui entre dans le commit.

## Flux de travail conseillé

1. Créer une branche courte depuis `main` :

   ```bash
   git switch main
   git pull --ff-only
   git switch -c docs/project-organization
   ```

2. Modifier les fichiers concernés et examiner leur diff avant de les indexer.
3. Ajouter explicitement les fichiers concernés avec `git add <fichier>` ; évitez `git add .` tant que des fichiers locaux non examinés sont présents.
4. Vérifier `git diff --cached` et `git status` avant chaque commit.
5. Créer un commit clair, puis ouvrir une Pull Request vers `main`.

## Format des commits

Utilisez des messages Conventional Commits :

```text
type(scope): résumé bref
```

Exemples :

- `docs(readme): clarify setup and prototype limits`
- `docs(architecture): add system diagrams`
- `chore(server): declare Python dependencies`
- `fix(esp32): load network settings from configuration`

Les types usuels sont `feat`, `fix`, `docs`, `refactor`, `test` et `chore`. Un commit doit représenter un changement cohérent et relu.

## Vérifications avant publication

- Confirmer que le diff ne contient que les fichiers prévus.
- Vérifier que les bases SQLite, environnements virtuels, secrets et artefacts de build ne sont pas indexés ; le `.gitignore` couvre déjà les principaux cas.
- Le code ESP32 affiche maintenant **** pour le SSID et le mot de passe. Renseignez les valeurs locales avant toute connexion. Le commit initial contient les anciennes valeurs et une clé Flask de démonstration. Le masquage du fichier courant ne retire pas les anciennes valeurs des commits déjà créés. Si les identifiants sont réels, renouvelez-les et assainissez le dépôt avant publication publique.
- L’enregistrement `assets/demo/Enregistrement 2025-12-22 184942.mp4` est un fichier local non suivi d’environ 15 Mo. Décider explicitement s’il appartient au dépôt ; pour le versionner, envisager Git LFS. Ne pas l’ajouter implicitement avec `git add .`.
- `examples/in_memory_server.py` est également non suivi. L’ajouter seulement si la variante de serveur en mémoire doit faire partie du dépôt.
- Aucun fichier de licence n’est fourni. Choisir une licence avec le propriétaire du projet avant de présenter le dépôt comme open source.

## Dépendances du serveur

Les dépendances Python du serveur SQLite sont déclarées dans `requirements.txt`. Installez-les depuis la racine avec `python -m pip install -r requirements.txt`, puis lancez l’application depuis `server-flask` selon le README.
