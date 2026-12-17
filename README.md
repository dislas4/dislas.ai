# dislas.ai — Routeur d'IA sobre et explicable (MVP)

**dislas.ai** est un prototype full-stack de routage intelligent de requêtes d'IA. Son objectif est de sélectionner automatiquement le modèle d'IA le plus léger et le moins coûteux capable d'atteindre un seuil de qualité défini, tout en privilégiant l'hébergement européen et en justifiant chaque décision en langage clair.

> **Statut du projet :** MVP fonctionnel en mode **simulation déterministe** (sans appel à des API payantes externes ni conservation du contenu des requêtes).

---

## Pourquoi dislas.ai ?

Les entreprises envoient fréquemment l'ensemble de leurs requêtes vers les plus grands modèles d'IA, même pour des tâches simples (résumés, classification). Cela entraîne :
* Des **surcoûts importants** sur la facture mensuelle.
* Une **consommation énergétique inutile**.
* Un **manque de lisibilité** sur les arbitrages techniques et la localisation des données.

---

**dislas.ai** est un MVP full-stack conçu pour orienter chaque requête vers le modèle d'IA le plus adapté selon un compromis **qualité / coût / empreinte carbone / souveraineté européenne**, avec une explication transparente de chaque décision de routage.

---

## Fonctionnalités principales

* **Moteur de routage explicable** : sélectionne le meilleur modèle candidat en fonction du seuil de qualité souhaité (`threshold`), de la contrainte géographique (`eu_only`) et de la langue (`lang`).
* **Optimisation coût & Green IT** : compare les modèles pour éviter de solliciter un modèle surdimensionné sur une tâche simple.
* **API REST documentée** : back-end **FastAPI** avec validation **Pydantic** et documentation interactive **OpenAPI / Swagger**.
* **Interface web bilingue (FR/EN)** : front-end léger (Vanilla JS / Nginx) connecté en temps réel à l'API, avec tableau de bord et journal des décisions.
* **Tests automatisés** : suite de tests unitaires et d'API via **pytest**.
* **Déploiement reproductible** : stack complète conteneurisée avec **Docker Compose**.

---

## Stack technique

| Couche | Technologies |
| :--- | :--- |
| **Back-end** | Python 3.12, FastAPI, Uvicorn, Pydantic |
| **Front-end** | HTML5, CSS3, Vanilla JS (i18n FR/EN), Nginx 1.27 Alpine |
| **Tests** | Pytest |
| **Infrastructure** | Docker, Docker Compose |

---

## Architecture du MVP

```text
dislas-ai/
├── backend/                # API REST Python (FastAPI + Pydantic + Pytest)
│   ├── app/
│   │   ├── main.py         # Endpoints /health, /route, /stats, /logs
│   │   └── router_engine.py# Moteur de décision, calculs et explicabilité FR/EN
│   ├── tests/
│   │   └── test_router.py  # Tests unitaires automatisés
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/               # Interface web bilingue (HTML5 / CSS3 / JS vanilla)
│   ├── Dockerfile          # Serveur Nginx léger
│   └── index.html
├── docs/
│   └── CAHIER_DES_CHARGES.md
└── docker-compose.yml      # Orchestration complète en 1 commande


Démarrage rapide (Docker)
1. Cloner le dépôt
git clone [https://github.com/dislas4/dislas.ai.git](https://github.com/dislas4/dislas.ai.git)
cd dislas.ai

2. Lancer la stack complète
docker compose up --build -d

3. Accéder aux services
Interface web : http://localhost:8081
Documentation Swagger (API interactive) : http://localhost:8001/docs
Healthcheck : http://localhost:8001/health
(Les ports 8081 et 8001 sont utilisés en local pour éviter tout conflit avec les ports standards 8080 et 8000.)

Endpoints principaux
Méthode	    Route	    Description
GET	        /health	    Vérifie l'état du service back-end
POST	    /route	    Évalue un prompt et retourne le modèle choisi, les candidats et l'explication
GET	        /stats	    Retourne les statistiques agrégées de routage
GET	        /logs	    Retourne l'historique des décisions récentes (sans conserver le contenu sensible)

Exécuter les tests
Une fois les conteneurs démarrés :
docker compose exec backend pytest -v

Auteur
Jaures Ladislas Adehossi — @dislas4