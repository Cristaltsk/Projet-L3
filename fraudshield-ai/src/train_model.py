"""
FRAUDSHIELD AI - Pipeline d'Entraînement du Modèle de Détection de Fraude

Ce script entraîne et compare plusieurs modèles de Machine Learning pour
la détection de fraudes dans les transactions Mobile Money.

Modèles testés:
- Logistic Regression (baseline)
- Random Forest
- XGBoost
- Isolation Forest (détection d'anomalies)

Auteur: Équipe FRAUDSHIELD AI
Usage académique uniquement - Prototype de démonstration
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, IsolationForest
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, confusion_matrix, classification_report
)
import xgboost as xgb
import joblib
import matplotlib.pyplot as plt
import seaborn as sns
import warnings
import os

warnings.filterwarnings('ignore')

class FraudDetectionPipeline:
    """Pipeline complet pour la détection de fraude"""
    
    def __init__(self, data_path='data/processed/fraudshield_transactions.csv'):
        self.data_path = data_path
        self.df = None
        self.X_train = None
        self.X_test = None
        self.y_train = None
        self.y_test = None
        self.scaler = StandardScaler()
        self.label_encoders = {}
        self.models = {}
        self.best_model = None
        self.best_model_name = None
        self.feature_names = None
        
    def load_data(self):
        """Charge les données"""
        print("Chargement des données...")
        self.df = pd.read_csv(self.data_path)
        print(f"Dataset chargé: {len(self.df)} transactions")
        return self
    
    def preprocess_data(self):
        """Prétraitement des données"""
        print("\nPrétraitement des données...")
        
        # Sélection des features
        numeric_features = [
            'amount', 'hour', 'balance_before', 'balance_after',
            'account_age_days', 'num_transactions_last_10min',
            'num_transactions_last_24h', 'avg_transaction_amount',
            'is_new_receiver', 'is_new_device', 'distance_from_usual_location_km'
        ]
        
        categorical_features = ['location', 'device_id', 'transaction_type']
        
        # Encoder les variables catégorielles
        for col in categorical_features:
            le = LabelEncoder()
            self.df[col + '_encoded'] = le.fit_transform(self.df[col].astype(str))
            self.label_encoders[col] = le
        
        # Features finales
        feature_cols = numeric_features + [col + '_encoded' for col in categorical_features]
        
        self.feature_names = feature_cols
        
        X = self.df[feature_cols].copy()
        y = self.df['is_fraud'].copy()
        
        # Supprimer les valeurs NaN
        X = X.dropna()
        y = y.loc[X.index]
        
        # Split train/test
        self.X_train, self.X_test, self.y_train, self.y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
        
        # Scaling
        self.X_train_scaled = self.scaler.fit_transform(self.X_train)
        self.X_test_scaled = self.scaler.transform(self.X_test)
        
        print(f"Train: {len(self.X_train)} samples")
        print(f"Test: {len(self.X_test)} samples")
        print(f"Features: {len(self.feature_names)}")
        print(f"Distribution target (train): {self.y_train.value_counts().to_dict()}")
        
        return self
    
    def train_models(self):
        """Entraîne tous les modèles"""
        print("\n" + "="*60)
        print("ENTRAÎNEMENT DES MODÈLES")
        print("="*60)
        
        # 1. Logistic Regression
        print("\n[1/4] Logistic Regression...")
        lr = LogisticRegression(random_state=42, max_iter=1000, class_weight='balanced')
        lr.fit(self.X_train_scaled, self.y_train)
        self.models['Logistic Regression'] = lr
        
        # 2. Random Forest
        print("[2/4] Random Forest...")
        rf = RandomForestClassifier(
            n_estimators=100,
            max_depth=15,
            min_samples_split=5,
            min_samples_leaf=2,
            random_state=42,
            class_weight='balanced',
            n_jobs=-1
        )
        rf.fit(self.X_train_scaled, self.y_train)
        self.models['Random Forest'] = rf
        
        # 3. XGBoost
        print("[3/4] XGBoost...")
        xgb_model = xgb.XGBClassifier(
            n_estimators=100,
            max_depth=8,
            learning_rate=0.1,
            scale_pos_weight=len(self.y_train[self.y_train==0]) / len(self.y_train[self.y_train==1]),
            random_state=42,
            eval_metric='auc',
            use_label_encoder=False
        )
        xgb_model.fit(self.X_train_scaled, self.y_train)
        self.models['XGBoost'] = xgb_model
        
        # 4. Isolation Forest (non-supervisé)
        print("[4/4] Isolation Forest...")
        iso_forest = IsolationForest(
            n_estimators=100,
            contamination=0.03,
            random_state=42,
            n_jobs=-1
        )
        iso_forest.fit(self.X_train_scaled)
        self.models['Isolation Forest'] = iso_forest
        
        return self
    
    def evaluate_models(self):
        """Évalue tous les modèles"""
        print("\n" + "="*60)
        print("ÉVALUATION DES MODÈLES")
        print("="*60)
        
        results = []
        
        for name, model in self.models.items():
            print(f"\n{name}:")
            
            # Prédiction
            if name == 'Isolation Forest':
                y_pred = model.predict(self.X_test_scaled)
                y_pred = (y_pred == -1).astype(int)  # -1 = anomaly = fraud
                y_pred_proba = -model.score_samples(self.X_test_scaled)
                y_pred_proba = (y_pred_proba - y_pred_proba.min()) / (y_pred_proba.max() - y_pred_proba.min())
            else:
                y_pred = model.predict(self.X_test_scaled)
                y_pred_proba = model.predict_proba(self.X_test_scaled)[:, 1]
            
            # Métriques
            accuracy = accuracy_score(self.y_test, y_pred)
            precision = precision_score(self.y_test, y_pred)
            recall = recall_score(self.y_test, y_pred)
            f1 = f1_score(self.y_test, y_pred)
            roc_auc = roc_auc_score(self.y_test, y_pred_proba)
            
            print(f"  Accuracy:  {accuracy:.4f}")
            print(f"  Precision: {precision:.4f}")
            print(f"  Recall:    {recall:.4f}")
            print(f"  F1-Score:  {f1:.4f}")
            print(f"  ROC-AUC:   {roc_auc:.4f}")
            
            results.append({
                'model': name,
                'accuracy': accuracy,
                'precision': precision,
                'recall': recall,
                'f1_score': f1,
                'roc_auc': roc_auc
            })
        
        # Sélection du meilleur modèle (basé sur F1-Score et ROC-AUC)
        results_df = pd.DataFrame(results)
        results_df['combined_score'] = results_df['f1_score'] * 0.5 + results_df['roc_auc'] * 0.5
        best_idx = results_df['combined_score'].idxmax()
        
        self.best_model_name = results_df.loc[best_idx, 'model']
        self.best_model = self.models[self.best_model_name]
        
        print("\n" + "="*60)
        print(f"MEILLEUR MODÈLE: {self.best_model_name}")
        print("="*60)
        
        # Rapport de classification détaillé
        print("\nRapport de classification détaillé:")
        y_pred_best = self.best_model.predict(self.X_test_scaled)
        print(classification_report(self.y_test, y_pred_best, target_names=['Normal', 'Fraude']))
        
        # Matrice de confusion
        cm = confusion_matrix(self.y_test, y_pred_best)
        print(f"\nMatrice de confusion:\n{cm}")
        
        self.results_df = results_df
        return results_df
    
    def plot_results(self):
        """Visualise les résultats"""
        print("\nGénération des visualisations...")
        
        os.makedirs('models', exist_ok=True)
        
        # 1. Comparaison des modèles
        fig, axes = plt.subplots(1, 2, figsize=(14, 5))
        
        metrics = ['precision', 'recall', 'f1_score', 'roc_auc']
        colors = ['#2ecc71', '#3498db', '#e74c3c', '#9b59b6', '#f39c12']
        
        ax1 = axes[0]
        x = np.arange(len(self.results_df['model']))
        width = 0.2
        
        for i, metric in enumerate(metrics[:4]):
            ax1.bar(x + i*width, self.results_df[metric], width, 
                   label=metric.replace('_', '-').title(), color=colors[i])
        
        ax1.set_xlabel('Modèle')
        ax1.set_ylabel('Score')
        ax1.set_title('Comparaison des Modèles par Métrique')
        ax1.set_xticks(x + width * 1.5)
        ax1.set_xticklabels(self.results_df['model'], rotation=45, ha='right')
        ax1.legend()
        ax1.grid(axis='y', alpha=0.3)
        
        # 2. ROC-AUC pour le meilleur modèle
        ax2 = axes[1]
        
        if self.best_model_name != 'Isolation Forest':
            y_pred_proba = self.best_model.predict_proba(self.X_test_scaled)[:, 1]
        else:
            y_pred_proba = -self.best_model.score_samples(self.X_test_scaled)
            y_pred_proba = (y_pred_proba - y_pred_proba.min()) / (y_pred_proba.max() - y_pred_proba.min())
        
        from sklearn.metrics import roc_curve
        fpr, tpr, _ = roc_curve(self.y_test, y_pred_proba)
        
        ax2.plot(fpr, tpr, label=f'{self.best_model_name} (AUC = {roc_auc_score(self.y_test, y_pred_proba):.4f})', 
                color='#2ecc71', linewidth=2)
        ax2.plot([0, 1], [0, 1], 'k--', linewidth=1)
        ax2.set_xlabel('Taux de faux positifs')
        ax2.set_ylabel('Taux de vrais positifs')
        ax2.set_title('Courbe ROC - Meilleur Modèle')
        ax2.legend()
        ax2.grid(alpha=0.3)
        
        plt.tight_layout()
        plt.savefig('models/model_comparison.png', dpi=150, bbox_inches='tight')
        plt.close()
        
        # 3. Matrice de confusion
        fig, ax = plt.subplots(figsize=(8, 6))
        y_pred_best = self.best_model.predict(self.X_test_scaled)
        cm = confusion_matrix(self.y_test, y_pred_best)
        
        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', 
                   xticklabels=['Normal', 'Fraude'],
                   yticklabels=['Normal', 'Fraude'], ax=ax)
        ax.set_xlabel('Prédiction')
        ax.set_ylabel('Réel')
        ax.set_title(f'Matrice de Confusion - {self.best_model_name}')
        
        plt.tight_layout()
        plt.savefig('models/confusion_matrices.png', dpi=150, bbox_inches='tight')
        plt.close()
        
        print("Visualisations sauvegardées dans models/")
        
        return self
    
    def save_model(self):
        """Sauvegarde le modèle et les préprocesseurs"""
        print("\nSauvegarde du modèle...")
        
        os.makedirs('models', exist_ok=True)
        
        # Sauvegarder le meilleur modèle
        joblib.dump(self.best_model, 'models/fraud_model.pkl')
        joblib.dump(self.scaler, 'models/scaler.pkl')
        joblib.dump(self.label_encoders, 'models/label_encoders.pkl')
        joblib.dump(self.feature_names, 'models/feature_names.pkl')
        
        # Sauvegarder les résultats
        training_results = {
            'best_model_name': self.best_model_name,
            'results_df': self.results_df,
            'feature_names': self.feature_names
        }
        joblib.dump(training_results, 'models/training_results.pkl')
        
        print("Modèle sauvegardé: models/fraud_model.pkl")
        print("Scaler sauvegardé: models/scaler.pkl")
        print("Label encoders sauvegardés: models/label_encoders.pkl")
        print("Feature names sauvegardés: models/feature_names.pkl")
        print("Résultats sauvegardés: models/training_results.pkl")
        
        return self
    
    def run(self):
        """Exécute le pipeline complet"""
        print("="*60)
        print("FRAUDSHIELD AI - PIPELINE D'ENTRAÎNEMENT")
        print("="*60)
        
        self.load_data()
        self.preprocess_data()
        self.train_models()
        self.evaluate_models()
        self.plot_results()
        self.save_model()
        
        print("\n" + "="*60)
        print("PIPELINE TERMINÉ AVEC SUCCÈS!")
        print("="*60)
        
        return self


if __name__ == "__main__":
    pipeline = FraudDetectionPipeline()
    pipeline.run()
