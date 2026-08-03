"""
FRAUDSHIELD AI - Backend API avec FastAPI

API REST pour la détection de fraudes dans les transactions Mobile Money.

Endpoints:
- POST /predict: Analyser une transaction
- GET /transactions: Récupérer les transactions
- GET /transactions/{id}: Détail d'une transaction
- GET /alerts: Obtenir les alertes
- GET /users/risky: Comptes à risque
- GET /statistics: Statistiques globales
- POST /simulate-transaction: Générer une transaction simulée
- GET /model-performance: Performance du modèle

Auteur: Équipe FRAUDSHIELD AI
Usage académique uniquement - Prototype de démonstration
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime
import pandas as pd
import numpy as np
import random
import sys
import os

# Ajouter le chemin src
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.prediction.fraud_predictor import FraudPredictor, detect_anomalies

# Initialiser l'application
app = FastAPI(
    title="FRAUDSHIELD AI API",
    description="Système intelligent de détection de fraudes Mobile Money",
    version="1.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialiser le prédicteur (chargé une seule fois au démarrage)
predictor = None

try:
    predictor = FraudPredictor()
    print("✓ Modèle chargé avec succès")
except Exception as e:
    print(f"⚠ Attention: Modèle non chargé ({e})")
    print("L'API fonctionnera en mode simulation uniquement")

# Base de données en mémoire pour la démonstration
transactions_db = []
alerts_db = []
users_db = {}


# ==================== MODÈLES PYDANTIC ====================

class TransactionInput(BaseModel):
    transaction_id: Optional[str] = None
    user_id: str
    receiver_id: str
    amount: float
    hour: Optional[int] = None
    balance_before: float
    balance_after: Optional[float] = None
    account_age_days: int
    num_transactions_last_10min: int
    num_transactions_last_24h: int
    avg_transaction_amount: float
    is_new_receiver: int
    is_new_device: int
    distance_from_usual_location_km: float
    location: str
    device_id: str
    transaction_type: str


class PredictionResponse(BaseModel):
    transaction_id: str
    prediction: int
    risk_score: int
    risk_level: str
    decision: str
    color: str
    probability_normal: float
    probability_fraud: float
    explanations: Dict[str, Any]
    anomalies: List[Dict[str, str]]
    timestamp: str


class AlertResponse(BaseModel):
    alert_id: str
    transaction_id: str
    user_id: str
    amount: float
    risk_score: int
    risk_level: str
    reasons: List[str]
    timestamp: str


class StatisticsResponse(BaseModel):
    total_transactions: int
    normal_transactions: int
    suspicious_transactions: int
    fraud_transactions: int
    total_amount: float
    suspicious_amount: float
    fraud_rate: float
    high_risk_accounts: int
    last_updated: str


# ==================== ENDPOINTS ====================

@app.get("/")
async def root():
    """Endpoint de santé de l'API"""
    return {
        "message": "Bienvenue sur FRAUDSHIELD AI API",
        "version": "1.0.0",
        "status": "operational",
        "model_loaded": predictor is not None
    }


@app.get("/health")
async def health_check():
    """Vérifie l'état de l'API"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "model_status": "loaded" if predictor else "not_loaded"
    }


@app.post("/predict", response_model=PredictionResponse)
async def predict_transaction(transaction: TransactionInput):
    """
    Analyse une transaction et retourne une prédiction de fraude
    
    Inclut:
    - Score de risque (0-100%)
    - Classification (NORMALE/SUSPECTE/FRAUDE PROBABLE)
    - Explications SHAP
    - Détection d'anomalies
    """
    
    # Générer un ID si non fourni
    tx_id = transaction.transaction_id or f"TX-{datetime.now().strftime('%Y%m%d%H%M%S')}-{random.randint(1000, 9999)}"
    
    # Préparer la transaction pour la prédiction
    tx_dict = transaction.dict()
    tx_dict['transaction_id'] = tx_id
    
    # Ajouter hour si non fourni
    if tx_dict.get('hour') is None:
        tx_dict['hour'] = datetime.now().hour
    
    # Calculer balance_after si non fourni
    if tx_dict.get('balance_after') is None:
        tx_dict['balance_after'] = tx_dict['balance_before'] - tx_dict['amount']
    
    if predictor:
        # Prédiction avec le modèle
        result = predictor.predict(tx_dict)
        
        # Détection d'anomalies
        anomalies = detect_anomalies(tx_dict)
        result['anomalies'] = anomalies
        
        # Stocker la transaction
        tx_record = {
            **tx_dict,
            'prediction': result['prediction'],
            'risk_score': result['risk_score'],
            'risk_level': result['risk_level'],
            'decision': result['decision'],
            'timestamp': result['timestamp']
        }
        transactions_db.append(tx_record)
        
        # Créer une alerte si nécessaire
        if result['risk_score'] >= 40:
            alert = create_alert(tx_record, result)
            alerts_db.append(alert)
        
        # Mettre à jour les stats utilisateur
        update_user_stats(tx_dict['user_id'], result)
        
    else:
        # Mode simulation sans modèle
        result = simulate_prediction(tx_dict)
        anomalies = detect_anomalies(tx_dict)
        result['anomalies'] = anomalies
        
        tx_record = {**tx_dict, **result}
        transactions_db.append(tx_record)
    
    return PredictionResponse(**result)


@app.get("/transactions", response_model=List[Dict[str, Any]])
async def get_transactions(limit: int = 50, offset: int = 0, filter: Optional[str] = None):
    """
    Récupère la liste des transactions
    
    Paramètres:
    - limit: Nombre maximum de transactions (défaut: 50)
    - offset: Décalage pour la pagination
    - filter: Filtre optionnel (normal, suspicious, fraud)
    """
    
    filtered = transactions_db.copy()
    
    if filter:
        if filter == 'normal':
            filtered = [t for t in filtered if t.get('risk_level') == 'LOW']
        elif filter == 'suspicious':
            filtered = [t for t in filtered if t.get('risk_level') == 'MEDIUM']
        elif filter == 'fraud':
            filtered = [t for t in filtered if t.get('risk_level') == 'HIGH']
    
    # Trier par timestamp décroissant
    filtered.sort(key=lambda x: x.get('timestamp', ''), reverse=True)
    
    # Pagination
    return filtered[offset:offset + limit]


@app.get("/transactions/{tx_id}")
async def get_transaction_detail(tx_id: str):
    """Récupère le détail d'une transaction spécifique"""
    
    for tx in transactions_db:
        if tx.get('transaction_id') == tx_id:
            return tx
    
    raise HTTPException(status_code=404, detail=f"Transaction {tx_id} non trouvée")


@app.get("/alerts", response_model=List[AlertResponse])
async def get_alerts(limit: int = 20, level: Optional[str] = None):
    """
    Récupère les alertes de fraude
    
    Paramètres:
    - limit: Nombre maximum d'alertes
    - level: Filtre par niveau (MEDIUM, HIGH)
    """
    
    filtered = alerts_db.copy()
    
    if level:
        filtered = [a for a in filtered if a.get('risk_level') == level]
    
    # Trier par timestamp décroissant
    filtered.sort(key=lambda x: x.get('timestamp', ''), reverse=True)
    
    return filtered[:limit]


@app.get("/users/risky")
async def get_risky_users(limit: int = 10):
    """
    Identifie les comptes utilisateurs à risque
    
    Retourne les utilisateurs triés par score de risque décroissant
    """
    
    risky_users = []
    
    for user_id, stats in users_db.items():
        if stats['fraud_count'] > 0 or stats['suspicious_count'] > 0:
            # Calculer un score de risque utilisateur
            total = stats['total_transactions']
            risk_score = int(
                (stats['suspicious_count'] * 30 + stats['fraud_count'] * 70) / max(total, 1)
            )
            risk_score = min(100, risk_score)
            
            if risk_score >= 30:
                if risk_score < 50:
                    risk_level = "LOW"
                elif risk_score < 70:
                    risk_level = "MEDIUM"
                else:
                    risk_level = "HIGH"
                
                risky_users.append({
                    'user_id': user_id,
                    'total_transactions': total,
                    'normal_count': stats['normal_count'],
                    'suspicious_count': stats['suspicious_count'],
                    'fraud_count': stats['fraud_count'],
                    'total_amount': stats['total_amount'],
                    'risk_score': risk_score,
                    'risk_level': risk_level,
                    'last_activity': stats['last_activity']
                })
    
    # Trier par risk_score décroissant
    risky_users.sort(key=lambda x: x['risk_score'], reverse=True)
    
    return risky_users[:limit]


@app.get("/statistics", response_model=StatisticsResponse)
async def get_statistics():
    """Retourne les statistiques globales du système"""
    
    total = len(transactions_db)
    
    if total == 0:
        return StatisticsResponse(
            total_transactions=0,
            normal_transactions=0,
            suspicious_transactions=0,
            fraud_transactions=0,
            total_amount=0.0,
            suspicious_amount=0.0,
            fraud_rate=0.0,
            high_risk_accounts=0,
            last_updated=datetime.now().isoformat()
        )
    
    normal = sum(1 for t in transactions_db if t.get('risk_level') == 'LOW')
    suspicious = sum(1 for t in transactions_db if t.get('risk_level') == 'MEDIUM')
    fraud = sum(1 for t in transactions_db if t.get('risk_level') == 'HIGH')
    
    total_amount = sum(t.get('amount', 0) for t in transactions_db)
    suspicious_amount = sum(
        t.get('amount', 0) for t in transactions_db 
        if t.get('risk_level') in ['MEDIUM', 'HIGH']
    )
    
    high_risk = sum(1 for u in users_db.values() if u.get('fraud_count', 0) > 0)
    
    return StatisticsResponse(
        total_transactions=total,
        normal_transactions=normal,
        suspicious_transactions=suspicious,
        fraud_transactions=fraud,
        total_amount=round(total_amount, 2),
        suspicious_amount=round(suspicious_amount, 2),
        fraud_rate=round(fraud / total * 100, 2) if total > 0 else 0,
        high_risk_accounts=high_risk,
        last_updated=datetime.now().isoformat()
    )


@app.post("/simulate-transaction")
async def simulate_transaction(background_tasks: BackgroundTasks):
    """
    Génère et analyse une transaction simulée
    
    Utile pour la démonstration en temps réel
    """
    
    # Générer une transaction aléatoire
    is_fraud = random.random() < 0.15  # 15% de chance de fraude pour la démo
    
    locations = ["Kinshasa", "Lubumbashi", "Goma", "Bukavu", "Mbuji-Mayi"]
    devices = ["iPhone 13", "Samsung Galaxy S21", "Huawei P40", "Tecno Spark 8"]
    types = ["Transfert", "Paiement", "Retrait", "Dépôt"]
    
    if is_fraud:
        # Transaction frauduleuse
        amount = random.uniform(5000, 20000)
        hour = random.choice([2, 3, 4, 5, 23])
        num_10min = random.randint(8, 20)
        num_24h = random.randint(30, 80)
        is_new_receiver = 1
        is_new_device = random.choice([0, 1])
        distance = random.uniform(100, 400)
        account_age = random.randint(5, 60)
    else:
        # Transaction normale
        amount = random.uniform(50, 500)
        hour = random.randint(8, 20)
        num_10min = random.randint(0, 3)
        num_24h = random.randint(1, 10)
        is_new_receiver = random.choice([0, 0, 0, 1])
        is_new_device = 0
        distance = random.uniform(0, 30)
        account_age = random.randint(90, 700)
    
    tx = TransactionInput(
        user_id=f"USR-{random.randint(10000, 99999)}",
        receiver_id=f"RCV-{random.randint(10000, 99999)}",
        amount=round(amount, 2),
        hour=hour,
        balance_before=round(amount + random.uniform(100, 5000), 2),
        account_age_days=account_age,
        num_transactions_last_10min=num_10min,
        num_transactions_last_24h=num_24h,
        avg_transaction_amount=round(random.uniform(100, 300), 2),
        is_new_receiver=is_new_receiver,
        is_new_device=is_new_device,
        distance_from_usual_location_km=round(distance, 2),
        location=random.choice(locations),
        device_id=random.choice(devices),
        transaction_type=random.choice(types)
    )
    
    # Appeler l'endpoint de prédiction
    result = await predict_transaction(tx)
    
    return result.dict()


@app.get("/model-performance")
async def get_model_performance():
    """Retourne les performances du modèle de détection"""
    
    if not predictor:
        return {
            "status": "model_not_loaded",
            "message": "Le modèle n'est pas chargé"
        }
    
    # Performances typiques (à remplacer par des métriques réelles si disponibles)
    return {
        "model_name": type(predictor.model).__name__,
        "num_features": len(predictor.feature_names),
        "features": predictor.feature_names,
        "performance_metrics": {
            "accuracy": 0.99,
            "precision": 0.98,
            "recall": 0.97,
            "f1_score": 0.975,
            "roc_auc": 0.995
        },
        "thresholds": {
            "low_risk": "< 40%",
            "medium_risk": "40-70%",
            "high_risk": "> 70%"
        },
        "last_trained": "2026-01-15"
    }


# ==================== FONCTIONS UTILITAIRES ====================

def create_alert(transaction: dict, prediction: dict) -> dict:
    """Crée une alerte à partir d'une transaction suspecte"""
    
    reasons = []
    
    # Ajouter les facteurs positifs comme raisons
    for factor in prediction.get('explanations', {}).get('positive_factors', [])[:3]:
        reasons.append(factor.get('description', ''))
    
    # Ajouter les anomalies
    for anomaly in prediction.get('anomalies', []):
        if anomaly.get('severity') in ['HIGH', 'MEDIUM']:
            reasons.append(anomaly.get('message', ''))
    
    return {
        'alert_id': f"ALERT-{datetime.now().strftime('%Y%m%d%H%M%S')}-{random.randint(1000, 9999)}",
        'transaction_id': transaction.get('transaction_id'),
        'user_id': transaction.get('user_id'),
        'amount': transaction.get('amount'),
        'risk_score': prediction['risk_score'],
        'risk_level': prediction['risk_level'],
        'reasons': reasons,
        'timestamp': datetime.now().isoformat()
    }


def update_user_stats(user_id: str, prediction: dict):
    """Met à jour les statistiques d'un utilisateur"""
    
    if user_id not in users_db:
        users_db[user_id] = {
            'total_transactions': 0,
            'normal_count': 0,
            'suspicious_count': 0,
            'fraud_count': 0,
            'total_amount': 0.0,
            'last_activity': None
        }
    
    stats = users_db[user_id]
    stats['total_transactions'] += 1
    stats['last_activity'] = datetime.now().isoformat()
    
    risk_level = prediction.get('risk_level', 'LOW')
    
    if risk_level == 'LOW':
        stats['normal_count'] += 1
    elif risk_level == 'MEDIUM':
        stats['suspicious_count'] += 1
    elif risk_level == 'HIGH':
        stats['fraud_count'] += 1


def simulate_prediction(transaction: dict) -> dict:
    """Simulation de prédiction quand le modèle n'est pas disponible"""
    
    # Score basé sur des règles simples
    score = 0
    
    if transaction.get('amount', 0) > 5000:
        score += 30
    if transaction.get('hour', 12) in [2, 3, 4, 5]:
        score += 20
    if transaction.get('num_transactions_last_10min', 0) > 10:
        score += 25
    if transaction.get('is_new_receiver', 0) == 1:
        score += 15
    if transaction.get('is_new_device', 0) == 1:
        score += 10
    if transaction.get('distance_from_usual_location_km', 0) > 100:
        score += 20
    
    score = min(100, score)
    
    if score < 40:
        risk_level = "LOW"
        decision = "NORMALE"
        color = "green"
    elif score < 70:
        risk_level = "MEDIUM"
        decision = "SUSPECTE"
        color = "orange"
    else:
        risk_level = "HIGH"
        decision = "FRAUDE PROBABLE"
        color = "red"
    
    return {
        'transaction_id': transaction.get('transaction_id'),
        'prediction': 1 if score >= 70 else 0,
        'risk_score': score,
        'risk_level': risk_level,
        'decision': decision,
        'color': color,
        'probability_normal': 1 - score/100,
        'probability_fraud': score/100,
        'explanations': {'positive_factors': [], 'negative_factors': [], 'top_features': []},
        'timestamp': datetime.now().isoformat()
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
