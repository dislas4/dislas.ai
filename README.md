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
