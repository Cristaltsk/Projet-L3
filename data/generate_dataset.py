"""
FRAUDSHIELD AI - Générateur de Dataset Synthétique
==================================================

Génère un dataset de transactions Mobile Money synthétiques pour l'entraînement
du modèle de détection de fraude.

IMPORTANT: Ce sont des données 100% synthétiques créées pour la démonstration.
Aucune donnée réelle ou personnelle n'est utilisée.

Auteur: Équipe Data Science FraudShield
Date: 2024
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import uuid

# Configuration
np.random.seed(42)
random.seed(42)

NUM_TRANSACTIONS = 50000
FRAUD_RATE = 0.03  # 3% de fraudes

# Constantes pour la génération
LOCATIONS = ['Kinshasa', 'Lubumbashi', 'Goma', 'Bukavu', 'Mbuji-Mayi', 
             'Kananga', 'Kisangani', 'Matadi', 'Kolwezi', 'Likasi']
DEVICES = [f'DEV-{i:04d}' for i in range(1, 201)]  # 200 appareils uniques
TRANSACTION_TYPES = ['transfer', 'payment', 'withdrawal', 'deposit', 'airtime']

# Motifs de fraude (pour documentation et traçabilité)
FRAUD_PATTERNS = {
    'high_amount_night': 'Montant élevé + heure nocturne',
    'rapid_transactions': 'Multiples transactions rapides',
    'new_receiver_high_freq': 'Nouveau bénéficiaire + haute fréquence',
    'unusual_location': 'Localisation inhabituelle',
    'new_device_large_amount': 'Nouvel appareil + gros montant',
    'account_age_mismatch': 'Compte récent + activité intense',
    'balance_manipulation': 'Manipulation suspecte du solde',
    'beneficiary_cluster': 'Cluster de bénéficiaires suspects',
    'after_hours_activity': 'Activité en dehors des heures normales',
    'velocity_anomaly': 'Anomalie de vélocité des transactions'
}


def generate_user_id():
    """Génère un ID utilisateur unique."""
    return f"USR-{uuid.uuid4().hex[:8].upper()}"


def generate_transaction_id():
    """Génère un ID de transaction unique."""
    return f"TX-{datetime.now().year}-{uuid.uuid4().hex[:6].upper()}"


def generate_normal_transaction(user_profiles, current_time):
    """Génère une transaction normale basée sur le profil utilisateur."""
    user_id = random.choice(list(user_profiles.keys()))
    profile = user_profiles[user_id]
    
    # Montant basé sur l'historique utilisateur
    base_amount = profile['avg_amount']
    amount = max(1, np.random.normal(base_amount, base_amount * 0.3))
    amount = round(amount, 2)
    
    # Heure dans des plages normales (6h-22h)
    hour = random.choices(
        range(24),
        weights=[1,1,1,1,1,2,5,8,10,10,10,10,10,10,10,10,8,8,6,4,3,2,1,1],
        k=1
    )[0]
    
    timestamp = current_time.replace(hour=hour, minute=random.randint(0, 59))
    
    # Appareil habituel (80% de chance)
    if random.random() < 0.8:
        device_id = profile['usual_device']
    else:
        device_id = random.choice(DEVICES)
    
    # Localisation habituelle (85% de chance)
    if random.random() < 0.85:
        location = profile['usual_location']
        distance = 0
    else:
        location = random.choice(LOCATIONS)
        distance = random.uniform(10, 500)
    
    # Bénéficiaire (70% connu, 30% nouveau)
    is_new_receiver = random.random() < 0.3
    receiver_id = f"RCV-{uuid.uuid4().hex[:6].upper()}" if is_new_receiver else random.choice(list(user_profiles.keys()))
    
    # Fréquence normale
    num_tx_10min = random.randint(0, 3)
    num_tx_24h = random.randint(1, 15)
    
    # Solde
    balance_before = profile['avg_balance'] + np.random.normal(0, profile['avg_balance'] * 0.2)
    balance_before = max(10, balance_before)
    balance_after = balance_before - amount
    
    return {
        'transaction_id': generate_transaction_id(),
        'user_id': user_id,
        'receiver_id': receiver_id,
        'amount': amount,
        'timestamp': timestamp.strftime('%Y-%m-%d %H:%M:%S'),
        'hour': hour,
        'day_of_week': timestamp.weekday(),
        'location': location,
        'device_id': device_id,
        'transaction_type': random.choice(TRANSACTION_TYPES),
        'balance_before': round(balance_before, 2),
        'balance_after': round(max(0, balance_after), 2),
        'account_age': profile['account_age'],
        'number_transactions_last_10min': num_tx_10min,
        'number_transactions_last_24h': num_tx_24h,
        'average_transaction_amount': round(profile['avg_amount'], 2),
        'is_new_receiver': int(is_new_receiver),
        'is_new_device': int(device_id != profile['usual_device']),
        'distance_from_usual_location': round(distance, 2),
        'is_fraud': 0,
        'fraud_pattern': None
    }


def generate_fraudulent_transaction(user_profiles, current_time, pattern=None):
    """Génère une transaction frauduleuse avec un motif spécifique."""
    if pattern is None:
        pattern = random.choice(list(FRAUD_PATTERNS.keys()))
    
    user_id = random.choice(list(user_profiles.keys()))
    profile = user_profiles[user_id]
    
    # Valeurs par défaut
    hour = random.randint(0, 23)
    amount = profile['avg_amount']
    is_new_receiver = False
    is_new_device = False
    distance = 0
    location = profile['usual_location']
    num_tx_10min = random.randint(0, 2)
    num_tx_24h = random.randint(1, 10)
    device_id = profile['usual_device']
    receiver_id = random.choice(list(user_profiles.keys()))
    
    # Application du motif de fraude
    if pattern == 'high_amount_night':
        amount = random.uniform(500, 5000)  # Montant très élevé
        hour = random.choice([0, 1, 2, 3, 4, 5, 23])  # Nuit profonde
        is_new_receiver = random.random() < 0.5
        
    elif pattern == 'rapid_transactions':
        num_tx_10min = random.randint(8, 20)  # Très haute fréquence
        num_tx_24h = random.randint(30, 100)
        amount = random.uniform(100, 1000)
        
    elif pattern == 'new_receiver_high_freq':
        is_new_receiver = True
        receiver_id = f"RCV-{uuid.uuid4().hex[:6].upper()}"
        num_tx_10min = random.randint(5, 15)
        amount = random.uniform(200, 2000)
        
    elif pattern == 'unusual_location':
        location = random.choice([l for l in LOCATIONS if l != profile['usual_location']])
        distance = random.uniform(200, 1000)
        amount = random.uniform(300, 3000)
        is_new_device = random.random() < 0.4
        
    elif pattern == 'new_device_large_amount':
        is_new_device = True
        device_id = f'DEV-{random.randint(500, 999):04d}'  # Nouvel appareil inconnu
        amount = random.uniform(800, 5000)
        hour = random.choice([22, 23, 0, 1, 2])
        
    elif pattern == 'account_age_mismatch':
        # Compte très récent avec activité intense
        account_age_override = random.randint(1, 7)  # 1-7 jours
        num_tx_24h = random.randint(20, 50)
        amount = random.uniform(400, 2500)
        
    elif pattern == 'balance_manipulation':
        amount = random.uniform(1000, 8000)
        balance_before = amount * 1.1  # Solde juste suffisant
        balance_after = balance_before - amount
        # Retourner avec balance calculée
        tx = generate_normal_transaction(user_profiles, current_time)
        tx['amount'] = round(amount, 2)
        tx['balance_before'] = round(balance_before, 2)
        tx['balance_after'] = round(balance_after, 2)
        tx['is_fraud'] = 1
        tx['fraud_pattern'] = pattern
        tx['hour'] = random.choice([2, 3, 4, 23])
        tx['is_new_receiver'] = 1
        return tx
        
    elif pattern == 'beneficiary_cluster':
        is_new_receiver = True
        receiver_id = f"RCV-CLUSTER-{random.randint(1, 5):02d}"  # Cluster suspect
        num_tx_10min = random.randint(3, 8)
        amount = random.uniform(150, 800)
        
    elif pattern == 'after_hours_activity':
        hour = random.choice([0, 1, 2, 3, 4, 5])
        amount = random.uniform(300, 2000)
        is_new_device = random.random() < 0.3
        
    elif pattern == 'velocity_anomaly':
        num_tx_10min = random.randint(10, 25)
        num_tx_24h = random.randint(50, 150)
        amount = random.uniform(50, 500)  # Petits montants répétés
    
    timestamp = current_time.replace(hour=hour, minute=random.randint(0, 59))
    
    balance_before = profile['avg_balance'] + np.random.normal(0, profile['avg_balance'] * 0.3)
    balance_before = max(amount * 1.05, balance_before)
    balance_after = balance_before - amount
    
    return {
        'transaction_id': generate_transaction_id(),
        'user_id': user_id,
        'receiver_id': receiver_id,
        'amount': round(amount, 2),
        'timestamp': timestamp.strftime('%Y-%m-%d %H:%M:%S'),
        'hour': hour,
        'day_of_week': timestamp.weekday(),
        'location': location,
        'device_id': device_id,
        'transaction_type': random.choice(TRANSACTION_TYPES),
        'balance_before': round(balance_before, 2),
        'balance_after': round(max(0, balance_after), 2),
        'account_age': profile['account_age'],
        'number_transactions_last_10min': num_tx_10min,
        'number_transactions_last_24h': num_tx_24h,
        'average_transaction_amount': round(profile['avg_amount'], 2),
        'is_new_receiver': int(is_new_receiver),
        'is_new_device': int(is_new_device),
        'distance_from_usual_location': round(distance, 2),
        'is_fraud': 1,
        'fraud_pattern': pattern
    }


def create_user_profiles(num_users=500):
    """Crée des profils utilisateurs réalistes."""
    profiles = {}
    
    for i in range(num_users):
        user_id = generate_user_id()
        profiles[user_id] = {
            'usual_device': random.choice(DEVICES),
            'usual_location': random.choice(LOCATIONS),
            'avg_amount': random.uniform(20, 300),
            'avg_balance': random.uniform(100, 5000),
            'account_age': random.randint(30, 730),  # 1 mois à 2 ans
            'tx_frequency': random.uniform(0.5, 5)  # transactions par jour
        }
    
    return profiles


def generate_dataset(output_path='../data/raw/fraud_transactions_synthetic.csv'):
    """Génère le dataset complet."""
    print("🛡️ FRAUDSHIELD AI - Génération du Dataset Synthétique")
    print("=" * 60)
    
    # Création des profils utilisateurs
    print(f"Création de {500} profils utilisateurs...")
    user_profiles = create_user_profiles(500)
    
    # Date de référence pour les transactions
    base_date = datetime(2024, 1, 1)
    
    transactions = []
    num_fraud = int(NUM_TRANSACTIONS * FRAUD_RATE)
    num_normal = NUM_TRANSACTIONS - num_fraud
    
    print(f"Génération de {num_normal} transactions normales...")
    for i in range(num_normal):
        # Date aléatoire sur 6 mois
        days_offset = random.randint(0, 180)
        current_time = base_date + timedelta(days=days_offset)
        tx = generate_normal_transaction(user_profiles, current_time)
        transactions.append(tx)
        
        if (i + 1) % 10000 == 0:
            print(f"  Progress: {i + 1}/{num_normal}")
    
    print(f"Génération de {num_fraud} transactions frauduleuses...")
    patterns_list = list(FRAUD_PATTERNS.keys())
    for i in range(num_fraud):
        days_offset = random.randint(0, 180)
        current_time = base_date + timedelta(days=days_offset)
        pattern = patterns_list[i % len(patterns_list)]  # Rotation équitable des motifs
        tx = generate_fraudulent_transaction(user_profiles, current_time, pattern)
        transactions.append(tx)
        
        if (i + 1) % 500 == 0:
            print(f"  Progress: {i + 1}/{num_fraud}")
    
    # Création du DataFrame
    print("Création du DataFrame...")
    df = pd.DataFrame(transactions)
    
    # Mélange aléatoire
    df = df.sample(frac=1, random_state=42).reset_index(drop=True)
    
    # Sauvegarde
    print(f"Sauvegarde vers {output_path}...")
    df.to_csv(output_path, index=False)
    
    # Statistiques finales
    print("\n" + "=" * 60)
    print("📊 STATISTIQUES DU DATASET")
    print("=" * 60)
    print(f"Nombre total de transactions: {len(df):,}")
    print(f"Transactions normales: {(df['is_fraud'] == 0).sum():,} ({(df['is_fraud'] == 0).mean()*100:.2f}%)")
    print(f"Transactions frauduleuses: {(df['is_fraud'] == 1).sum():,} ({(df['is_fraud'] == 1).mean()*100:.2f}%)")
    print(f"\nColonnes générées: {len(df.columns)}")
    print(f"Motifs de fraude implémentés: {len(FRAUD_PATTERNS)}")
    print(f"\nProfil des motifs de fraude:")
    fraud_df = df[df['is_fraud'] == 1]
    pattern_counts = fraud_df['fraud_pattern'].value_counts()
    for pattern, count in pattern_counts.items():
        print(f"  - {FRAUD_PATTERNS[pattern]}: {count} ({count/len(fraud_df)*100:.1f}%)")
    
    print(f"\n✅ Dataset généré avec succès: {output_path}")
    print("=" * 60)
    
    return df


if __name__ == "__main__":
    df = generate_dataset()
    print("\n🎉 Génération terminée! Prêt pour l'analyse exploratoire.")
