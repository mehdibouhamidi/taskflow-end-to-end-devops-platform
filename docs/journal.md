# Journal du projet TaskFlow

## But du projet

Construire une plateforme DevOps complète autour d'une petite API de gestion de tâches (FastAPI + PostgreSQL).

L'API reste volontairement simple. Le vrai sujet est tout ce qui l'entoure : la tester, l'emballer, la déployer, la surveiller et la garder disponible en cas de panne.

## Les grandes parties

| Partie | Objectif | État |
|---|---|---|
| 1. Pipeline CI/CD | Un `git push` teste, emballe, scanne et publie l'application | En cours |
| 2. Terraform sur AWS | Créer et détruire l'infrastructure avec du code | À faire |
| 3. Kubernetes | Déployer l'application sur un cluster | À faire |
| 4. Monitoring | Voir l'état du système et recevoir des alertes | À faire |
| 5. Haute disponibilité | Résister aux pannes, et le prouver | À faire |

---

## Partie 1 : Pipeline CI/CD

**But :** passer automatiquement du code à une image Docker testée, scannée et publiée.

```
git push → lint (Ruff) → tests (pytest) → image Docker → scan (Trivy) → publication (GHCR)
```

### Avancement

- [x] 1. API avec `/health`
- [x] 2. Routes `/tasks`
- [x] 3. Tests automatiques
- [x] 4. Base de données PostgreSQL
- [x] 5. Image Docker de l'API
- [ ] 6. Dépôt GitHub et pipeline

### Étape 1 : API avec `/health`

**Ce que j'ai fait :** créé un environnement Python isolé (`.venv`), installé FastAPI et Uvicorn, puis écrit la route `/health` dans `app/main.py`.

**Pourquoi :** `/health` indique que l'application est vivante. Docker, Kubernetes et le monitoring s'en serviront plus tard.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install fastapi uvicorn
uvicorn app.main:app --reload
```

**À retenir :** FastAPI sert à écrire l'API, Uvicorn est le serveur qui la fait tourner.

### Étape 2 : routes `/tasks`

**Ce que j'ai fait :** ajouté `GET /tasks` pour lire les tâches et `POST /tasks` pour en créer une. Au début, elles étaient gardées dans une liste Python.

**À retenir :**

- Il y a deux modèles : `TaskCreate` (ce que le client envoie) et `Task` (ce que l'API renvoie). Le client ne choisit donc ni l'`id` ni `done`.
- `201` veut dire « créé », `422` veut dire « données invalides ».
- Une liste en mémoire est perdue à chaque redémarrage, d'où le besoin d'une base de données.

### Étape 3 : tests automatiques

**Ce que j'ai fait :** écrit 5 tests avec pytest, puis cassé `/health` exprès pour voir un test échouer.

**Pourquoi :** le pipeline lancera ces tests à chaque push. Si l'un d'eux échoue, l'image ne sera pas publiée.

```powershell
python -m pytest
```

**À retenir :** une *fixture* est du code que pytest prépare pour les tests. On teste aussi les cas d'erreur, comme une tâche sans titre.

### Étape 4 : base de données PostgreSQL

**Ce que j'ai fait :**

- lancé PostgreSQL 17 dans un conteneur avec `docker-compose.yml` ;
- connecté l'API à la base avec SQLAlchemy (`app/database.py`) ;
- créé une base séparée, `tasks_test`, pour les tests (`tests/conftest.py`).

**Pourquoi :** les tâches survivent maintenant au redémarrage de l'API, et les tests n'effacent jamais les vraies données.

```powershell
docker compose up -d
docker compose exec db createdb -U tasks tasks_test
uvicorn app.main:app --reload --env-file .env
docker compose exec db psql -U tasks -c "SELECT * FROM tasks;"
```

**À retenir :**

- Le mot de passe est dans `.env`, qui est ignoré par Git.
- Un *volume* Docker garde les données même si le conteneur est supprimé.
- Une *image* est un modèle, un *conteneur* est un programme lancé à partir de ce modèle.

### Étape 5 : image Docker de l'API

**Ce que j'ai fait :**

- figé les versions des librairies dans `requirements.txt` (pour l'API) et `requirements-dev.txt` (pour les tests) ;
- écrit un `Dockerfile` en deux étapes pour construire l'image de l'API ;
- exclu `.env`, `.venv` et les tests de l'image avec `.dockerignore` ;
- ajouté le service `api` dans `docker-compose.yml`, à côté de la base.

**Pourquoi :** avant, l'API dépendait du Python installé sur mon PC. Maintenant, l'image contient tout ce qu'il lui faut, et une seule commande démarre l'API et la base.

```powershell
docker build -t tasks-api .
docker run --rm tasks-api whoami
docker compose up -d --build
docker compose ps
curl.exe http://localhost:8000/tasks
```

**Résultat :** les deux conteneurs sont `healthy`, l'API tourne avec l'utilisateur `app` et l'image pèse environ 66 Mo compressée. Le premier build a pris 176 secondes, le suivant 2,3 secondes grâce au cache.

**À retenir :**

- `RUN` s'exécute pendant la construction de l'image, `CMD` au démarrage du conteneur.
- `AS builder` donne un nom à la première étape. `COPY --from=builder` récupère son résultat, et le reste n'arrive pas dans l'image finale.
- L'API ne tourne pas en root, ce qui limite les dégâts en cas de faille.
- Dans un conteneur, `127.0.0.1` désigne le conteneur lui-même. L'API joint donc la base par le nom du service : `db`.
- Uvicorn écoute sur `0.0.0.0`, sinon l'API serait injoignable depuis l'extérieur du conteneur.
- `depends_on` avec `service_healthy` fait attendre l'API jusqu'à ce que PostgreSQL soit prêt.

---

## Pannes rencontrées

| Symptôme | Cause | Solution |
|---|---|---|
| `failed to connect to the docker API` | Docker Desktop n'était pas démarré | Démarrer Docker Desktop, puis vérifier avec `docker info` |
| `StarletteDeprecationWarning` au lancement des tests | `httpx` est déprécié pour le client de test | Remplacer `httpx` par `httpx2` |
| `ImportError: cannot import name 'tasks'` | Un fichier de test importait encore l'ancienne liste Python, remplacée par la base | Supprimer les anciens imports du fichier de test |

---

## Modèle pour la prochaine étape

```markdown
### Étape N : titre

**Ce que j'ai fait :**

**Pourquoi :**

**À retenir :**
```
