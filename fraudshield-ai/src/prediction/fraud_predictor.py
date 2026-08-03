"""
FRAUDSHIELD AI - Système de Prédiction avec Explicabilité SHAP

Ce module fournit un système complet de prédiction de fraude avec
explication des décisions utilisant SHAP (SHapley Additive exPlanations).

Auteur: Équipe FRAUDSHIELD AI
Usage académique uniquement - Prototype de démonstration
"""

import pandas as pd
import numpy as np
import joblib
import shap
from datetime import datetime
import warnings

warnings.filterwarnings('ignore')


class FraudPredictor:
    """Système de prédiction de fraude avec explicabilité"""
    
    def __init__(self, model_path='models/fraud_model.pkl'):
        self.model = None
        self.scaler = None
        self.label_encoders = None
        self.feature_names = None
        self.explainer = None
        self.load_model(model_path)
        
    def load_model(self, model_path):
        """Charge le modèle et les préprocesseurs"""
        print("Chargement du modèle...")
        
        self.model = joblib.load(model_path)
        self.scaler = joblib.load('models/scaler.pkl')
        self.label_encoders = joblib.load('models/label_encoders.pkl')
        self.feature_names = joblib.load('models/feature_names.pkl')
        
        # Initialiser l'explainer SHAP
        self.explainer = shap.TreeExplainer(self.model)
        
        print("Modèle chargé avec succès!")
        print(f"Type de modèle: {type(self.model).__name__}")
        print(f"Nombre de features: {len(self.feature_names)}")
        
    def preprocess_transaction(self, transaction):
        """Prétraite une transaction pour la prédiction"""
        
        # Features numériques
        numeric_features = [
            'amount', 'hour', 'balance_before', 'balance_after',
            'account_age_days', 'num_transactions_last_10min',
            'num_transactions_last_24h', 'avg_transaction_amount',
            'is_new_receiver', 'is_new_device', 'distance_from_usual_location_km'
        ]
        
        # Copier la transaction
        tx = transaction.copy()
        
        # Encoder les variables catégorielles
        for col, encoder in self.label_encoders.items():
            if col in tx:
                try:
                    tx[col + '_encoded'] = encoder.transform([tx[col]])[0]
                except ValueError:
                    # Si valeur inconnue, utiliser la valeur par défaut (0)
                    tx[col + '_encoded'] = 0
        
        # Extraire les features dans le bon ordre
        X = np.array([[tx.get(f, 0) for f in self.feature_names]])
        
        # Scaling
        X_scaled = self.scaler.transform(X)
        
        return X_scaled
    
    def predict(self, transaction):
        """
        Prédit si une transaction est frauduleuse
        
        Retourne:
            dict: Résultat complet avec score, décision et explications
        """
        
        # Prétraitement
        X_scaled = self.preprocess_transaction(transaction)
        
        # Prédiction
        prediction = self.model.predict(X_scaled)[0]
        _proba = self.model.predict_proba(X_scaled)[0]
        
        # Score de risque (0-100)
        risk_score = int(_proba[1] * 100)
        
        # Classification
        if risk_score < 40:
            risk_level = "LOW"
            decision = "NORMALE"
            color = "green"
        elif risk_score < 70:
            risk_level = "MEDIUM"
            decision = "SUSPECTE"
            color = "orange"
        else:
            risk_level = "HIGH"
            decision = "FRAUDE PROBABLE"
            color = "red"
        
        # Explication SHAP
        shap_values = self.explainer.shap_values(X_scaled)
        
        # Pour Random Forest, shap_values est une liste [classe0, classe1]
        if isinstance(shap_values, list):
            shap_vals = shap_values[1][0]  # Classe fraude
        else:
            shap_vals = shap_values[0]
        
        # Créer l'explication
        explanations = self._explain_prediction(shap_vals, transaction)
        
        return {
            'transaction_id': transaction.get('transaction_id', 'UNKNOWN'),
            'prediction': int(prediction),
            'risk_score': risk_score,
            'risk_level': risk_level,
            'decision': decision,
            'color': color,
            'probability_normal': float(_proba[0]),
            'probability_fraud': float(_proba[1]),
            'explanations': explanations,
            'timestamp': datetime.now().isoformat()
        }
    
    def _explain_prediction(self, shap_values, transaction):
        """Génère les explications basées sur les valeurs SHAP"""
        
        explanations = {
            'positive_factors': [],  # Facteurs qui augmentent le risque
            'negative_factors': [],  # Facteurs qui diminuent le risque
            'top_features': []
        }
        
        # Mapping des features vers des descriptions lisibles
        feature_descriptions = {
            'amount': 'Montant de la transaction',
            'hour': 'Heure de la transaction',
            'balance_before': 'Solde avant transaction',
            'balance_after': 'Solde après transaction',
            'account_age_days': 'Âge du compte (jours)',
            'num_transactions_last_10min': 'Transactions (10 dernières min)',
            'num_transactions_last_24h': 'Transactions (24 dernières heures)',
            'avg_transaction_amount': 'Montant moyen historique',
            'is_new_receiver': 'Nouveau bénéficiaire',
            'is_new_device': 'Nouvel appareil',
            'distance_from_usual_location_km': 'Distance de la localisation habituelle',
            'location_encoded': 'Localisation',
            'device_id_encoded': 'Appareil',
            'transaction_type_encoded': 'Type de transaction'
        }
        
        # Trier les features par importance SHAP
        feature_importance = list(zip(self.feature_names, shap_values))
        feature_importance.sort(key=lambda x: abs(x[1]), reverse=True)
        
        # Top 5 features
        for feature, value in feature_importance[:5]:
            desc = feature_descriptions.get(feature, feature)
            
            if value > 0.01:
                explanations['positive_factors'].append({
                    'feature': desc,
                    'impact': float(value),
                    'description': self._get_impact_description(feature, value, transaction)
                })
            elif value < -0.01:
                explanations['negative_factors'].append({
                    'feature': desc,
                    'impact': float(value),
                    'description': self._get_impact_description(feature, value, transaction)
                })
            
            explanations['top_features'].append({
                'feature': desc,
                'shap_value': float(value)
            })
        
        return explanations
    
    def _get_impact_description(self, feature, value, transaction):
        """Génère une description textuelle de l'impact"""
        
        if feature == 'amount':
            amount = transaction.get('amount', 0)
            if amount > 5000:
                return f"Montant très élevé (${amount:.2f})"
            elif amount > 1000:
                return f"Montant élevé (${amount:.2f})"
                
        elif feature == 'hour':
            hour = transaction.get('hour', 12)
            if hour >= 2 and hour <= 5:
                return "Transaction nocturne suspecte (2h-5h)"
            elif hour >= 0 and hour <= 6:
                return "Transaction en heures inhabituelles"
                
        elif feature == 'num_transactions_last_10min':
            num = transaction.get('num_transactions_last_10min', 0)
            if num > 10:
                return f"Fréquence très élevée ({num} transactions en 10min)"
            elif num > 5:
                return f"Fréquence élevée ({num} transactions en 10min)"
                
        elif feature == 'num_transactions_last_24h':
            num = transaction.get('num_transactions_last_24h', 0)
            if num > 50:
                return f"Activité anormale ({num} transactions en 24h)"
                
        elif feature == 'is_new_receiver':
            if transaction.get('is_new_receiver', 0) == 1:
                return "Premier transfert à ce bénéficiaire"
                
        elif feature == 'is_new_device':
            if transaction.get('is_new_device', 0) == 1:
                return "Connexion depuis un nouvel appareil"
                
        elif feature == 'distance_from_usual_location_km':
            dist = transaction.get('distance_from_usual_location_km', 0)
            if dist > 100:
                return f"Localisation inhabituelle ({dist:.0f} km)"
                
        elif feature == 'account_age_days':
            age = transaction.get('account_age_days', 365)
            if age < 30:
                return "Compte récemment créé"
        
        # Description générique basée sur la valeur SHAP
        if value > 0.1:
            return "Impact majeur sur le risque"
        elif value > 0.05:
            return "Impact significatif"
        elif value > 0.01:
            return "Légère augmentation du risque"
        elif value < -0.1:
            return "Réduction majeure du risque"
        elif value < -0.05:
            return "Réduction significative du risque"
        else:
            return "Légère réduction du risque"
    
    def get_shap_summary_plot_data(self, transactions_df, limit=100):
        """
        Génère les données pour un graphique SHAP summary
        
        Args:
            transactions_df: DataFrame de transactions
            limit: Nombre maximum de transactions à analyser
            
        Returns:
            dict: Données pour visualisation
        """
        
        # Limiter le nombre de transactions pour la performance
        df_sample = transactions_df.sample(min(limit, len(transactions_df)))
        
        # Prétraitement
        X_samples = []
        for _, row in df_sample.iterrows():
            X_scaled = self.preprocess_transaction(row.to_dict())
            X_samples.append(X_scaled[0])
        
        X_array = np.array(X_samples)
        
        # Calcul SHAP
        shap_values = self.explainer.shap_values(X_array)
        
        if isinstance(shap_values, list):
            shap_vals = shap_values[1]  # Classe fraude
        else:
            shap_vals = shap_values
        
        # Données pour visualisation
        shap_data = {
            'feature_names': self.feature_names,
            'shap_values': shap_vals.tolist(),
            'feature_values': X_array.tolist()
        }
        
        return shap_data


def detect_anomalies(transaction, threshold=0.5):
    """
    Détecte les anomalies dans une transaction
    
    Retourne une liste d'anomalies détectées
    """
    
    anomalies = []
    
    # Montant anormalement élevé
    if transaction.get('amount', 0) > 5000:
        anomalies.append({
            'type': 'HIGH_AMOUNT',
            'severity': 'HIGH' if transaction['amount'] > 10000 else 'MEDIUM',
            'message': f"Montant très élevé: ${transaction['amount']:.2f}"
        })
    
    # Transaction nocturne
    hour = transaction.get('hour', 12)
    if hour >= 2 and hour <= 5:
        anomalies.append({
            'type': 'NIGHT_TRANSACTION',
            'severity': 'MEDIUM',
            'message': f"Transaction effectuée à {hour}:00 (heures inhabituelles)"
        })
    
    # Fréquence élevée
    num_10min = transaction.get('num_transactions_last_10min', 0)
    if num_10min > 10:
        anomalies.append({
            'type': 'RAPID_SUCCESSION',
            'severity': 'HIGH',
            'message': f"{num_10min} transactions en 10 minutes"
        })
    elif num_10min > 5:
        anomalies.append({
            'type': 'HIGH_FREQUENCY',
            'severity': 'MEDIUM',
            'message': f"{num_10min} transactions en 10 minutes"
        })
    
    # Nouveau bénéficiaire
    if transaction.get('is_new_receiver', 0) == 1:
        anomalies.append({
            'type': 'NEW_BENEFICIARY',
            'severity': 'LOW',
            'message': "Premier transfert à ce bénéficiaire"
        })
    
    # Nouvel appareil
    if transaction.get('is_new_device', 0) == 1:
        anomalies.append({
            'type': 'NEW_DEVICE',
            'severity': 'MEDIUM',
            'message': "Connexion depuis un nouvel appareil"
        })
    
    # Distance inhabituelle
    distance = transaction.get('distance_from_usual_location_km', 0)
    if distance > 200:
        anomalies.append({
            'type': 'LOCATION_CHANGE',
            'severity': 'HIGH',
            'message': f"Transaction à {distance:.0f} km de la localisation habituelle"
        })
    
    # Compte récent
    account_age = transaction.get('account_age_days', 365)
    if account_age < 30:
        anomalies.append({
            'type': 'NEW_ACCOUNT',
            'severity': 'MEDIUM',
            'message': f"Compte créé il y a {account_age} jours"
        })
    
    # Vidage de solde
    balance_before = transaction.get('balance_before', 0)
    balance_after = transaction.get('balance_after', 0)
    amount = transaction.get('amount', 0)
    
    if balance_before > 1000 and balance_after < balance_before * 0.1:
        anomalies.append({
            'type': 'BALANCE_DRAIN',
            'severity': 'HIGH',
            'message': f"Solde réduit de {((balance_before - balance_after) / balance_before * 100):.0f}%"
        })
    
    return anomalies


if __name__ == "__main__":
    # Test du système de prédiction
    print("="*60)
    print("TEST DU SYSTÈME DE PRÉDICTION FRAUDSHIELD AI")
    print("="*60)
    
    predictor = FraudPredictor()
    
    # Transaction normale
    normal_tx = {
        'transaction_id': 'TX-TEST-001',
        'user_id': 'USR-12345',
        'receiver_id': 'RCV-67890',
        'amount': 150.00,
        'hour': 14,
        'balance_before': 2000.00,
        'balance_after': 1850.00,
        'account_age_days': 365,
        'num_transactions_last_10min': 1,
        'num_transactions_last_24h': 5,
        'avg_transaction_amount': 120.00,
        'is_new_receiver': 0,
        'is_new_device': 0,
        'distance_from_usual_location_km': 5.0,
        'location': 'Kinshasa',
        'device_id': 'iPhone 13',
        'transaction_type': 'Transfert'
    }
    
    print("\n--- Transaction Normale ---")
    result = predictor.predict(normal_tx)
    print(f"Score de risque: {result['risk_score']}%")
    print(f"Décision: {result['decision']}")
    print(f"Niveau: {result['risk_level']}")
    
    if result['explanations']['positive_factors']:
        print("\nFacteurs augmentant le risque:")
        for factor in result['explanations']['positive_factors'][:3]:
            print(f"  + {factor['feature']}: {factor['description']}")
    
    # Transaction frauduleuse
    fraud_tx = {
        'transaction_id': 'TX-TEST-002',
        'user_id': 'USR-54321',
        'receiver_id': 'RCV-98765',
        'amount': 15000.00,
        'hour': 3,
        'balance_before': 16000.00,
        'balance_after': 1000.00,
        'account_age_days': 15,
        'num_transactions_last_10min': 12,
        'num_transactions_last_24h': 45,
        'avg_transaction_amount': 200.00,
        'is_new_receiver': 1,
        'is_new_device': 1,
        'distance_from_usual_location_km': 250.0,
        'location': 'Goma',
        'device_id': 'Samsung Galaxy S22',
        'transaction_type': 'Transfert'
    }
    
    print("\n--- Transaction Frauduleuse ---")
    result = predictor.predict(fraud_tx)
    print(f"Score de risque: {result['risk_score']}%")
    print(f"Décision: {result['decision']}")
    print(f"Niveau: {result['risk_level']}")
    
    if result['explanations']['positive_factors']:
        print("\nFacteurs augmentant le risque:")
        for factor in result['explanations']['positive_factors'][:5]:
            print(f"  + {factor['feature']}: {factor['description']}")
    
    # Détection d'anomalies
    print("\n--- Détection d'Anomalies ---")
    anomalies = detect_anomalies(fraud_tx)
    for anomaly in anomalies:
        print(f"[{anomaly['severity']}] {anomaly['type']}: {anomaly['message']}")
    
    print("\n" + "="*60)
    print("TEST TERMINÉ!")
    print("="*60)
