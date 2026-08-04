"""
FRAUDSHIELD AI - Générateur de Dataset Synthétique
Dataset de transactions Mobile Money pour la détection de fraude

Ce script génère 50 000 transactions synthétiques avec des comportements
frauduleux réalistes. Aucune donnée réelle n'est utilisée.

Auteur: Équipe FRAUDSHIELD AI
Usage académique uniquement - Prototype de démonstration
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import os

# Configuration
NUM_TRANSACTIONS = 50000
FRAUD_RATE = 0.03  # 3% de fraudes
RANDOM_SEED = 42

np.random.seed(RANDOM_SEED)
random.seed(RANDOM_SEED)

def generate_user_id():
    """Génère un ID utilisateur unique"""
    return f"USR-{random.randint(10000, 99999)}"

def generate_receiver_id():
    """Génère un ID destinataire unique"""
    return f"RCV-{random.randint(10000, 99999)}"

def generate_transaction_id():
    """Génère un ID de transaction unique"""
    return f"TX-2026-{random.randint(100000, 999999)}"

def get_random_location():
    """Sélectionne une localisation aléatoire"""
    locations = [
        "Kinshasa", "Lubumbashi", "Goma", "Bukavu", "Mbuji-Mayi",
        "Kananga", "Kisangani", "Matadi", "Kolwezi", "Likasi"
    ]
    return random.choice(locations)

def get_random_device():
    """Sélectionne un appareil aléatoire"""
    devices = [
        "iPhone 13", "iPhone 14", "Samsung Galaxy S21", "Samsung Galaxy S22",
        "Huawei P40", "Xiaomi Redmi Note 10", "Tecno Spark 8", "Infinix Hot 11"
    ]
    return random.choice(devices)

def get_transaction_type():
    """Sélectionne un type de transaction"""
    types = ["Transfert", "Paiement", "Retrait", "Dépôt", "Achat Crédit"]
    return random.choice(types)

def generate_normal_transaction(timestamp):
    """Génère une transaction normale"""
    user_id = generate_user_id()
    
    # Montant normal (distribution log-normale)
    amount = max(1, np.random.lognormal(mean=3.5, sigma=1.0))
    amount = round(amount, 2)
    
    # Solde avant transaction (suffisant pour couvrir le montant)
    balance_before = amount + random.uniform(50, 5000)
    balance_before = round(balance_before, 2)
    balance_after = round(balance_before - amount, 2)
    
    # Âge du compte (en jours)
    account_age = random.randint(30, 1000)
    
    # Nombre de transactions récentes (normal)
    num_transactions_10min = random.randint(0, 3)
    num_transactions_24h = random.randint(1, 15)
    
    # Transaction moyenne historique
    avg_transaction_amount = round(np.random.lognormal(mean=3.5, sigma=0.8), 2)
    
    # Nouveau bénéficiaire? (rarement pour les transactions normales)
    is_new_receiver = random.random() < 0.15
    
    # Nouvel appareil? (rarement)
    is_new_device = random.random() < 0.10
    
    # Distance de la localisation habituelle (km)
    distance_from_usual = round(random.uniform(0, 50), 2)
    
    return {
        'transaction_id': generate_transaction_id(),
        'user_id': user_id,
        'receiver_id': generate_receiver_id(),
        'amount': amount,
        'timestamp': timestamp,
        'hour': timestamp.hour,
        'day_of_week': timestamp.strftime('%A'),
        'location': get_random_location(),
        'device_id': get_random_device(),
        'transaction_type': get_transaction_type(),
        'balance_before': balance_before,
        'balance_after': balance_after,
        'account_age_days': account_age,
        'num_transactions_last_10min': num_transactions_10min,
        'num_transactions_last_24h': num_transactions_24h,
        'avg_transaction_amount': avg_transaction_amount,
        'is_new_receiver': int(is_new_receiver),
        'is_new_device': int(is_new_device),
        'distance_from_usual_location_km': distance_from_usual,
        'is_fraud': 0
    }

def generate_fraudulent_transaction(timestamp, fraud_pattern=None):
    """Génère une transaction frauduleuse selon un motif spécifique"""
    
    if fraud_pattern is None:
        fraud_pattern = random.choice([
            'high_amount', 'night_transaction', 'rapid_succession', 
            'new_beneficiary', 'new_device', 'location_change',
            'account_takeover', 'micro_transactions', 'unusual_time_pattern',
            'balance_drain'
        ])
    
    user_id = generate_user_id()
    
    # Motif 1: Montant très élevé
    if fraud_pattern == 'high_amount':
        amount = round(random.uniform(5000, 50000), 2)
        balance_before = amount + random.uniform(100, 10000)
        num_transactions_10min = random.randint(0, 2)
        num_transactions_24h = random.randint(1, 5)
        account_age = random.randint(1, 60)
        
    # Motif 2: Transaction nocturne (2h-5h du matin)
    elif fraud_pattern == 'night_transaction':
        hour = random.randint(2, 5)
        timestamp = timestamp.replace(hour=hour)
        amount = round(random.uniform(500, 5000), 2)
        balance_before = amount + random.uniform(50, 2000)
        num_transactions_10min = random.randint(1, 5)
        num_transactions_24h = random.randint(5, 20)
        account_age = random.randint(10, 200)
        
    # Motif 3: Succession rapide de transactions
    elif fraud_pattern == 'rapid_succession':
        amount = round(random.uniform(100, 1000), 2)
        balance_before = amount * 10 + random.uniform(100, 1000)
        num_transactions_10min = random.randint(8, 20)
        num_transactions_24h = random.randint(30, 100)
        account_age = random.randint(5, 100)
        
    # Motif 4: Nouveau bénéficiaire suspect
    elif fraud_pattern == 'new_beneficiary':
        amount = round(random.uniform(1000, 10000), 2)
        balance_before = amount + random.uniform(100, 5000)
        num_transactions_10min = random.randint(1, 3)
        num_transactions_24h = random.randint(3, 10)
        account_age = random.randint(30, 300)
        
    # Motif 5: Nouvel appareil
    elif fraud_pattern == 'new_device':
        amount = round(random.uniform(500, 5000), 2)
        balance_before = amount + random.uniform(50, 3000)
        num_transactions_10min = random.randint(2, 6)
        num_transactions_24h = random.randint(5, 15)
        account_age = random.randint(60, 400)
        
    # Motif 6: Changement de localisation important
    elif fraud_pattern == 'location_change':
        amount = round(random.uniform(800, 8000), 2)
        balance_before = amount + random.uniform(100, 4000)
        num_transactions_10min = random.randint(1, 4)
        num_transactions_24h = random.randint(3, 12)
        account_age = random.randint(90, 500)
        
    # Motif 7: Prise de contrôle de compte
    elif fraud_pattern == 'account_takeover':
        amount = round(random.uniform(2000, 15000), 2)
        balance_before = amount + random.uniform(200, 8000)
        num_transactions_10min = random.randint(5, 15)
        num_transactions_24h = random.randint(20, 50)
        account_age = random.randint(180, 700)
        
    # Motif 8: Micro-transactions multiples
    elif fraud_pattern == 'micro_transactions':
        amount = round(random.uniform(1, 50), 2)
        balance_before = amount * 20 + random.uniform(100, 500)
        num_transactions_10min = random.randint(10, 25)
        num_transactions_24h = random.randint(40, 100)
        account_age = random.randint(10, 150)
        
    # Motif 9: Heure inhabituelle pour l'utilisateur
    elif fraud_pattern == 'unusual_time_pattern':
        hour = random.choice([0, 1, 2, 3, 4, 5, 23])
        timestamp = timestamp.replace(hour=hour)
        amount = round(random.uniform(300, 3000), 2)
        balance_before = amount + random.uniform(50, 2000)
        num_transactions_10min = random.randint(2, 8)
        num_transactions_24h = random.randint(8, 25)
        account_age = random.randint(60, 300)
        
    # Motif 10: Vidage de solde
    elif fraud_pattern == 'balance_drain':
        balance_before = round(random.uniform(5000, 20000), 2)
        amount = round(balance_before * random.uniform(0.85, 0.99), 2)
        balance_after = round(balance_before - amount, 2)
        num_transactions_10min = random.randint(3, 10)
        num_transactions_24h = random.randint(10, 30)
        account_age = random.randint(30, 400)
        return {
            'transaction_id': generate_transaction_id(),
            'user_id': user_id,
            'receiver_id': generate_receiver_id(),
            'amount': amount,
            'timestamp': timestamp,
            'hour': timestamp.hour,
            'day_of_week': timestamp.strftime('%A'),
            'location': get_random_location(),
            'device_id': get_random_device(),
            'transaction_type': get_transaction_type(),
            'balance_before': balance_before,
            'balance_after': balance_after,
            'account_age_days': account_age,
            'num_transactions_last_10min': num_transactions_10min,
            'num_transactions_last_24h': num_transactions_24h,
            'avg_transaction_amount': round(random.uniform(100, 500), 2),
            'is_new_receiver': 1,
            'is_new_device': random.randint(0, 1),
            'distance_from_usual_location_km': round(random.uniform(100, 500), 2),
            'is_fraud': 1,
            'fraud_pattern': fraud_pattern
        }
    else:
        amount = round(random.uniform(1000, 10000), 2)
        balance_before = amount + random.uniform(100, 5000)
        num_transactions_10min = random.randint(3, 10)
        num_transactions_24h = random.randint(10, 30)
        account_age = random.randint(10, 200)
    
    if 'balance_after' not in locals():
        balance_after = round(balance_before - amount, 2)
    
    is_new_receiver = random.randint(0, 1) if fraud_pattern in ['new_beneficiary', 'account_takeover'] else random.choice([0, 1])
    is_new_device = random.randint(0, 1) if fraud_pattern == 'new_device' else random.choice([0, 1])
    distance = round(random.uniform(50, 300), 2) if fraud_pattern == 'location_change' else round(random.uniform(0, 150), 2)
    avg_amount = round(random.uniform(50, 500), 2)
    
    return {
        'transaction_id': generate_transaction_id(),
        'user_id': user_id,
        'receiver_id': generate_receiver_id(),
        'amount': amount,
        'timestamp': timestamp,
        'hour': timestamp.hour,
        'day_of_week': timestamp.strftime('%A'),
        'location': get_random_location(),
        'device_id': get_random_device(),
        'transaction_type': get_transaction_type(),
        'balance_before': balance_before,
        'balance_after': balance_after,
        'account_age_days': account_age,
        'num_transactions_last_10min': num_transactions_10min,
        'num_transactions_last_24h': num_transactions_24h,
        'avg_transaction_amount': avg_amount,
        'is_new_receiver': is_new_receiver,
        'is_new_device': is_new_device,
        'distance_from_usual_location_km': distance,
        'is_fraud': 1,
        'fraud_pattern': fraud_pattern
    }

def generate_dataset():
    """Génère le dataset complet"""
    print(f"Génération de {NUM_TRANSACTIONS} transactions...")
    print(f"Taux de fraude cible: {FRAUD_RATE*100}%")
    
    transactions = []
    
    start_date = datetime.now() - timedelta(days=30)
    
    num_frauds = int(NUM_TRANSACTIONS * FRAUD_RATE)
    num_normals = NUM_TRANSACTIONS - num_frauds
    
    print(f"Transactions normales: {num_normals}")
    print(f"Transactions frauduleuses: {num_frauds}")
    
    for i in range(num_normals):
        random_seconds = random.randint(0, 30 * 24 * 3600)
        timestamp = start_date + timedelta(seconds=random_seconds)
        
        transaction = generate_normal_transaction(timestamp)
        transactions.append(transaction)
        
        if (i + 1) % 10000 == 0:
            print(f"Progress: {i+1}/{num_normals} transactions normales générées")
    
    fraud_patterns = [
        'high_amount', 'night_transaction', 'rapid_succession', 
        'new_beneficiary', 'new_device', 'location_change',
        'account_takeover', 'micro_transactions', 'unusual_time_pattern',
        'balance_drain'
    ]
    
    for i in range(num_frauds):
        random_seconds = random.randint(0, 30 * 24 * 3600)
        timestamp = start_date + timedelta(seconds=random_seconds)
        
        pattern = random.choice(fraud_patterns)
        transaction = generate_fraudulent_transaction(timestamp, fraud_pattern=pattern)
        transactions.append(transaction)
        
        if (i + 1) % 500 == 0:
            print(f"Progress: {i+1}/{num_frauds} transactions frauduleuses générées")
    
    df = pd.DataFrame(transactions)
    
    columns_order = [
        'transaction_id', 'user_id', 'receiver_id', 'amount', 'timestamp',
        'hour', 'day_of_week', 'location', 'device_id', 'transaction_type',
        'balance_before', 'balance_after', 'account_age_days',
        'num_transactions_last_10min', 'num_transactions_last_24h',
        'avg_transaction_amount', 'is_new_receiver', 'is_new_device',
        'distance_from_usual_location_km', 'is_fraud', 'fraud_pattern'
    ]
    
    df = df[columns_order]
    df = df.sort_values('timestamp').reset_index(drop=True)
    
    print("\n" + "="*60)
    print("STATISTIQUES DU DATASET GÉNÉRÉ")
    print("="*60)
    print(f"Nombre total de transactions: {len(df)}")
    print(f"Transactions normales: {len(df[df['is_fraud']==0])} ({len(df[df['is_fraud']==0])/len(df)*100:.2f}%)")
    print(f"Transactions frauduleuses: {len(df[df['is_fraud']==1])} ({len(df[df['is_fraud']==1])/len(df)*100:.2f}%)")
    print(f"\nPériode: {df['timestamp'].min()} à {df['timestamp'].max()}")
    print(f"Montant moyen: ${df['amount'].mean():.2f}")
    print(f"Montant médian: ${df['amount'].median():.2f}")
    print(f"Montant maximum: ${df['amount'].max():.2f}")
    print(f"Montant minimum: ${df['amount'].min():.2f}")
    
    print("\nDistribution des motifs de fraude:")
    print(df[df['is_fraud']==1]['fraud_pattern'].value_counts())
    
    print("\nTop 5 localisations:")
    print(df['location'].value_counts().head())
    
    print("\nTop 5 appareils:")
    print(df['device_id'].value_counts().head())
    
    os.makedirs('data/raw', exist_ok=True)
    os.makedirs('data/processed', exist_ok=True)
    
    raw_path = 'data/raw/fraudshield_transactions_raw.csv'
    df.to_csv(raw_path, index=False)
    print(f"\nDataset brut sauvegardé: {raw_path}")
    
    df_processed = df.drop(columns=['fraud_pattern'])
    processed_path = 'data/processed/fraudshield_transactions.csv'
    df_processed.to_csv(processed_path, index=False)
    print(f"Dataset traité sauvegardé: {processed_path}")
    
    os.makedirs('fraudshield-ai/data/raw', exist_ok=True)
    os.makedirs('fraudshield-ai/data/processed', exist_ok=True)
    df.to_csv('fraudshield-ai/data/raw/fraudshield_transactions_raw.csv', index=False)
    df_processed.to_csv('fraudshield-ai/data/processed/fraudshield_transactions.csv', index=False)
    
    print("\n" + "="*60)
    print("GÉNÉRATION TERMINÉE AVEC SUCCÈS!")
    print("="*60)
    print("\n⚠️ IMPORTANT: Ce dataset est SYNTHÉTIQUE et ne contient")
    print("aucune donnée réelle. Il est destiné uniquement à la")
    print("démonstration et à la recherche académique.")
    print("="*60)
    
    return df

if __name__ == "__main__":
    df = generate_dataset()
    print("\nAperçu des premières lignes:")
    print(df.head(10))
