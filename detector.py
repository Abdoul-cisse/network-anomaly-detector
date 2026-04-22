import numpy as np
from scipy.stats import entropy
import pandas as pd

def calculate_shannon_entropy(series):
    """
    Calcule l'entropie de Shannon de base 2 pour une série (colonne pandas).
    """
    # Exclure les valeurs NA et trouver les occurrences de chaque entité
    value_counts = series.dropna().value_counts(normalize=True)
    if len(value_counts) <= 1:
        return 0.0
    return entropy(value_counts, base=2)

def analyze_batch(df):
    """
    Analyse un DataFrame de paquets et calcule les trois entropies demandées.
    """
    ent_src_ip = calculate_shannon_entropy(df["Src_IP"])
    ent_dst_ip = calculate_shannon_entropy(df["Dst_IP"])
    ent_dst_port = calculate_shannon_entropy(df["Dst_Port"])
    
    return {
        "Entropie_Src_IP": ent_src_ip,
        "Entropie_Dst_IP": ent_dst_ip,
        "Entropie_Dst_Port": ent_dst_port
    }

def detect_anomaly(entropies):
    """
    Base des règles à seuils pour détecter l'anomalie d'après les caractéristiques de l'entropie.
    Note : les seuils sont empiriques pour ce prototype, un vrai système aurait des seuils dynamiques.
    """
    alerts = []
    
    # 1. Détection de DoS
    # Les paquets ciblent massivement 1 seule IP et 1 seul Port.
    # L'entropie sur Dst_IP et Dst_Port s'effondre.
    if entropies["Entropie_Dst_IP"] < 1.0 and entropies["Entropie_Dst_Port"] < 1.0:
         alerts.append("🔴 **ALERTE CRITIQUE : Attaque DoS détectée !** " +
                       "(Chute anormale de l'entropie Dst_IP/Dst_Port, concentration du trafic vers une cible unique)")
         
    # 2. Détection de Port Scanning
    # Un "Scan" rapide induit une distribution très uniforme des numéros de port de destination sur des paquets successifs.
    # Dans le cas 'Port Scan', l'Entropie_Dst_Port s'envole, tandis que l'Entropie_Src_IP s'effondre (un seul attaquant).
    if entropies["Entropie_Dst_Port"] > 4.5 and entropies["Entropie_Src_IP"] < 2.0:
         alerts.append("🟠 **ALERTE : Scan de Ports détecté !** " +
                       "(Hausse de l'entropie des ports de destination, l'attaquant scanne séquentiellement de multiples ports)")
         
    return alerts
