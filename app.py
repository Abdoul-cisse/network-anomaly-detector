import streamlit as st
import pandas as pd
import time
from simulator import generate_traffic
from detector import analyze_batch, detect_anomaly

# Configurer la page
st.set_page_config(page_title="Détecteur d'Anomalies (Entropie)", layout="wide", page_icon="📡")

# Styles CSS personnalisés
st.markdown("""
<style>
.alert-box {
    padding: 15px; 
    border-radius: 5px; 
    margin-bottom: 20px;
    border-left: 5px solid;
}
.alert-error {
    background-color: #ffe6e6;
    border-color: #ff4d4d;
    color: #cc0000;
}
.alert-warning {
    background-color: #fff4e6;
    border-color: #ffa64d;
    color: #cc6600;
}
.alert-success {
    background-color: #e6ffe6;
    border-color: #4cff4c;
    color: #008000;
}
</style>
""", unsafe_allow_html=True)

st.title("📡 Prototype : Détecteur d'Anomalies Réseau basé sur l'Entropie de Shannon")
st.markdown("Ce tableau de bord génère du trafic réseau simulé, calcule l'entropie de Shannon sur les IPs et Ports, et détecte des modèles comportementaux anormaux basés sur des chutes ou des hausses d'entropie.")

# Maintien de l'état (Session State) pour conserver l'historique lors du rafraîchissement
if "history" not in st.session_state or "version2" not in st.session_state:
    st.session_state.history = pd.DataFrame(columns=[
        "Iteration", "Scenario", "Entropie_Src_IP", "Entropie_Dst_IP", "Entropie_Dst_Port"
    ])
    st.session_state.history["Iteration"] = st.session_state.history["Iteration"].astype(int)
    st.session_state.history["Scenario"] = st.session_state.history["Scenario"].astype(str)
    st.session_state.history["Entropie_Src_IP"] = st.session_state.history["Entropie_Src_IP"].astype(float)
    st.session_state.history["Entropie_Dst_IP"] = st.session_state.history["Entropie_Dst_IP"].astype(float)
    st.session_state.history["Entropie_Dst_Port"] = st.session_state.history["Entropie_Dst_Port"].astype(float)
    
    st.session_state.iteration = 0
    st.session_state.version2 = True

# Interface Latérale (Sidebar) Controls
st.sidebar.header("🕹️ Contrôles de Simulation")
scenario = st.sidebar.radio("Sélectionnez le scénario de trafic :", 
                           ["Normal", "DoS", "Port Scan"])
batch_size = st.sidebar.slider("Taille du lot (Nb. paquets)", 100, 2000, 1000, step=100)

st.sidebar.markdown("---")
# Modes d'avancement
auto_run = st.sidebar.checkbox("▶️ Lancer le flux en temps réel", value=False)
refresh_rate = st.sidebar.slider("Vitesse (secondes)", min_value=0.5, max_value=5.0, value=2.0, step=0.5)

advance_clicked = st.sidebar.button("⏩ Avancer (Générer le lot suivant)", type="primary", disabled=auto_run)

advance = auto_run or advance_clicked

if advance:
    st.session_state.iteration += 1
    
    # 1. Simulation
    df_packets = generate_traffic(scenario, batch_size)
    
    # 2. Analyse et Entropie
    entropies = analyze_batch(df_packets)
    
    # 3. Sauvegarde dans l'historique
    new_row = {
        "Iteration": st.session_state.iteration,
        "Scenario": scenario,
        "Entropie_Src_IP": entropies["Entropie_Src_IP"],
        "Entropie_Dst_IP": entropies["Entropie_Dst_IP"],
        "Entropie_Dst_Port": entropies["Entropie_Dst_Port"]
    }
    st.session_state.history = pd.concat([
        st.session_state.history, pd.DataFrame([new_row])
    ], ignore_index=True)

    # 4. Règles de Détection d'Anomalies
    alerts = detect_anomaly(entropies)
    
    # Affichage du statut en direct
    st.subheader(f"📊 Résultats du Lot N° {st.session_state.iteration} - Scénario : **{scenario}**")
    
    # Affichage des alertes
    if alerts:
        for alert in alerts:
            if "CRITIQUE" in alert:
                st.error(alert, icon="🚨")
            else:
                st.warning(alert, icon="⚠️")
    else:
        st.success("✅ **Trafic sain** - L'entropie est stable et aucune anomalie n'a été détectée.")
        
    # Affichage des métriques visuelles
    col1, col2, col3 = st.columns(3)
    col1.metric("Entropie IP Source", f"{entropies['Entropie_Src_IP']:.3f} bits")
    col2.metric("Entropie IP Destination", f"{entropies['Entropie_Dst_IP']:.3f} bits")
    col3.metric("Entropie Port Destination", f"{entropies['Entropie_Dst_Port']:.3f} bits")

    with st.expander("Consulter l'échantillon des paquets bruts analysés"):
        st.dataframe(df_packets.head(15), use_container_width=True)

if st.sidebar.button("🗑️ Réinitialiser l'historique"):
    st.session_state.history = pd.DataFrame(columns=[
        "Iteration", "Scenario", "Entropie_Src_IP", "Entropie_Dst_IP", "Entropie_Dst_Port"
    ])
    st.session_state.history["Iteration"] = st.session_state.history["Iteration"].astype(int)
    st.session_state.history["Scenario"] = st.session_state.history["Scenario"].astype(str)
    st.session_state.history["Entropie_Src_IP"] = st.session_state.history["Entropie_Src_IP"].astype(float)
    st.session_state.history["Entropie_Dst_IP"] = st.session_state.history["Entropie_Dst_IP"].astype(float)
    st.session_state.history["Entropie_Dst_Port"] = st.session_state.history["Entropie_Dst_Port"].astype(float)
    
    st.session_state.iteration = 0
    st.rerun()

st.sidebar.markdown("---")
st.sidebar.info("💡 **Comment ça marche ?** \n\n"
              "- L'entropie quantifie le désordre.\n"
              "- **DoS**: L'entropie Dst_IP et Dst_Port **chute** car tout pointe sur 1 IP / 1 Port.\n"
              "- **Scan**: L'entropie Dst_Port **augmente** car on balaye plein de ports, mais Src_IP **chute** (un seul attaquant).")

st.markdown("---")

# Visualisations Globales
st.subheader("📈 Évolution de l'Entropie de Shannon au cours du temps")

if not st.session_state.history.empty:
    hist_df = st.session_state.history.copy()
    
    # Sécuriser le typage
    hist_df["Entropie_Src_IP"] = pd.to_numeric(hist_df["Entropie_Src_IP"])
    hist_df["Entropie_Dst_IP"] = pd.to_numeric(hist_df["Entropie_Dst_IP"])
    hist_df["Entropie_Dst_Port"] = pd.to_numeric(hist_df["Entropie_Dst_Port"])

    col_g1, col_g2, col_g3 = st.columns(3)
    
    with col_g1:
        st.markdown("<h4 style='text-align: center; color: #007ACC;'>IP Source</h4>", unsafe_allow_html=True)
        st.line_chart(hist_df, x="Iteration", y="Entropie_Src_IP", color="#007ACC", use_container_width=True)

    with col_g2:
        st.markdown("<h4 style='text-align: center; color: #FF7F0E;'>IP Destination</h4>", unsafe_allow_html=True)
        st.line_chart(hist_df, x="Iteration", y="Entropie_Dst_IP", color="#FF7F0E", use_container_width=True)

    with col_g3:
        st.markdown("<h4 style='text-align: center; color: #D62728;'>Port Destination</h4>", unsafe_allow_html=True)
        st.line_chart(hist_df, x="Iteration", y="Entropie_Dst_Port", color="#D62728", use_container_width=True)
else:
    st.info("ℹ️ Cliquez sur le bouton **'Avancer'** dans la barre latérale pour simuler votre premier lot de paquets.")

if auto_run:
    time.sleep(refresh_rate)
    st.rerun()
