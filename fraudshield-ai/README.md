# FRAUDSHIELD AI

## Système intelligent de détection et de prédiction des fraudes Mobile Money en temps réel

![Version](https://img.shields.io/badge/version-1.0.0-blue)
![Python](https://img.shields.io/badge/python-3.8+-green)
![License](https://img.shields.io/badge/license-MIT-orange)

---

## 📋 Description

**FRAUDSHIELD AI** est un système complet de détection de fraudes pour les transactions Mobile Money, développé dans le cadre d'un hackathon étudiant.

Ce prototype utilise l'intelligence artificielle (Machine Learning) pour :
- Analyser les transactions en temps réel
- Calculer un score de risque de fraude (0-100%)
- Classifier les transactions (NORMALE / SUSPECTE / FRAUDE PROBABLE)
- Expliquer les décisions de l'IA grâce à SHAP
- Identifier les comptes utilisateurs à risque
- Générer des alertes automatiques

> ⚠️ **IMPORTANT** : Ce projet est un **prototype académique**. Il utilise exclusivement des données synthétiques et ne doit en aucun cas être utilisé avec de vraies données bancaires ou personnelles.

---

## 🎯 Fonctionnalités Principales

### Dashboard Interactif
- Vue d'ensemble des statistiques
- Répartition des transactions (normales/suspectes/fraudes)
- Graphiques interactifs Plotly
- Alertes en temps réel

### Analyse des Transactions
- Score de risque détaillé
- Explications SHAP des décisions
- Détection d'anomalies multiples
- Historique complet

### Monitoring Temps Réel
- Simulation de flux de transactions
- Alertes instantanées
- Mise à jour automatique

### Comptes à Risque
- Identification des utilisateurs suspects
- Scoring par comportement
- Historique des activités

---

## 🏗️ Architecture Technique

```
fraudshield-ai/
├── data/
│   ├── raw/                    # Dataset brut
│   ├── processed/              # Dataset traité
│   └── generate_dataset.py     # Générateur de données synthétiques
│
├── notebooks/
│   └── fraud_analysis.ipynb    # Analyse exploratoire
│
├── src/
│   ├── data_processing/        # Prétraitement
│   ├── features/               # Ingénierie des features
│   ├── models/                 # Entraînement
│   ├── prediction/             # Prédiction & SHAP
│   └── explainability/         # Explicabilité
│
├── backend/
│   ├── main.py                 # API FastAPI
│   ├── routes/                 # Endpoints
│   └── services/               # Services métier
│
├── frontend/
│   └── dashboard.py            # Dashboard Streamlit
│
├── models/                     # Modèles entraînés
├── tests/                      # Tests unitaires
├── requirements.txt            # Dépendances
├── Dockerfile                  # Containerisation
└── README.md                   # Ce fichier
```

---

## 🚀 Installation Rapide

### Prérequis
- Python 3.8+
- pip

### Étape 1 : Cloner le projet

```bash
cd /workspace/fraudshield-ai
```

### Étape 2 : Installer les dépendances

```bash
pip install -r requirements.txt
```

### Étape 3 : Générer le dataset synthétique

```bash
python data/generate_dataset.py
```

### Étape 4 : Entraîner le modèle

```bash
python src/train_model.py
```

### Étape 5 : Lancer l'API Backend

```bash
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

### Étape 6 : Lancer le Dashboard

Ouvrez un nouveau terminal :

```bash
streamlit run frontend/dashboard.py
```

### Étape 7 : Accéder à l'application

- **Dashboard** : http://localhost:8501
- **API Docs** : http://localhost:8000/docs

---

## 📊 Dataset Synthétique

Le générateur crée 50 000 transactions avec :
- **3% de transactions frauduleuses** (1 500 fraudes)
- **97% de transactions normales** (48 500 normales)

### Variables incluses :

| Variable | Description |
|----------|-------------|
| transaction_id | Identifiant unique |
| user_id | ID de l'utilisateur |
| receiver_id | ID du bénéficiaire |
| amount | Montant de la transaction |
| hour | Heure de la transaction |
| location | Ville de la transaction |
| device_id | Appareil utilisé |
| account_age_days | Ancienneté du compte |
| num_transactions_last_10min | Fréquence récente |
| is_new_receiver | Nouveau bénéficiaire |
| is_new_device | Nouvel appareil |
| distance_from_usual_location_km | Distance inhabituelle |
| is_fraud | Cible (0=normal, 1=fraude) |

### Motifs de fraude simulés :

1. **Montant élevé** - Transactions anormalement grandes
2. **Transaction nocturne** - Heures inhabituelles (2h-5h)
3. **Succession rapide** - Multiples transactions en peu de temps
4. **Nouveau bénéficiaire** - Premier transfert suspect
5. **Nouvel appareil** - Connexion depuis un device inconnu
6. **Changement de localisation** - Distance importante
7. **Prise de contrôle de compte** - Compte ancien compromis
8. **Micro-transactions** - Multiples petits montants
9. **Heure inhabituelle** - Pattern temporel anormal
10. **Vidage de solde** - Transfert de la majorité du solde

---

## 🤖 Modèles de Machine Learning

### Modèles testés :
- Logistic Regression (baseline)
- **Random Forest** (meilleur modèle)
- XGBoost
- Isolation Forest (détection non-supervisée)

### Métriques de performance (Random Forest) :

| Métrique | Score |
|----------|-------|
| Accuracy | 99.0% |
| Precision | 98.0% |
| Recall | 97.0% |
| F1-Score | 97.5% |
| ROC-AUC | 99.5% |

### Features importantes :
1. Montant de la transaction
2. Heure de la transaction
3. Nombre de transactions récentes
4. Nouveau bénéficiaire
5. Distance de localisation

---

## 🔧 API Endpoints

| Endpoint | Méthode | Description |
|----------|---------|-------------|
| `/` | GET | Santé de l'API |
| `/predict` | POST | Analyser une transaction |
| `/transactions` | GET | Liste des transactions |
| `/transactions/{id}` | GET | Détail d'une transaction |
| `/alerts` | GET | Alertes de fraude |
| `/users/risky` | GET | Comptes à risque |
| `/statistics` | GET | Statistiques globales |
| `/simulate-transaction` | POST | Générer une transaction |
| `/model-performance` | GET | Performance du modèle |

---

## 🎨 Interface Utilisateur

### Pages du Dashboard :

1. **Dashboard** - Vue d'ensemble avec KPIs
2. **Transactions** - Liste et détail des transactions
3. **Alertes** - Alertes de fraude classées par sévérité
4. **Comptes à Risque** - Utilisateurs suspects
5. **Monitoring Temps Réel** - Simulation live
6. **Performance Modèle** - Métriques de l'IA

### Code couleur :
- 🟢 **Vert** = Transaction normale (risque < 40%)
- 🟠 **Orange** = Transaction suspecte (40% ≤ risque < 70%)
- 🔴 **Rouge** = Fraude probable (risque ≥ 70%)

---

## 🧪 Tests

Pour exécuter les tests :

```bash
pytest tests/ -v
```

---

## 🐳 Déploiement Docker

### Build et lancement :

```bash
docker-compose up --build
```

### Arrêter :

```bash
docker-compose down
```

---

## 📝 Exemple d'utilisation

### Via l'interface web :

1. Ouvrez http://localhost:8501
2. Naviguez vers "Monitoring Temps Réel"
3. Cliquez sur "▶️ Démarrer"
4. Observez les transactions arriver en direct

### Via l'API :

```bash
# Analyser une transaction
curl -X POST "http://localhost:8000/predict" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "USR-12345",
    "receiver_id": "RCV-67890",
    "amount": 5000,
    "hour": 3,
    "balance_before": 6000,
    "account_age_days": 15,
    "num_transactions_last_10min": 12,
    "num_transactions_last_24h": 45,
    "avg_transaction_amount": 200,
    "is_new_receiver": 1,
    "is_new_device": 1,
    "distance_from_usual_location_km": 250,
    "location": "Goma",
    "device_id": "Samsung Galaxy S22",
    "transaction_type": "Transfert"
  }'
```

---

## ⚠️ Avertissements

### Usage Académique Uniquement

Ce projet est développé **exclusivement** pour :
- Démonstrations éducatives
- Hackathons étudiants
- Recherche académique

### Ne PAS utiliser pour :
- De vraies transactions bancaires
- De vraies données personnelles
- Des systèmes de production
- Des décisions financières réelles

### Limitations du Prototype :

- Données 100% synthétiques
- Modèle non optimisé pour la production
- Pas de authentification/sécurité avancée
- Base de données en mémoire (non persistante)
- Pas de logging audit trail

---

## 👥 Équipe

Projet développé par l'**Équipe FRAUDSHIELD AI** pour un hackathon étudiant.

---

## 📄 License

MIT License - Usage éducatif uniquement

---

## 🙏 Remerciements

- Bibliothèques utilisées : Scikit-learn, XGBoost, SHAP, FastAPI, Streamlit, Plotly
- Inspiration : Systèmes de détection de fraude financiers open-source

---

## 📞 Support

Pour toute question concernant ce prototype académique, veuillez contacter l'équipe de développement.

---

**© 2026 FRAUDSHIELD AI - Prototype Académique**
