# API Python - Système de recommandation KNN

![image](https://img.shields.io/badge/Python-FFD43B?style=for-the-badge&logo=python&logoColor=blue) ![image]( https://img.shields.io/badge/fastapi-109989?style=for-the-badge&logo=FASTAPI&logoColor=white)


API de recommandation de jeux de société basée sur un algorithme KNN (K-Nearest Neighbors).

## 📋 Description

Cette API permet de générer des recommandations personnalisées de jeux de société pour les utilisateurs en se basant sur leurs achats et notes précédents. L'algorithme KNN (K-Nearest Neighbors) analyse les similarités entre utilisateurs pour proposer des jeux susceptibles de plaire.

## 🚀 Installation

### 1. Créer l'environnement virtuel
```bash
python3 -m venv venv
```

### 2. Activer l'environnement virtuel
```bash
source venv/bin/activate
```

Vous devriez voir `(venv)` apparaître dans votre terminal.

### 3. Installer les dépendances
```bash
pip install -r requirements.txt
```

## 📊 Génération des données de test

Pour générer un jeu de données factices (utilisateurs, jeux, achats, notes) :
```bash
python generate_fake_data.py
```

Cela créera 3 fichiers CSV dans le dossier `data/` :
- `games.csv` : 30 jeux avec leurs caractéristiques
- `users.csv` : 50 utilisateurs
- `purchases.csv` : ~200 achats avec notes

## 🎮 Utilisation

### Lancer l'API
```bash
uvicorn main:app --reload
```

L'API sera accessible sur : `http://127.0.0.1:8000`

Documentation interactive : `http://127.0.0.1:8000/docs`

### Endpoints disponibles

#### `GET /`
Informations sur l'API et liste des endpoints disponibles.

#### `GET /model/status`
Retourne le statut du modèle de recommandation (entraîné ou non, nombre d'utilisateurs/jeux).

#### `POST /model/train`
Entraîne ou réentraîne le modèle avec les données actuelles.

#### `POST /recommendations/`
Génère 5 recommandations pour un utilisateur donné.

**Body exemple :**
```json
{
  "user_id": 1,
  "purchases": [
    {"game_id": 1, "rating": 4.5},
    {"game_id": 3, "rating": 5.0}
  ]
}
```

#### `POST /recommendations/{n}`
Génère N recommandations (entre 1 et 20) pour un utilisateur.

**Exemple :** `POST /recommendations/10` avec le même body que ci-dessus.

## 🧪 Tests

### Tester le chargement des données
```bash
python data_loader.py
```

### Tester le modèle KNN directement
```bash
python ml_model.py
```

### Tester le module de recommandation
```bash
python recommendation.py
```

## 🤖 Algorithme KNN

### Principe

L'algorithme utilise une approche **User-based Collaborative Filtering** :

1. **Création d'une matrice utilisateur-jeu** : chaque ligne représente un utilisateur, chaque colonne un jeu, les valeurs sont les notes.

2. **Calcul de similarité** : utilisation de la similarité cosinus pour trouver les utilisateurs ayant des goûts similaires.

3. **Génération de recommandations** : pour un utilisateur donné, on trouve les K utilisateurs les plus similaires (K=5 par défaut), puis on recommande les jeux qu'ils ont bien notés (≥3.5/5) et que l'utilisateur cible n'a pas encore achetés.

4. **Scoring** : chaque recommandation reçoit un score = similarité × note du jeu.

### Données nécessaires

Pour qu'un système de recommandation soit efficace, nous avons identifié les données suivantes comme essentielles :

- **Historique d'achats** : quels jeux l'utilisateur a achetés
- **Notes/évaluations** : la satisfaction de l'utilisateur pour chaque jeu (note sur 10, convertie en note sur 5 en interne)
- **Caractéristiques des jeux** : catégorie, complexité, durée, nombre de joueurs (utilisées pour les recommandations de fallback)

### Cas particuliers

- **Nouvel utilisateur** (cold start) : retourne les jeux les plus populaires (meilleure note moyenne + nombre d'achats)
- **Utilisateur avec peu d'achats** : complète avec des jeux populaires si pas assez de recommandations personnalisées

## 📁 Structure du projet
```
.
├── data/                   # Données CSV (généré par generate_fake_data.py)
│   ├── games.csv
│   ├── users.csv
│   └── purchases.csv
├── model/                  # Modèle KNN sauvegardé (généré automatiquement)
│   └── knn_model.pkl
├── venv/                   # Environnement virtuel (non committé)
├── main.py                 # Point d'entrée de l'API FastAPI
├── models.py               # Modèles Pydantic pour validation des données
├── recommendation.py       # Logique de recommandation (interface avec le modèle)
├── ml_model.py             # Implémentation de l'algorithme KNN
├── data_loader.py          # Chargement et préparation des données
├── generate_fake_data.py   # Script de génération de données de test
├── requirements.txt        # Dépendances Python
└── README.md              # Documentation
```

## 🔄 Intégration avec l'API Spring Boot

Cette API Python est conçue pour communiquer avec l'API Spring Boot du projet GamesUP :

1. **Spring Boot** envoie les données utilisateur (ID + historique d'achats/notes) à l'endpoint `/recommendations/`
2. **API Python** génère les recommandations via le modèle KNN
3. **Spring Boot** reçoit la liste de jeux recommandés et les affiche à l'utilisateur

Le modèle peut être réentraîné périodiquement via l'endpoint `/model/train` lorsque de nouvelles données sont disponibles.

## 🛑 Désactiver l'environnement virtuel

Quand vous avez terminé :
```bash
deactivate
```

## 🎓 Technologies utilisées

- **FastAPI** : Framework web moderne et rapide
- **Pandas** : Manipulation de données
- **NumPy** : Calculs numériques
- **scikit-learn** : Algorithmes de Machine Learning (similarité cosinus)
- **Pydantic** : Validation des données
- **Uvicorn** : Serveur ASGI

## 📝 Notes

- Le modèle est sauvegardé automatiquement après entraînement dans `model/knn_model.pkl`
- Au démarrage de l'API, si un modèle existe déjà, il est chargé automatiquement
- Les données de test sont générées aléatoirement mais avec une logique (utilisateurs ont des préférences de catégories)