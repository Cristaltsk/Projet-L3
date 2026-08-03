"""
FRAUDSHIELD AI - Dashboard Streamlit

Interface de démonstration pour le système de détection de fraudes Mobile Money.

Fonctionnalités:
- Dashboard principal avec statistiques en temps réel
- Liste des transactions avec filtres
- Détail des transactions avec explications SHAP
- Alertes de fraude
- Comptes à risque
- Monitoring temps réel (simulation)
- Performance du modèle

Auteur: Équipe FRAUDSHIELD AI
Usage académique uniquement - Prototype de démonstration
"""

import streamlit as st
import pandas as pd
import numpy as np
import requests
import time
from datetime import datetime
import plotly.express as px
import plotly.graph_objects as go

# Configuration de la page
st.set_page_config(
    page_title="FRAUDSHIELD AI",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# URL de l'API (à modifier selon le déploiement)
API_URL = "http://localhost:8000"

# ==================== STYLE CSS PERSONNALISÉ ====================

st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1a1a2e;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 10px;
        color: white;
        text-align: center;
    }
    .metric-value {
        font-size: 2.5rem;
        font-weight: bold;
    }
    .metric-label {
        font-size: 0.9rem;
        opacity: 0.9;
    }
    .fraud-alert {
        background-color: #ffe6e6;
        border-left: 5px solid #ff4444;
        padding: 1rem;
        margin: 0.5rem 0;
        border-radius: 5px;
    }
    .suspicious-alert {
        background-color: #fff3e0;
        border-left: 5px solid #ff9800;
        padding: 1rem;
        margin: 0.5rem 0;
        border-radius: 5px;
    }
    .normal-alert {
        background-color: #e8f5e9;
        border-left: 5px solid #4caf50;
        padding: 1rem;
        margin: 0.5rem 0;
        border-radius: 5px;
    }
</style>
""", unsafe_allow_html=True)

# ==================== FONCTIONS UTILITAIRES ====================

@st.cache_data(ttl=60)
def get_statistics():
    """Récupère les statistiques depuis l'API"""
    try:
        response = requests.get(f"{API_URL}/statistics", timeout=5)
        if response.status_code == 200:
            return response.json()
    except:
        pass
    
    # Valeurs par défaut si l'API n'est pas disponible
    return {
        'total_transactions': 0,
        'normal_transactions': 0,
        'suspicious_transactions': 0,
        'fraud_transactions': 0,
        'total_amount': 0,
        'suspicious_amount': 0,
        'fraud_rate': 0,
        'high_risk_accounts': 0,
        'last_updated': datetime.now().isoformat()
    }


@st.cache_data(ttl=30)
def get_transactions(limit=50, filter_type=None):
    """Récupère les transactions depuis l'API"""
    try:
        url = f"{API_URL}/transactions?limit={limit}"
        if filter_type:
            url += f"&filter={filter_type}"
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            return response.json()
    except:
        pass
    
    return []


@st.cache_data(ttl=30)
def get_alerts(limit=20):
    """Récupère les alertes depuis l'API"""
    try:
        response = requests.get(f"{API_URL}/alerts?limit={limit}", timeout=5)
        if response.status_code == 200:
            return response.json()
    except:
        pass
    
    return []


@st.cache_data(ttl=60)
def get_risky_users(limit=10):
    """Récupère les utilisateurs à risque depuis l'API"""
    try:
        response = requests.get(f"{API_URL}/users/risky?limit={limit}", timeout=5)
        if response.status_code == 200:
            return response.json()
    except:
        pass
    
    return []


def simulate_transaction():
    """Simule une transaction via l'API"""
    try:
        response = requests.post(f"{API_URL}/simulate-transaction", timeout=10)
        if response.status_code == 200:
            return response.json()
    except:
        pass
    
    # Simulation locale si l'API n'est pas disponible
    import random
    
    is_fraud = random.random() < 0.15
    
    if is_fraud:
        risk_score = random.randint(70, 100)
        decision = "FRAUDE PROBABLE"
        color = "red"
        risk_level = "HIGH"
    elif random.random() < 0.3:
        risk_score = random.randint(40, 69)
        decision = "SUSPECTE"
        color = "orange"
        risk_level = "MEDIUM"
    else:
        risk_score = random.randint(0, 39)
        decision = "NORMALE"
        color = "green"
        risk_level = "LOW"
    
    return {
        'transaction_id': f"TX-{datetime.now().strftime('%Y%m%d%H%M%S')}-{random.randint(1000, 9999)}",
        'amount': round(random.uniform(50, 10000), 2),
        'risk_score': risk_score,
        'decision': decision,
        'color': color,
        'risk_level': risk_level,
        'timestamp': datetime.now().isoformat(),
        'user_id': f"USR-{random.randint(10000, 99999)}"
    }


# ==================== HEADER ====================

st.markdown('<h1 class="main-header">🛡️ FRAUDSHIELD AI</h1>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">Système intelligent de détection et de prédiction des fraudes Mobile Money</p>', unsafe_allow_html=True)

st.divider()

# ==================== SIDEBAR ====================

with st.sidebar:
    st.image("https://img.icons8.com/color/96/shield.png", width=80)
    st.title("Menu")
    
    page = st.radio(
        "Navigation",
        ["Dashboard", "Transactions", "Alertes", "Comptes à Risque", "Monitoring Temps Réel", "Performance Modèle"],
        label_visibility="collapsed"
    )
    
    st.divider()
    
    st.info("""
    **⚠️ Prototype Académique**
    
    Ce système est un prototype de démonstration pour hackathon étudiant.
    
    - Dataset synthétique (aucune donnée réelle)
    - Modèle entraîné sur des données simulées
    - Usage purement éducatif et de recherche
    """)
    
    st.divider()
    
    # État de l'API
    try:
        health = requests.get(f"{API_URL}/health", timeout=2)
        if health.status_code == 200:
            st.success("✅ API Connectée")
        else:
            st.warning("⚠️ API Partielle")
    except:
        st.error("❌ API Non disponible (mode simulation)")

# ==================== PAGE DASHBOARD ====================

if page == "Dashboard":
    st.header("📊 Vue d'ensemble")
    
    # Récupérer les statistiques
    stats = get_statistics()
    
    # Métriques principales
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="Total Transactions",
            value=f"{stats['total_transactions']:,}",
            delta=None
        )
    
    with col2:
        st.metric(
            label="Fraudes Détectées",
            value=f"{stats['fraud_transactions']:,}",
            delta=f"{stats['fraud_rate']}%" if stats['fraud_rate'] > 0 else None,
            delta_color="inverse"
        )
    
    with col3:
        st.metric(
            label="Montant Total (USD)",
            value=f"${stats['total_amount']:,.2f}",
            delta=None
        )
    
    with col4:
        st.metric(
            label="Comptes à Haut Risque",
            value=f"{stats['high_risk_accounts']:,}",
            delta=None,
            delta_color="inverse"
        )
    
    st.divider()
    
    # Graphiques
    col1, col2 = st.columns(2)
    
    with col1:
        # Distribution des transactions
        fig_pie = go.Figure(data=[go.Pie(
            labels=['Normales', 'Suspectes', 'Fraudes'],
            values=[
                stats['normal_transactions'],
                stats['suspicious_transactions'],
                stats['fraud_transactions']
            ],
            hole=0.4,
            marker_colors=['#4CAF50', '#FF9800', '#F44336']
        )])
        
        fig_pie.update_layout(
            title="Répartition des Transactions",
            height=350,
            showlegend=True
        )
        
        st.plotly_chart(fig_pie, use_container_width=True)
    
    with col2:
        # Statistiques détaillées
        st.subheader("📈 Statistiques Détaillées")
        
        st.write(f"""
        | Métrique | Valeur |
        |----------|--------|
        | Transactions Normales | {stats['normal_transactions']:,} |
        | Transactions Suspectes | {stats['suspicious_transactions']:,} |
        | Fraudes Confirmées | {stats['fraud_transactions']:,} |
        | Taux de Fraude | {stats['fraud_rate']:.2f}% |
        | Montant Total | ${stats['total_amount']:,.2f} |
        | Montant Suspect | ${stats['suspicious_amount']:,.2f} |
        | Dernière MAJ | {stats['last_updated'][:19]} |
        """)
    
    st.divider()
    
    # Dernières alertes
    st.subheader("🚨 Dernières Alertes")
    
    alerts = get_alerts(limit=5)
    
    if alerts:
        for alert in alerts[:5]:
            if alert['risk_level'] == 'HIGH':
                alert_class = "fraud-alert"
                icon = "🔴"
            elif alert['risk_level'] == 'MEDIUM':
                alert_class = "suspicious-alert"
                icon = "🟠"
            else:
                alert_class = "normal-alert"
                icon = "🟢"
            
            st.markdown(f"""
            <div class="{alert_class}">
                <strong>{icon} {alert['risk_level']}</strong> - Transaction {alert['transaction_id']}<br>
                Utilisateur: {alert['user_id']} | Montant: ${alert['amount']:,.2f} | Score: {alert['risk_score']}%<br>
                <small>Raisons: {', '.join(alert['reasons'][:2]) if alert.get('reasons') else 'N/A'}</small>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.info("Aucune alerte récente")

# ==================== PAGE TRANSACTIONS ====================

elif page == "Transactions":
    st.header("💳 Transactions")
    
    # Filtres
    col1, col2, col3 = st.columns(3)
    
    with col1:
        filter_type = st.selectbox(
            "Filtrer par statut",
            ["Tous", "Normal", "Suspicious", "Fraud"]
        )
    
    with col2:
        limit = st.slider("Nombre de transactions", 10, 100, 50)
    
    with col3:
        refresh = st.button("🔄 Actualiser")
    
    # Récupérer les transactions
    filter_param = None if filter_type == "Tous" else filter_type.lower()
    transactions = get_transactions(limit=limit, filter_type=filter_param)
    
    if transactions:
        # Créer un DataFrame
        df_tx = pd.DataFrame(transactions)
        
        # Afficher le tableau
        st.dataframe(
            df_tx[['transaction_id', 'user_id', 'amount', 'risk_score', 'risk_level', 'decision', 'timestamp']],
            use_container_width=True,
            hide_index=True
        )
        
        # Détail d'une transaction
        st.divider()
        st.subheader("🔍 Détail d'une transaction")
        
        selected_tx = st.selectbox(
            "Sélectionnez une transaction",
            options=[t['transaction_id'] for t in transactions],
            format_func=lambda x: f"{x}"
        )
        
        if selected_tx:
            tx_detail = next((t for t in transactions if t['transaction_id'] == selected_tx), None)
            
            if tx_detail:
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write("**Informations de base:**")
                    st.write(f"- ID: `{tx_detail['transaction_id']}`")
                    st.write(f"- Utilisateur: {tx_detail['user_id']}")
                    st.write(f"- Destinataire: {tx_detail.get('receiver_id', 'N/A')}")
                    st.write(f"- Montant: ${tx_detail['amount']:,.2f}")
                    st.write(f"- Date: {tx_detail.get('timestamp', 'N/A')[:19] if tx_detail.get('timestamp') else 'N/A'}")
                
                with col2:
                    st.write("**Analyse de risque:**")
                    
                    risk_level = tx_detail.get('risk_level', 'UNKNOWN')
                    if risk_level == 'HIGH':
                        st.error(f"**Niveau: {risk_level}**")
                    elif risk_level == 'MEDIUM':
                        st.warning(f"**Niveau: {risk_level}**")
                    else:
                        st.success(f"**Niveau: {risk_level}**")
                    
                    st.write(f"- Score: {tx_detail.get('risk_score', 0)}%")
                    st.write(f"- Décision: {tx_detail.get('decision', 'N/A')}")
                
                # Explications
                if tx_detail.get('explanations'):
                    st.divider()
                    st.write("**Facteurs influençant la décision:**")
                    
                    explanations = tx_detail['explanations']
                    
                    if explanations.get('positive_factors'):
                        st.write("🔴 **Facteurs augmentant le risque:**")
                        for factor in explanations['positive_factors'][:5]:
                            st.write(f"  - {factor.get('feature')}: {factor.get('description', '')}")
                    
                    if explanations.get('negative_factors'):
                        st.write("🟢 **Facteurs diminuant le risque:**")
                        for factor in explanations['negative_factors'][:3]:
                            st.write(f"  - {factor.get('feature')}: {factor.get('description', '')}")
    else:
        st.info("Aucune transaction disponible. Lancez le monitoring temps réel pour générer des transactions.")

# ==================== PAGE ALERTES ====================

elif page == "Alertes":
    st.header("🚨 Alertes de Fraude")
    
    alerts = get_alerts(limit=50)
    
    if alerts:
        # Statistiques des alertes
        col1, col2, col3 = st.columns(3)
        
        high_alerts = sum(1 for a in alerts if a.get('risk_level') == 'HIGH')
        medium_alerts = sum(1 for a in alerts if a.get('risk_level') == 'MEDIUM')
        
        with col1:
            st.metric("Alertes Critiques", high_alerts, delta_color="inverse")
        
        with col2:
            st.metric("Alertes Moyennes", medium_alerts)
        
        with col3:
            st.metric("Total Alertes", len(alerts))
        
        st.divider()
        
        # Liste des alertes
        for alert in alerts:
            if alert['risk_level'] == 'HIGH':
                with st.expander(f"🔴 CRITIQUE - {alert['transaction_id']} - ${alert['amount']:,.2f}", expanded=False):
                    st.write(f"**Utilisateur:** {alert['user_id']}")
                    st.write(f"**Score de risque:** {alert['risk_score']}%")
                    st.write(f"**Date:** {alert.get('timestamp', 'N/A')[:19]}")
                    
                    if alert.get('reasons'):
                        st.write("**Raisons:**")
                        for reason in alert['reasons']:
                            st.write(f"- {reason}")
            
            elif alert['risk_level'] == 'MEDIUM':
                with st.expander(f"🟠 SUSPECT - {alert['transaction_id']} - ${alert['amount']:,.2f}"):
                    st.write(f"**Utilisateur:** {alert['user_id']}")
                    st.write(f"**Score de risque:** {alert['risk_score']}%")
                    st.write(f"**Date:** {alert.get('timestamp', 'N/A')[:19]}")
                    
                    if alert.get('reasons'):
                        st.write("**Raisons:**")
                        for reason in alert['reasons']:
                            st.write(f"- {reason}")
    else:
        st.info("Aucune alerte pour le moment")

# ==================== PAGE COMPTES À RISQUE ====================

elif page == "Comptes à Risque":
    st.header("⚠️ Comptes Utilisateurs à Risque")
    
    risky_users = get_risky_users(limit=20)
    
    if risky_users:
        # DataFrame
        df_users = pd.DataFrame(risky_users)
        
        # Colorer par niveau de risque
        def color_risk(val):
            if val == 'HIGH':
                return 'background-color: #ffcccc'
            elif val == 'MEDIUM':
                return 'background-color: #ffeeba'
            return ''
        
        st.dataframe(
            df_users.style.applymap(color_risk, subset=['risk_level']),
            use_container_width=True,
            hide_index=True
        )
        
        # Détails
        st.divider()
        st.subheader("📋 Détails d'un compte")
        
        selected_user = st.selectbox(
            "Sélectionnez un utilisateur",
            options=[u['user_id'] for u in risky_users]
        )
        
        if selected_user:
            user = next((u for u in risky_users if u['user_id'] == selected_user), None)
            
            if user:
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write(f"**ID:** {user['user_id']}")
                    st.write(f"**Niveau de risque:** {user['risk_level']}")
                    st.write(f"**Score:** {user['risk_score']}%")
                
                with col2:
                    st.write(f"**Total transactions:** {user['total_transactions']}")
                    st.write(f"**Fraudes:** {user['fraud_count']}")
                    st.write(f"**Suspectes:** {user['suspicious_count']}")
    else:
        st.info("Aucun compte à risque identifié pour le moment")

# ==================== PAGE MONITORING TEMPS RÉEL ====================

elif page == "Monitoring Temps Réel":
    st.header("🔴 Monitoring Temps Réel")
    
    st.write("Simulez l'arrivée de transactions en temps réel et observez les détections de fraude.")
    
    # Contrôles
    col1, col2, col3 = st.columns(3)
    
    with col1:
        start_monitoring = st.button("▶️ Démarrer", type="primary")
    
    with col2:
        stop_monitoring = st.button("⏹️ Arrêter")
    
    with col3:
        single_tx = st.button("➕ Transaction unique")
    
    # Container pour les transactions en direct
    live_container = st.container()
    
    # Session state pour le monitoring
    if 'monitoring_active' not in st.session_state:
        st.session_state.monitoring_active = False
    if 'live_transactions' not in st.session_state:
        st.session_state.live_transactions = []
    
    # Transaction unique
    if single_tx:
        with st.spinner("Génération d'une transaction..."):
            tx = simulate_transaction()
            st.session_state.live_transactions.insert(0, tx)
            st.rerun()
    
    # Monitoring continu
    if start_monitoring:
        st.session_state.monitoring_active = True
    
    if stop_monitoring:
        st.session_state.monitoring_active = False
    
    if st.session_state.monitoring_active:
        placeholder = st.empty()
        
        while st.session_state.monitoring_active:
            tx = simulate_transaction()
            st.session_state.live_transactions.insert(0, tx)
            
            # Garder seulement les 20 dernières
            st.session_state.live_transactions = st.session_state.live_transactions[:20]
            
            # Afficher
            with placeholder.container():
                for tx in st.session_state.live_transactions[:5]:
                    if tx['risk_level'] == 'HIGH':
                        st.error(f"🔴 **FRAUDE** - {tx['transaction_id']} - ${tx['amount']:,.2f} - Score: {tx['risk_score']}%")
                    elif tx['risk_level'] == 'MEDIUM':
                        st.warning(f"🟠 **SUSPECT** - {tx['transaction_id']} - ${tx['amount']:,.2f} - Score: {tx['risk_score']}%")
                    else:
                        st.success(f"🟢 **NORMAL** - {tx['transaction_id']} - ${tx['amount']:,.2f} - Score: {tx['risk_score']}%")
            
            time.sleep(2)
    
    # Historique des transactions simulées
    if st.session_state.live_transactions:
        st.divider()
        st.subheader("Historique des transactions simulées")
        
        df_live = pd.DataFrame(st.session_state.live_transactions)
        st.dataframe(df_live, use_container_width=True, hide_index=True)

# ==================== PAGE PERFORMANCE MODÈLE ====================

elif page == "Performance Modèle":
    st.header("🤖 Performance du Modèle IA")
    
    try:
        perf = requests.get(f"{API_URL}/model-performance", timeout=5).json()
        
        if perf.get('status') != 'model_not_loaded':
            col1, col2 = st.columns(2)
            
            with col1:
                st.write(f"**Modèle:** {perf.get('model_name', 'N/A')}")
                st.write(f"**Nombre de features:** {perf.get('num_features', 0)}")
                st.write(f"**Dernier entraînement:** {perf.get('last_trained', 'N/A')}")
            
            with col2:
                st.write("**Métries de performance:**")
                metrics = perf.get('performance_metrics', {})
                st.write(f"- Accuracy: {metrics.get('accuracy', 0)*100:.2f}%")
                st.write(f"- Precision: {metrics.get('precision', 0)*100:.2f}%")
                st.write(f"- Recall: {metrics.get('recall', 0)*100:.2f}%")
                st.write(f"- F1-Score: {metrics.get('f1_score', 0)*100:.2f}%")
                st.write(f"- ROC-AUC: {metrics.get('roc_auc', 0)*100:.2f}%")
            
            st.divider()
            
            # Seuils de décision
            st.subheader("📏 Seuils de Décision")
            
            thresholds = perf.get('thresholds', {})
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.success(f"""
                **Faible Risque**
                {thresholds.get('low_risk', '< 40%')}
                """)
            
            with col2:
                st.warning(f"""
                **Risque Moyen**
                {thresholds.get('medium_risk', '40-70%')}
                """)
            
            with col3:
                st.error(f"""
                **Risque Élevé**
                {thresholds.get('high_risk', '> 70%')}
                """)
            
            # Features importantes
            st.divider()
            st.subheader("📊 Features Utilisées")
            
            features = perf.get('features', [])
            
            if features:
                st.write(", ".join(features))
        else:
            st.warning("Le modèle n'est pas chargé. Vérifiez que l'API est correctement démarrée.")
    
    except Exception as e:
        st.error(f"Impossible de récupérer les performances: {str(e)}")
        
        st.info("""
        **Mode Simulation Activé**
        
        Le dashboard fonctionne en mode simulation sans connexion à l'API.
        Pour une expérience complète:
        
        1. Générez le dataset: `python data/generate_dataset.py`
        2. Entraînez le modèle: `python src/train_model.py`
        3. Démarrez l'API: `uvicorn backend.main:app --reload`
        4. Lancez ce dashboard: `streamlit run frontend/dashboard.py`
        """)

# ==================== FOOTER ====================

st.divider()

st.markdown("""
<div style="text-align: center; color: #666; font-size: 0.9rem;">
    <p><strong>FRAUDSHIELD AI</strong> - Prototype académique pour hackathon étudiant</p>
    <p>Système de démonstration utilisant des données synthétiques - Aucune donnée réelle n'est utilisée</p>
    <p>© 2026 Équipe FRAUDSHIELD AI</p>
</div>
""", unsafe_allow_html=True)
