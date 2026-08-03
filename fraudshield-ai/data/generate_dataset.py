"""
FRAUDSHIELD AI - Générateur de Dataset Synthétique
====================================================

Ce module génère un dataset synthétique de transactions Mobile Money
pour la détection de fraude. Les données sont entièrement artificielles
et ne contiennent aucune information réelle.

IMPORTANT: Prototype académique - Données 100% synthétiques
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import uuid
from typing import Tuple, Dict, List
import json


class FraudDataGenerator:
    """
    Générateur de transactions Mobile Money synthétiques
    avec comportements frauduleux réalistes.
    """
    
    def __init__(self, n_transactions: int = 50000, fraud_rate: float = 0.03):
        """
        Initialise le générateur.
        
        Args:
            n_transactions: Nombre total de transactions à générer
            fraud_rate: Taux de fraude (par défaut 3%)
        """
        self.n_transactions = n_transactions
        self.fraud_rate = fraud_rate
        self.random_state = 42
        np.random.seed(self.random_state)
        random.seed(self.random_state)
        
        # Configuration des paramètres réalistes
        self.config = self._load_config()
        
        # Génération des utilisateurs
        self.n_users = int(n_transactions * 0.15)  # ~7500 utilisateurs
        self.users = self._generate_users()
        
        # Génération des bénéficiaires
        self.n_receivers = int(n_transactions * 0.25)  # ~12500 bénéficiaires
        self.receivers = self._generate_receivers()
        
        # Historique pour simuler les comportements
        self.user_history = {}
        
    def _load_config(self) -> Dict:
        """Charge la configuration des paramètres réalistes."""
        return {
            'amount': {
                'mean': 50.0,
                'std': 100.0,
                'min': 1.0,
                'max': 5000.0,
                'fraud_multiplier': 5.0
            },
            'hours': {
                'normal_weights': [0.02, 0.01, 0.01, 0.02, 0.03, 0.05, 0.07, 0.08,
                                   0.09, 0.10, 0.10, 0.09, 0.08, 0.08, 0.07, 0.07,
                                   0.06, 0.06, 0.05, 0.05, 0.04, 0.03, 0.02, 0.02],
                'fraud_night_weight': 0.40  # 40% des fraudes la nuit (00h-06h)
            },
            'locations': [
                'Kinshasa', 'Lubumbashi', 'Mbuji-Mayi', 'Goma', 'Bukavu',
                'Kananga', 'Kisangani', 'Matadi', 'Kolwezi', 'Likasi',
                'Beni', 'Butembo', 'Uvira', 'Kikwit', 'Tshikapa'
            ],
            'devices': [f'DEV-{str(i).zfill(5)}' for i in range(1, 501)],
            'transaction_types': ['TRANSFER', 'WITHDRAWAL', 'DEPOSIT', 'PAYMENT', 'BALANCE_CHECK'],
            'fraud_patterns': [
                'high_amount',
                'night_transaction',
                'high_frequency',
                'new_receiver',
                'new_device',
                'location_change',
                'multiple_accounts',
                'rapid_succession',
                'account_age_fraud',
                'unusual_pattern'
            ]
        }
    
    def _generate_users(self) -> pd.DataFrame:
        """Génère les utilisateurs avec leurs caractéristiques."""
        users = []
        base_date = datetime(2025, 1, 1)
        
        for i in range(self.n_users):
            user_id = f'USR-{str(i+1).zfill(6)}'
            
            # Âge du compte (en jours)
            account_age_days = np.random.exponential(180) + 30
            account_creation = base_date - timedelta(days=int(account_age_days))
            
            # Localisation habituelle
            usual_location = random.choice(self.config['locations'])
            
            # Appareil habituel
            usual_device = random.choice(self.config['devices'])
            
            # Solde moyen
            avg_balance = np.random.lognormal(mean=3.5, sigma=1.0) * 10
            
            # Nombre moyen de transactions par jour
            avg_daily_transactions = np.random.exponential(2.5) + 0.5
            
            users.append({
                'user_id': user_id,
                'account_creation_date': account_creation,
                'account_age_days': int(account_age_days),
                'usual_location': usual_location,
                'usual_device': usual_device,
                'avg_balance': round(avg_balance, 2),
                'avg_daily_transactions': round(avg_daily_transactions, 2),
                'is_high_risk': False  # Sera mis à jour pour certains utilisateurs
            })
        
        # Marquer quelques utilisateurs comme potentiellement à risque
        high_risk_indices = random.sample(range(len(users)), int(len(users) * 0.05))
        for idx in high_risk_indices:
            users[idx]['is_high_risk'] = True
            
        return pd.DataFrame(users)
    
    def _generate_receivers(self) -> pd.DataFrame:
        """Génère les bénéficiaires potentiels."""
        receivers = []
        
        for i in range(self.n_receivers):
            receiver_id = f'RCV-{str(i+1).zfill(6)}'
            is_known_scammer = random.random() < 0.02  # 2% sont des escrocs connus
            
            receivers.append({
                'receiver_id': receiver_id,
                'is_known_scammer': is_known_scammer,
                'total_received': 0,
                'transaction_count': 0
            })
        
        return pd.DataFrame(receivers)
    
    def _generate_timestamp(self, is_fraud: bool) -> datetime:
        """Génère un timestamp réaliste selon que c'est une fraude ou non."""
        base_date = datetime(2025, 12, 15)
        
        # Date aléatoire dans les 30 derniers jours
        days_offset = random.randint(0, 30)
        date = base_date - timedelta(days=days_offset)
        
        if is_fraud:
            # Les fraudes ont plus tendance à se produire la nuit
            if random.random() < self.config['hours']['fraud_night_weight']:
                hour = random.randint(0, 6)  # Nuit profonde
            else:
                hour = random.choices(
                    range(24),
                    weights=self.config['hours']['normal_weights']
                )[0]
        else:
            # Distribution normale des heures
            hour = random.choices(
                range(24),
                weights=self.config['hours']['normal_weights']
            )[0]
        
        minute = random.randint(0, 59)
        second = random.randint(0, 59)
        
        return date.replace(hour=hour, minute=minute, second=second)
    
    def _generate_amount(self, is_fraud: bool, fraud_pattern: str = None) -> float:
        """Génère un montant de transaction."""
        if is_fraud and fraud_pattern == 'high_amount':
            # Montant très élevé pour fraude
            amount = np.random.uniform(500, 5000)
        elif is_fraud:
            # Montant modérément élevé
            amount = np.random.uniform(200, 1500)
        else:
            # Montant normal avec distribution log-normale
            amount = np.random.lognormal(mean=3.5, sigma=1.2)
            amount = max(self.config['amount']['min'], 
                        min(amount, self.config['amount']['max']))
        
        return round(amount, 2)
    
    def _get_user_behavior(self, user_id: str) -> Dict:
        """Récupère ou initialise l'historique comportemental d'un utilisateur."""
        if user_id not in self.user_history:
            user_info = self.users[self.users['user_id'] == user_id].iloc[0]
            self.user_history[user_id] = {
                'usual_locations': [user_info['usual_location']],
                'usual_devices': [user_info['usual_device']],
                'known_receivers': set(),
                'recent_transactions': [],
                'avg_amount': user_info['avg_balance'] * 0.3,
                'transaction_times': []
            }
        return self.user_history[user_id]
    
    def _apply_fraud_pattern(self, transaction: Dict, pattern: str, user_history: Dict) -> Dict:
        """Applique un motif de fraude spécifique à une transaction."""
        fraud_reasons = []
        
        if pattern == 'high_amount':
            transaction['amount'] = self._generate_amount(True, 'high_amount')
            fraud_reasons.append('Montant inhabituellement élevé')
            
        elif pattern == 'night_transaction':
            transaction['timestamp'] = transaction['timestamp'].replace(
                hour=random.randint(1, 5)
            )
            transaction['hour'] = transaction['timestamp'].hour
            fraud_reasons.append('Transaction effectuée la nuit')
            
        elif pattern == 'high_frequency':
            # Simuler plusieurs transactions récentes
            transaction['num_transactions_last_10min'] = random.randint(8, 20)
            transaction['num_transactions_last_24h'] = random.randint(30, 100)
            fraud_reasons.append('Fréquence de transactions anormalement élevée')
            
        elif pattern == 'new_receiver':
            # Nouveau bénéficiaire inconnu
            new_receiver_id = f'RCV-NEW-{str(uuid.uuid4())[:8]}'
            transaction['receiver_id'] = new_receiver_id
            transaction['is_new_receiver'] = 1
            fraud_reasons.append('Nouveau bénéficiaire')
            
        elif pattern == 'new_device':
            # Nouvel appareil
            new_device_id = f'DEV-NEW-{str(uuid.uuid4())[:8]}'
            transaction['device_id'] = new_device_id
            transaction['is_new_device'] = 1
            fraud_reasons.append('Nouvel appareil utilisé')
            
        elif pattern == 'location_change':
            # Changement de localisation soudain
            current_location = transaction['location']
            possible_locations = [loc for loc in self.config['locations'] 
                                 if loc != current_location]
            transaction['location'] = random.choice(possible_locations)
            transaction['distance_from_usual'] = random.randint(100, 500)
            fraud_reasons.append('Changement de localisation inhabituel')
            
        elif pattern == 'multiple_accounts':
            transaction['num_different_receivers_24h'] = random.randint(10, 25)
            fraud_reasons.append('Transactions vers multiples comptes')
            
        elif pattern == 'rapid_succession':
            transaction['time_since_last_transaction_min'] = random.uniform(0.5, 3)
            transaction['num_transactions_last_10min'] = random.randint(5, 15)
            fraud_reasons.append('Transactions rapides successives')
            
        elif pattern == 'account_age_fraud':
            # Compte très récent avec activité intense
            transaction['account_age_days'] = random.randint(1, 7)
            transaction['num_transactions_last_24h'] = random.randint(20, 50)
            fraud_reasons.append('Compte récent avec activité intense')
            
        elif pattern == 'unusual_pattern':
            # Combinaison de plusieurs facteurs
            transaction['amount'] = self._generate_amount(True)
            transaction['is_new_receiver'] = 1
            transaction['hour'] = random.randint(2, 5)
            fraud_reasons.extend(['Montant élevé', 'Nouveau bénéficiaire', 'Heure inhabituelle'])
        
        transaction['fraud_reasons'] = fraud_reasons
        return transaction
    
    def _generate_normal_transaction(self, user: Dict, timestamp: datetime) -> Dict:
        """Génère une transaction normale."""
        user_id = user['user_id']
        user_history = self._get_user_behavior(user_id)
        
        # Sélectionner un bénéficiaire (souvent connu)
        if user_history['known_receivers'] and random.random() < 0.7:
            receiver_id = random.choice(list(user_history['known_receivers']))
            is_new_receiver = 0
        else:
            receiver = self.receivers.sample(1).iloc[0]
            receiver_id = receiver['receiver_id']
            is_new_receiver = 1 if random.random() < 0.3 else 0
        
        # Générer le montant
        amount = self._generate_amount(False)
        
        # Localisatio et appareil (généralement normaux)
        location = random.choice(user_history['usual_locations']) if user_history['usual_locations'] else user['usual_location']
        device = random.choice(user_history['usual_devices']) if user_history['usual_devices'] else user['usual_device']
        is_new_device = 1 if random.random() < 0.1 else 0
        
        # Calculer le solde
        balance_before = user['avg_balance'] + np.random.normal(0, user['avg_balance'] * 0.2)
        balance_before = max(10, balance_before)
        balance_after = balance_before - amount
        
        transaction = {
            'transaction_id': f'TX-{uuid.uuid4().hex[:12].upper()}',
            'user_id': user_id,
            'receiver_id': receiver_id,
            'amount': amount,
            'timestamp': timestamp,
            'hour': timestamp.hour,
            'day_of_week': timestamp.weekday(),
            'location': location,
            'device_id': device,
            'transaction_type': random.choice(self.config['transaction_types']),
            'balance_before': round(balance_before, 2),
            'balance_after': round(max(0, balance_after), 2),
            'account_age_days': user['account_age_days'],
            'num_transactions_last_10min': random.randint(0, 3),
            'num_transactions_last_24h': random.randint(1, 15),
            'avg_transaction_amount': round(user_history['avg_amount'], 2),
            'is_new_receiver': is_new_receiver,
            'is_new_device': is_new_device,
            'distance_from_usual': random.randint(0, 10) if random.random() < 0.9 else random.randint(50, 150),
            'is_fraud': 0,
            'fraud_reasons': [],
            'risk_score': 0  # Sera calculé plus tard
        }
        
        # Mettre à jour l'historique
        if is_new_receiver == 0:
            user_history['known_receivers'].add(receiver_id)
        user_history['recent_transactions'].append(timestamp)
        user_history['transaction_times'].append(timestamp.hour)
        
        # Maintenir l'historique à taille raisonnable
        if len(user_history['recent_transactions']) > 100:
            user_history['recent_transactions'] = user_history['recent_transactions'][-50:]
        
        return transaction
    
    def _generate_fraudulent_transaction(self, user: Dict, timestamp: datetime) -> Dict:
        """Génère une transaction frauduleuse."""
        user_id = user['user_id']
        user_history = self._get_user_behavior(user_id)
        
        # Choisir un motif de fraude
        pattern = random.choice(self.config['fraud_patterns'])
        
        # Transaction de base
        transaction = self._generate_normal_transaction(user, timestamp)
        transaction['is_fraud'] = 1
        
        # Appliquer le motif de fraude
        transaction = self._apply_fraud_pattern(transaction, pattern, user_history)
        
        # Ajuster le solde pour refléter la fraude
        if transaction['amount'] > transaction['balance_before']:
            transaction['balance_before'] = transaction['amount'] * 1.5
            transaction['balance_after'] = transaction['balance_before'] - transaction['amount']
        
        return transaction
    
    def generate_dataset(self) -> pd.DataFrame:
        """
        Génère le dataset complet de transactions.
        
        Returns:
            DataFrame avec toutes les transactions
        """
        print(f"Génération de {self.n_transactions} transactions...")
        print(f"Taux de fraude cible: {self.fraud_rate * 100}%")
        print(f"Nombre d'utilisateurs: {self.n_users}")
        print(f"Nombre de bénéficiaires: {self.n_receivers}")
        
        transactions = []
        n_fraud = int(self.n_transactions * self.fraud_rate)
        n_normal = self.n_transactions - n_fraud
        
        # Mélanger l'ordre de génération pour plus de réalisme
        fraud_indices = set(random.sample(range(self.n_transactions), n_fraud))
        
        for i in range(self.n_transactions):
            # Progress indicator
            if (i + 1) % 10000 == 0:
                print(f"  Progression: {i+1}/{self.n_transactions} ({(i+1)/self.n_transactions*100:.1f}%)")
            
            # Sélectionner un utilisateur
            user = self.users.sample(1).iloc[0]
            
            # Générer le timestamp
            is_fraud = i in fraud_indices
            timestamp = self._generate_timestamp(is_fraud)
            
            # Générer la transaction
            if is_fraud:
                transaction = self._generate_fraudulent_transaction(user, timestamp)
            else:
                transaction = self._generate_normal_transaction(user, timestamp)
            
            transactions.append(transaction)
        
        # Créer le DataFrame
        df = pd.DataFrame(transactions)
        
        # Trier par timestamp
        df = df.sort_values('timestamp').reset_index(drop=True)
        
        # Recalculer les risk scores (sera fait par le modèle plus tard)
        # Pour l'instant, mettre des scores basiques
        df['risk_score'] = df.apply(self._calculate_initial_risk_score, axis=1)
        
        print(f"\nDataset généré avec succès!")
        print(f"  - Transactions totales: {len(df)}")
        print(f"  - Transactions normales: {(df['is_fraud']==0).sum()}")
        print(f"  - Transactions frauduleuses: {(df['is_fraud']==1).sum()}")
        print(f"  - Taux de fraude réel: {(df['is_fraud']==1).sum()/len(df)*100:.2f}%")
        
        return df
    
    def _calculate_initial_risk_score(self, row: pd.Series) -> float:
        """
        Calcule un score de risque initial basé sur des règles simples.
        Ce score sera raffiné par le modèle ML.
        """
        score = 0.0
        
        # Facteur: Montant élevé
        if row['amount'] > 500:
            score += 20
        elif row['amount'] > 200:
            score += 10
        
        # Facteur: Heure nocturne
        if 0 <= row['hour'] <= 6:
            score += 25
        
        # Facteur: Nouveau bénéficiaire
        if row['is_new_receiver'] == 1:
            score += 15
        
        # Facteur: Nouvel appareil
        if row['is_new_device'] == 1:
            score += 15
        
        # Facteur: Fréquence élevée
        if row['num_transactions_last_10min'] > 5:
            score += 20
        elif row['num_transactions_last_10min'] > 3:
            score += 10
        
        # Facteur: Distance
        if row['distance_from_usual'] > 100:
            score += 15
        
        # Facteur: Compte récent
        if row['account_age_days'] < 7:
            score += 20
        elif row['account_age_days'] < 30:
            score += 10
        
        # Facteur: Activité 24h élevée
        if row['num_transactions_last_24h'] > 30:
            score += 15
        elif row['num_transactions_last_24h'] > 15:
            score += 8
        
        # Si c'est une fraude connue, augmenter le score
        if row['is_fraud'] == 1:
            score = max(score, 70)  # Minimum 70 pour les fraudes connues
        
        return min(100, score)
    
    def save_dataset(self, df: pd.DataFrame, output_path: str = 'data/raw/transactions.csv'):
        """Sauvegarde le dataset dans un fichier CSV."""
        df.to_csv(output_path, index=False)
        print(f"\nDataset sauvegardé dans: {output_path}")
        print(f"Taille du fichier: {df.memory_usage(deep=True).sum() / 1024**2:.2f} MB")
    
    def generate_feature_definitions(self) -> Dict:
        """Génère la documentation des features."""
        return {
            "dataset_info": {
                "name": "FRAUDSHIELD AI Synthetic Dataset",
                "version": "1.0",
                "description": "Dataset synthétique de transactions Mobile Money pour la détection de fraude",
                "disclaimer": "DONNÉES 100% SYNTHÉTIQUES - Aucune donnée réelle n'a été utilisée",
                "total_transactions": self.n_transactions,
                "fraud_rate": self.fraud_rate,
                "generation_date": datetime.now().isoformat()
            },
            "features": {
                "transaction_id": {
                    "type": "string",
                    "description": "Identifiant unique de la transaction",
                    "example": "TX-A1B2C3D4E5F6"
                },
                "user_id": {
                    "type": "string",
                    "description": "Identifiant de l'utilisateur expéditeur",
                    "example": "USR-000001"
                },
                "receiver_id": {
                    "type": "string",
                    "description": "Identifiant du bénéficiaire",
                    "example": "RCV-000001"
                },
                "amount": {
                    "type": "float",
                    "description": "Montant de la transaction en USD",
                    "range": "1.0 - 5000.0"
                },
                "timestamp": {
                    "type": "datetime",
                    "description": "Date et heure de la transaction"
                },
                "hour": {
                    "type": "int",
                    "description": "Heure de la transaction (0-23)",
                    "range": "0 - 23"
                },
                "day_of_week": {
                    "type": "int",
                    "description": "Jour de la semaine (0=Lundi, 6=Dimanche)",
                    "range": "0 - 6"
                },
                "location": {
                    "type": "string",
                    "description": "Ville où la transaction a été effectuée",
                    "values": "Kinshasa, Lubumbashi, Mbuji-Mayi, etc."
                },
                "device_id": {
                    "type": "string",
                    "description": "Identifiant de l'appareil utilisé",
                    "example": "DEV-00001"
                },
                "transaction_type": {
                    "type": "string",
                    "description": "Type de transaction",
                    "values": ["TRANSFER", "WITHDRAWAL", "DEPOSIT", "PAYMENT", "BALANCE_CHECK"]
                },
                "balance_before": {
                    "type": "float",
                    "description": "Solde avant la transaction en USD"
                },
                "balance_after": {
                    "type": "float",
                    "description": "Solde après la transaction en USD"
                },
                "account_age_days": {
                    "type": "int",
                    "description": "Âge du compte en jours depuis la création"
                },
                "num_transactions_last_10min": {
                    "type": "int",
                    "description": "Nombre de transactions effectuées dans les 10 dernières minutes"
                },
                "num_transactions_last_24h": {
                    "type": "int",
                    "description": "Nombre de transactions effectuées dans les 24 dernières heures"
                },
                "avg_transaction_amount": {
                    "type": "float",
                    "description": "Montant moyen des transactions historiques de l'utilisateur"
                },
                "is_new_receiver": {
                    "type": "int",
                    "description": "Indicateur si le bénéficiaire est nouveau (1) ou connu (0)",
                    "values": "0 ou 1"
                },
                "is_new_device": {
                    "type": "int",
                    "description": "Indicateur si l'appareil est nouveau (1) ou habituel (0)",
                    "values": "0 ou 1"
                },
                "distance_from_usual": {
                    "type": "int",
                    "description": "Distance en km par rapport à la localisation habituelle",
                    "unit": "km"
                },
                "is_fraud": {
                    "type": "int",
                    "description": "Label de fraude (1=fraude, 0=normal)",
                    "values": "0 ou 1",
                    "note": "Variable cible pour l'entraînement du modèle"
                },
                "fraud_reasons": {
                    "type": "list[string]",
                    "description": "Liste des raisons pour lesquelles une transaction est frauduleuse"
                },
                "risk_score": {
                    "type": "float",
                    "description": "Score de risque initial (0-100)",
                    "range": "0 - 100"
                }
            },
            "fraud_patterns": {
                "high_amount": "Montant inhabituellement élevé par rapport à l'historique",
                "night_transaction": "Transaction effectuée durant la nuit (00h-06h)",
                "high_frequency": "Nombre anormal de transactions en peu de temps",
                "new_receiver": "Transfert vers un bénéficiaire jamais utilisé auparavant",
                "new_device": "Utilisation d'un appareil non habituel",
                "location_change": "Changement soudain de localisation géographique",
                "multiple_accounts": "Transactions vers de nombreux comptes différents",
                "rapid_succession": "Plusieurs transactions très rapprochées dans le temps",
                "account_age_fraud": "Compte récent avec activité anormalement intense",
                "unusual_pattern": "Combinaison de plusieurs facteurs de risque"
            }
        }


def main():
    """Fonction principale pour générer le dataset."""
    print("=" * 70)
    print("FRAUDSHIELD AI - Générateur de Dataset Synthétique")
    print("=" * 70)
    print("\nATTENTION: Ce générateur crée des données 100% SYNTHÉTIQUES")
    print("Aucune donnée réelle ou personnelle n'est utilisée.\n")
    
    # Initialiser le générateur
    generator = FraudDataGenerator(
        n_transactions=50000,
        fraud_rate=0.03  # 3% de fraudes
    )
    
    # Générer le dataset
    df = generator.generate_dataset()
    
    # Sauvegarder le dataset
    generator.save_dataset(df, 'data/raw/transactions.csv')
    
    # Générer et sauvegarder la documentation des features
    feature_doc = generator.generate_feature_definitions()
    with open('data/raw/feature_definitions.json', 'w', encoding='utf-8') as f:
        json.dump(feature_doc, f, indent=2, ensure_ascii=False)
    print(f"Documentation des features sauvegardée dans: data/raw/feature_definitions.json")
    
    # Afficher quelques statistiques
    print("\n" + "=" * 70)
    print("STATISTIQUES DU DATASET")
    print("=" * 70)
    print(f"\nDistribution des types de transactions:")
    print(df['transaction_type'].value_counts())
    
    print(f"\nDistribution des fraudes par heure:")
    fraud_by_hour = df[df['is_fraud']==1]['hour'].value_counts().sort_index()
    print(fraud_by_hour)
    
    print(f"\nMontant moyen des transactions:")
    print(f"  Normales: ${df[df['is_fraud']==0]['amount'].mean():.2f}")
    print(f"  Frauduleuses: ${df[df['is_fraud']==1]['amount'].mean():.2f}")
    
    print(f"\nPremières lignes du dataset:")
    print(df.head(10).to_string())
    
    print("\n" + "=" * 70)
    print("GÉNÉRATION TERMINÉE AVEC SUCCÈS")
    print("=" * 70)
    
    return df


if __name__ == "__main__":
    main()
