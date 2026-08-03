# Étape 2 : Génération du Dataset Synthétique - COMPLÉTÉE ✅

## Résumé de l'étape 2

Le générateur de dataset synthétique a été créé et exécuté avec succès.

### Fichiers créés

1. **`data/generate_dataset.py`** - Script principal de génération
2. **`data/raw/transactions.csv`** - Dataset généré (6.9 MB, 50 000 transactions)
3. **`data/raw/feature_definitions.json`** - Documentation complète des features

### Caractéristiques du dataset

#### Statistiques principales
- **Total transactions**: 50 000
- **Transactions normales**: 48 500 (97%)
- **Transactions frauduleuses**: 1 500 (3%)
- **Nombre d'utilisateurs**: 7 500
- **Nombre de bénéficiaires**: 12 500

#### Variables générées (22 features)

| Variable | Type | Description |
|----------|------|-------------|
| `transaction_id` | string | Identifiant unique (ex: TX-A1B2C3D4E5F6) |
| `user_id` | string | ID utilisateur expéditeur (ex: USR-000001) |
| `receiver_id` | string | ID bénéficiaire (ex: RCV-000001) |
| `amount` | float | Montant en USD (1-5000) |
| `timestamp` | datetime | Date et heure de transaction |
| `hour` | int | Heure (0-23) |
| `day_of_week` | int | Jour (0=Lundi, 6=Dimanche) |
| `location` | string | Ville (Kinshasa, Lubumbashi, etc.) |
| `device_id` | string | ID appareil (ex: DEV-00001) |
| `transaction_type` | string | Type (TRANSFER, WITHDRAWAL, DEPOSIT, PAYMENT, BALANCE_CHECK) |
| `balance_before` | float | Solde avant transaction |
| `balance_after` | float | Solde après transaction |
| `account_age_days` | int | Âge du compte en jours |
| `num_transactions_last_10min` | int | Transactions récentes (10 min) |
| `num_transactions_last_24h` | int | Transactions récentes (24h) |
| `avg_transaction_amount` | float | Montant moyen historique |
| `is_new_receiver` | int | Nouveau bénéficiaire (0/1) |
| `is_new_device` | int | Nouvel appareil (0/1) |
| `distance_from_usual` | int | Distance km (localisation habituelle) |
| `is_fraud` | int | Label cible (0=normal, 1=fraude) |
| `fraud_reasons` | list | Raisons de la fraude |
| `risk_score` | float | Score de risque initial (0-100) |

### Motifs de fraude implémentés

Le générateur simule 10 types de comportements frauduleux :

1. **high_amount** - Montant inhabituellement élevé
2. **night_transaction** - Transaction nocturne (00h-06h)
3. **high_frequency** - Fréquence anormale de transactions
4. **new_receiver** - Nouveau bénéficiaire inconnu
5. **new_device** - Utilisation d'un nouvel appareil
6. **location_change** - Changement soudain de localisation
7. **multiple_accounts** - Transactions vers multiples comptes
8. **rapid_succession** - Transactions rapides successives
9. **account_age_fraud** - Compte récent avec activité intense
10. **unusual_pattern** - Combinaison de facteurs de risque

### Distribution réaliste

- **Heures de fraude**: 40% des fraudes se produisent entre 00h et 06h
- **Montants**: 
  - Transactions normales: ~$68 en moyenne
  - Transactions frauduleuses: ~$437 en moyenne
- **Types de transactions**: Répartition équilibrée entre les 5 types

### Comment régénérer le dataset

```bash
cd /workspace/fraudshield-ai
python data/generate_dataset.py
```

### Personnalisation

Pour modifier les paramètres :

```python
generator = FraudDataGenerator(
    n_transactions=50000,  # Nombre de transactions
    fraud_rate=0.03        # Taux de fraude (3%)
)
```

### Prochaine étape

➡️ **Étape 3**: Création du notebook d'analyse exploratoire (EDA) pour analyser le dataset généré.

---

**IMPORTANT**: Ce dataset est 100% SYNTHÉTIQUE. Aucune donnée réelle ou personnelle n'a été utilisée. Ce prototype est destiné uniquement à la démonstration académique.
