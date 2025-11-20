# Application de gestion de décodeurs

Application web développée avec Flask (Python) permettant à un câblodistributeur de gérer ses clients, leurs décodeurs télévisuels et les opérations associées.
Le système offre une interface pour :
- administrer les clients et leurs équipements,
- surveiller et contrôler les décodeurs (état, redémarrage, réinitialisation),
- communiquer avec un simulateur d’API REST externe représentant le réseau de décodeurs.

Il s’agit d’un projet académique réalisé à l’UQTR dans le cadre du cours INF1007 – Conception logicielle, visant à appliquer MVC, UML et GRASP dans un contexte applicatif complet.

## Fonctionnalités
- Authentification et gestion des comptes utilisateurs  
- Gestion des clients (CRUD)  
- Gestion des décodeurs : consultation, contrôle, redémarrage  
- Intégration d’une **API REST externe**  
- Architecture **MVC** avec services métiers  
- Base de données **SQLite**

##  Technologies
- Python / Flask  
- HTML / CSS / JS  
- SQLite  
- UML, GRASP  
- Git / GitHub

##  Installation
```bash
pip install -r requirements.txt
python app.py
