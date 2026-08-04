"""
FRAUDSHIELD AI - Pipeline d'Entraînement du Modèle de Détection de Fraude
==========================================================================

Ce script entraîne et compare plusieurs modèles de Machine Learning pour la 
détection de fraudes dans les transactions Mobile Money.

Modèles testés:
- Logistic Regression (baseline)
- Random Forest
- XGBoost

IMPORTANT: Prototype académique - Données synthétiques

Auteur: Équipe Data Science FraudShield
Date: 2024
"""

import pandas as pd
import numpy as np
import joblib
import warnings
warnings.filterwarnings('ignore')

# Machine Learning
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    classification_report, 
    confusion_matrix, 
    roc_auc_score, 
    precision_recall_curve,
    f1_score
)

# XGBoost
import xgboost as xgb

# Visualisation
import matplotlib.pyplot as plt
import seaborn as sns

# Configuration
np.random.seed(42)


class FraudDetectionPipeline:
    """Pipeline complet pour l'entraînement du modèle de détection de fraude."""
    
    def __init__(self, data_path='../data/raw/fraud_transactions_synthetic.csv'):
        """Initialise le pipeline."""
        self.data_path = data_path
        self.df = None
        self.X = None
        self.y = None
        self.X_train = None
        self.X_test = None
        self.y_train = None
        self.y_test = None
        self.scaler = StandardScaler()
        self.label_encoders = {}
        self.models = {}
        self.results = {}
        
    def load_data(self):
        """Charge les données depuis le CSV."""
        print("=" * 70)
        print("📥 CHARGEMENT DES DONNÉES")
        print("=" * 70)
        
        self.df = pd.read_csv(self.data_path)
        print(f"✅ Dataset chargé: {self.df.shape[0]} transactions, {self.df.shape[1]} features")
        print(f"   Taux de fraude: {(self.df['is_fraud'].mean() * 100):.2f}%")
        
        return self
    
    def preprocess_data(self):
        """Prétraite les données pour l'entraînement."""
        print("\n" + "=" * 70)
        print("🔧 PRÉTRAITEMENT DES DONNÉES")
        print("=" * 70)
        
        # Features à utiliser
        numeric_features = [
            'amount', 'hour', 'day_of_week', 'balance_before', 'balance_after',
            'account_age', 'number_transactions_last_10min', 
            'number_transactions_last_24h', 'average_transaction_amount',
            'is_new_receiver', 'is_new_device', 'distance_from_usual_location'
        ]
        
        categorical_features = ['location', 'device_id', 'transaction_type']
        
        # Encodage des variables catégorielles
        df_encoded = self.df.copy()
        
        for col in categorical_features:
            if col in df_encoded.columns:
                le = LabelEncoder()
                df_encoded[col] = le.fit_transform(df_encoded[col].astype(str))
                self.label_encoders[col] = le
                print(f"   ✅ Encodé: {col} ({len(le.classes_)} catégories)")
        
        # Sélection des features
        feature_cols = numeric_features + categorical_features
        self.X = df_encoded[feature_cols]
        self.y = df_encoded['is_fraud']
        
        print(f"\n   Features utilisées: {len(feature_cols)}")
        print(f"   Shape X: {self.X.shape}")
        print(f"   Shape y: {self.y.shape}")
        
        return self
    
    def split_data(self, test_size=0.2):
        """Sépare les données en train/test."""
        print("\n" + "=" * 70)
        print("✂️ SÉPARATION TRAIN/TEST")
        print("=" * 70)
        
        self.X_train, self.X_test, self.y_train, self.y_test = train_test_split(
            self.X, 
            self.y, 
            test_size=test_size, 
            random_state=42, 
            stratify=self.y  # Garde la même proportion de fraudes
        )
        
        print(f"   Train: {self.X_train.shape[0]} samples ({(len(self.X_train)/len(self.X)*100):.1f}%)")
        print(f"   Test: {self.X_test.shape[0]} samples ({(len(self.X_test)/len(self.X)*100):.1f}%)")
        print(f"   Taux de fraude train: {(self.y_train.mean() * 100):.2f}%")
        print(f"   Taux de fraude test: {(self.y_test.mean() * 100):.2f}%")
        
        # Scaling des features numériques
        numeric_cols = [
            'amount', 'hour', 'day_of_week', 'balance_before', 'balance_after',
            'account_age', 'number_transactions_last_10min', 
            'number_transactions_last_24h', 'average_transaction_amount',
            'distance_from_usual_location'
        ]
        
        self.X_train_scaled = self.X_train.copy()
        self.X_test_scaled = self.X_test.copy()
        
        self.X_train_scaled[numeric_cols] = self.scaler.fit_transform(self.X_train[numeric_cols])
        self.X_test_scaled[numeric_cols] = self.scaler.transform(self.X_test[numeric_cols])
        
        print("   ✅ Scaling appliqué aux features numériques")
        
        return self
    
    def train_logistic_regression(self):
        """Entraîne une régression logistique comme baseline."""
        print("\n" + "=" * 70)
        print("📊 ENTRAÎNEMENT: LOGISTIC REGRESSION (Baseline)")
        print("=" * 70)
        
        model = LogisticRegression(
            class_weight='balanced',  # Gère le déséquilibre
            max_iter=1000,
            random_state=42,
            n_jobs=-1
        )
        
        model.fit(self.X_train_scaled, self.y_train)
        
        # Prédictions
        y_pred = model.predict(self.X_test_scaled)
        y_pred_proba = model.predict_proba(self.X_test_scaled)[:, 1]
        
        # Métriques
        results = self._evaluate_model(model, y_pred, y_pred_proba, "Logistic Regression")
        
        self.models['logistic_regression'] = model
        self.results['logistic_regression'] = results
        
        return self
    
    def train_random_forest(self, n_estimators=100):
        """Entraîne un Random Forest."""
        print("\n" + "=" * 70)
        print("🌲 ENTRAÎNEMENT: RANDOM FOREST")
        print("=" * 70)
        
        model = RandomForestClassifier(
            n_estimators=n_estimators,
            class_weight='balanced_subsample',  # Gère le déséquilibre
            max_depth=15,
            min_samples_split=5,
            min_samples_leaf=2,
            random_state=42,
            n_jobs=-1
        )
        
        model.fit(self.X_train_scaled, self.y_train)
        
        # Prédictions
        y_pred = model.predict(self.X_test_scaled)
        y_pred_proba = model.predict_proba(self.X_test_scaled)[:, 1]
        
        # Métriques
        results = self._evaluate_model(model, y_pred, y_pred_proba, "Random Forest")
        
        self.models['random_forest'] = model
        self.results['random_forest'] = results
        
        return self
    
    def train_xgboost(self, n_estimators=200):
        """Entraîne un modèle XGBoost."""
        print("\n" + "=" * 70)
        print("🚀 ENTRAÎNEMENT: XGBOOST")
        print("=" * 70)
        
        # Calcul du scale_pos_weight pour gérer le déséquilibre
        neg_count = (self.y_train == 0).sum()
        pos_count = (self.y_train == 1).sum()
        scale_pos_weight = neg_count / pos_count
        
        print(f"   Scale pos weight: {scale_pos_weight:.2f}")
        
        model = xgb.XGBClassifier(
            n_estimators=n_estimators,
            max_depth=6,
            learning_rate=0.1,
            scale_pos_weight=scale_pos_weight,  # Gère le déséquilibre
            subsample=0.8,
            colsample_bytree=0.8,
            random_state=42,
            n_jobs=-1,
            eval_metric='auc'
        )
        
        model.fit(self.X_train_scaled, self.y_train)
        
        # Prédictions
        y_pred = model.predict(self.X_test_scaled)
        y_pred_proba = model.predict_proba(self.X_test_scaled)[:, 1]
        
        # Métriques
        results = self._evaluate_model(model, y_pred, y_pred_proba, "XGBoost")
        
        self.models['xgboost'] = model
        self.results['xgboost'] = results
        
        return self
    
    def _evaluate_model(self, model, y_pred, y_pred_proba, model_name):
        """Évalue un modèle et retourne les métriques."""
        # Matrice de confusion
        cm = confusion_matrix(self.y_test, y_pred)
        
        # Classification report
        report = classification_report(self.y_test, y_pred, output_dict=True)
        
        # ROC-AUC
        roc_auc = roc_auc_score(self.y_test, y_pred_proba)
        
        # F1-Score
        f1 = f1_score(self.y_test, y_pred)
        
        # Precision-Recall
        precision, recall, thresholds = precision_recall_curve(self.y_test, y_pred_proba)
        
        results = {
            'model': model,
            'model_name': model_name,
            'confusion_matrix': cm,
            'roc_auc': roc_auc,
            'f1_score': f1,
            'precision': report['1']['precision'],
            'recall': report['1']['recall'],
            'f1_macro': report['macro avg']['f1-score'],
            'accuracy': report['accuracy'],
            'y_pred': y_pred,
            'y_pred_proba': y_pred_proba
        }
        
        print(f"\n   📈 ROC-AUC: {roc_auc:.4f}")
        print(f"   🎯 Precision: {results['precision']:.4f}")
        print(f"   🎯 Recall: {results['recall']:.4f}")
        print(f"   🏆 F1-Score: {f1:.4f}")
        print(f"   ✅ Accuracy: {results['accuracy']:.4f}")
        
        print(f"\n   Matrice de confusion:")
        print(f"   {cm}")
        
        return results
    
    def compare_models(self):
        """Compare tous les modèles entraînés."""
        print("\n" + "=" * 70)
        print("🏆 COMPARAISON DES MODÈLES")
        print("=" * 70)
        
        comparison_df = pd.DataFrame({
            'Modèle': [r['model_name'] for r in self.results.values()],
            'ROC-AUC': [r['roc_auc'] for r in self.results.values()],
            'Precision': [r['precision'] for r in self.results.values()],
            'Recall': [r['recall'] for r in self.results.values()],
            'F1-Score': [r['f1_score'] for r in self.results.values()],
            'Accuracy': [r['accuracy'] for r in self.results.values()]
        })
        
        comparison_df = comparison_df.sort_values('F1-Score', ascending=False)
        
        print(comparison_df.to_string(index=False))
        
        # Visualisation
        fig, axes = plt.subplots(1, 3, figsize=(18, 5))
        
        # ROC-AUC
        ax1 = axes[0]
        colors = ['#3498db', '#e74c3c', '#2ecc71']
        bars1 = ax1.bar(comparison_df['Modèle'], comparison_df['ROC-AUC'], color=colors)
        ax1.set_title('ROC-AUC Score', fontweight='bold')
        ax1.set_ylim(0.8, 1.0)
        for bar, val in zip(bars1, comparison_df['ROC-AUC']):
            ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.01, 
                    f'{val:.4f}', ha='center', va='bottom', fontsize=10)
        
        # Precision & Recall
        ax2 = axes[1]
        x = np.arange(len(comparison_df))
        width = 0.35
        bars2a = ax2.bar(x - width/2, comparison_df['Precision'], width, label='Precision', color='#9b59b6')
        bars2b = ax2.bar(x + width/2, comparison_df['Recall'], width, label='Recall', color='#f39c12')
        ax2.set_title('Precision & Recall', fontweight='bold')
        ax2.set_xticks(x)
        ax2.set_xticklabels(comparison_df['Modèle'], rotation=45)
        ax2.legend()
        ax2.set_ylim(0.5, 1.0)
        
        # F1-Score
        ax3 = axes[2]
        bars3 = ax3.bar(comparison_df['Modèle'], comparison_df['F1-Score'], color='#1abc9c')
        ax3.set_title('F1-Score', fontweight='bold')
        ax3.set_ylim(0.5, 1.0)
        for bar, val in zip(bars3, comparison_df['F1-Score']):
            ax3.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.02, 
                    f'{val:.4f}', ha='center', va='bottom', fontsize=10)
        
        plt.tight_layout()
        plt.savefig('../models/model_comparison.png', dpi=300, bbox_inches='tight')
        print("\n   ✅ Graphique sauvegardé: ../models/model_comparison.png")
        plt.show()
        
        return comparison_df
    
    def plot_confusion_matrices(self):
        """Affiche les matrices de confusion pour tous les modèles."""
        print("\n" + "=" * 70)
        print("📊 MATRICES DE CONFUSION")
        print("=" * 70)
        
        fig, axes = plt.subplots(1, 3, figsize=(18, 5))
        
        for idx, (model_name, results) in enumerate(self.results.items()):
            cm = results['confusion_matrix']
            sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', ax=axes[idx],
                       xticklabels=['Normal', 'Fraude'],
                       yticklabels=['Normal', 'Fraude'])
            axes[idx].set_title(f"{results['model_name']}\nF1-Score: {results['f1_score']:.4f}", 
                              fontweight='bold')
            axes[idx].set_xlabel('Prédiction')
            axes[idx].set_ylabel('Réel')
        
        plt.tight_layout()
        plt.savefig('../models/confusion_matrices.png', dpi=300, bbox_inches='tight')
        print("   ✅ Graphique sauvegardé: ../models/confusion_matrices.png")
        plt.show()
        
        return self
    
    def get_best_model(self):
        """Retourne le meilleur modèle selon le F1-Score."""
        best_model_name = max(self.results.keys(), key=lambda k: self.results[k]['f1_score'])
        best_model = self.models[best_model_name]
        best_results = self.results[best_model_name]
        
        print("\n" + "=" * 70)
        print("🏆 MEILLEUR MODÈLE")
        print("=" * 70)
        print(f"   Modèle: {best_results['model_name']}")
        print(f"   F1-Score: {best_results['f1_score']:.4f}")
        print(f"   ROC-AUC: {best_results['roc_auc']:.4f}")
        print(f"   Precision: {best_results['precision']:.4f}")
        print(f"   Recall: {best_results['recall']:.4f}")
        
        return best_model, best_model_name
    
    def save_model(self, model=None, model_name='best_model'):
        """Sauvegarde le modèle et les objets nécessaires."""
        print("\n" + "=" * 70)
        print("💾 SAUVEGARDE DU MODÈLE")
        print("=" * 70)
        
        if model is None:
            model, model_name = self.get_best_model()
        
        # Sauvegarde du modèle
        model_path = f'../models/fraud_model.pkl'
        joblib.dump(model, model_path)
        print(f"   ✅ Modèle sauvegardé: {model_path}")
        
        # Sauvegarde du scaler
        scaler_path = '../models/scaler.pkl'
        joblib.dump(self.scaler, scaler_path)
        print(f"   ✅ Scaler sauvegardé: {scaler_path}")
        
        # Sauvegarde des label encoders
        encoders_path = '../models/label_encoders.pkl'
        joblib.dump(self.label_encoders, encoders_path)
        print(f"   ✅ Label encoders sauvegardés: {encoders_path}")
        
        # Sauvegarde des résultats
        results_path = '../models/training_results.pkl'
        joblib.dump(self.results, results_path)
        print(f"   ✅ Résultats sauvegardés: {results_path}")
        
        # Sauvegarde des feature names
        feature_names = list(self.X.columns)
        feature_names_path = '../models/feature_names.pkl'
        joblib.dump(feature_names, feature_names_path)
        print(f"   ✅ Feature names sauvegardés: {feature_names_path}")
        
        print("\n   🎉 Tous les artefacts ont été sauvegardés avec succès!")
        
        return self
    
    def run_full_pipeline(self):
        """Exécute le pipeline complet."""
        print("\n" + "=" * 70)
        print("🛡️ FRAUDSHIELD AI - PIPELINE D'ENTRAÎNEMENT")
        print("=" * 70)
        print("Prototype académique - Données synthétiques")
        print("=" * 70)
        
        self.load_data()
        self.preprocess_data()
        self.split_data()
        
        # Entraînement des modèles
        self.train_logistic_regression()
        self.train_random_forest(n_estimators=150)
        self.train_xgboost(n_estimators=200)
        
        # Comparaison
        self.compare_models()
        self.plot_confusion_matrices()
        
        # Sélection et sauvegarde
        best_model, best_name = self.get_best_model()
        self.save_model(best_model, best_name)
        
        print("\n" + "=" * 70)
        print("✅ PIPELINE TERMINÉ AVEC SUCCÈS")
        print("=" * 70)
        print(f"\n📁 Fichiers générés dans ../models/:")
        print("   - fraud_model.pkl (meilleur modèle)")
        print("   - scaler.pkl (normalisation)")
        print("   - label_encoders.pkl (encodage catégoriel)")
        print("   - training_results.pkl (résultats complets)")
        print("   - feature_names.pkl (liste des features)")
        print("   - model_comparison.png (visualisation)")
        print("   - confusion_matrices.png (matrices)")
        
        return self


if __name__ == "__main__":
    # Exécution du pipeline
    pipeline = FraudDetectionPipeline()
    pipeline.run_full_pipeline()
    
    print("\n" + "=" * 70)
    print("🎉 PRÊT POUR L'INTÉGRATION DANS L'API BACKEND")
    print("=" * 70)
