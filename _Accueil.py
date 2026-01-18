import streamlit as st
import pandas as pd
from pathlib import Path

# Configuration de la page
st.set_page_config(
    page_title="SAFIR - Système d'Analyse des Feux et Incendies en Régions boréales",
    page_icon="🔥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================================
# STYLE CSS PROFESSIONNEL
# ============================================================================

st.markdown("""
<style>
    /* Header principal */
    .main-header {
        background: linear-gradient(135deg, #1e3a8a 0%, #dc2626 50%, #ea580c 100%);
        padding: 3rem 2rem;
        border-radius: 20px;
        color: white;
        margin-bottom: 2rem;
        box-shadow: 0 15px 35px rgba(30, 58, 138, 0.3);
        text-align: center;
    }
    
    .main-header h1 {
        font-size: 3rem;
        font-weight: 700;
        margin-bottom: 1rem;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
    }
    
    .main-header p {
        font-size: 1.3rem;
        opacity: 0.95;
        margin: 0.5rem 0;
    }
    
    /* Cartes de section */
    .section-card {
        background: white;
        padding: 2rem;
        border-radius: 15px;
        border-left: 6px solid #dc2626;
        box-shadow: 0 4px 15px rgba(0,0,0,0.1);
        margin-bottom: 2rem;
        transition: transform 0.3s ease;
    }
    
    .section-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 8px 25px rgba(0,0,0,0.15);
    }
    
    .section-card h3 {
        color: #1e3a8a;
        margin-bottom: 1rem;
        font-size: 1.5rem;
    }
    
    /* Badges */
    .badge {
        display: inline-block;
        padding: 0.4rem 1rem;
        border-radius: 20px;
        font-size: 0.9rem;
        font-weight: 600;
        margin: 0.2rem;
    }
    
    .badge-blue {
        background: linear-gradient(135deg, #3b82f6 0%, #1e3a8a 100%);
        color: white;
    }
    
    .badge-red {
        background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%);
        color: white;
    }
    
    .badge-orange {
        background: linear-gradient(135deg, #f97316 0%, #ea580c 100%);
        color: white;
    }
    
    .badge-green {
        background: linear-gradient(135deg, #10b981 0%, #059669 100%);
        color: white;
    }
    
    /* Timeline */
    .timeline-item {
        border-left: 3px solid #dc2626;
        padding-left: 1.5rem;
        margin-bottom: 1.5rem;
        position: relative;
    }
    
    .timeline-item::before {
        content: "●";
        position: absolute;
        left: -0.6rem;
        color: #dc2626;
        font-size: 1.5rem;
    }
    
    /* Statistiques */
    .stat-box {
        background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
        padding: 1.5rem;
        border-radius: 12px;
        text-align: center;
        border: 2px solid #dee2e6;
    }
    
    .stat-number {
        font-size: 2.5rem;
        font-weight: 700;
        color: #dc2626;
        margin-bottom: 0.5rem;
    }
    
    .stat-label {
        font-size: 1rem;
        color: #6c757d;
        font-weight: 500;
    }
    
    /* Sidebar styling */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1e3a8a 0%, #3b82f6 100%);
    }
    
    [data-testid="stSidebar"] * {
        color: white !important;
    }
</style>
""", unsafe_allow_html=True)

# ============================================================================
# HEADER PRINCIPAL
# ============================================================================

st.markdown("""
<div class="main-header">
    <h1>🔥 SAFIR</h1>
    <p style="font-size: 1.5rem; font-weight: 600; letter-spacing: 2px;">
    Système d'Analyse des Feux et Incendies en Régions boréales
    </p>
    <p style="opacity: 0.9; margin-top: 1rem;">
    Analyse géospatiale et météorologique • Sibérie 2021
    </p>
</div>
""", unsafe_allow_html=True)

# ============================================================================
# VUE D'ENSEMBLE DU PROJET
# ============================================================================

st.markdown("""
<div class="section-card">
    <h3>📋 Présentation du Projet</h3>
    <p style="font-size: 1.1rem; line-height: 1.8; color: #374151;">
    <strong>SAFIR</strong> est un système d'analyse avancé développé pour étudier les incendies de forêt 
    qui ont ravagé la <strong>Sibérie</strong> durant la saison des feux de <strong>2021</strong>. 
    Cette application combine des données satellitaires VIIRS haute résolution avec des réanalyses 
    météorologiques ERA5 pour comprendre les dynamiques spatiales, temporelles et météorologiques 
    des feux de forêt en zones boréales.
    </p>
</div>
""", unsafe_allow_html=True)

# ============================================================================
# STATISTIQUES CLÉS
# ============================================================================

st.markdown("## 📊 Données du Projet")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown("""
    <div class="stat-box">
        <div class="stat-number">274,011</div>
        <div class="stat-label">Incendies détectés</div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div class="stat-box">
        <div class="stat-number">6 mois</div>
        <div class="stat-label">Avril-Septembre 2021</div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown("""
    <div class="stat-box">
        <div class="stat-number">2 satellites</div>
        <div class="stat-label">NOAA-20 & Suomi-NPP</div>
    </div>
    """, unsafe_allow_html=True)

with col4:
    st.markdown("""
    <div class="stat-box">
        <div class="stat-number">17 variables</div>
        <div class="stat-label">Paramètres météo ERA5</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("---")

# ============================================================================
# OBJECTIFS
# ============================================================================

st.markdown("""
<div class="section-card">
    <h3>🎯 Objectifs de Recherche</h3>
</div>
""", unsafe_allow_html=True)

col_obj1, col_obj2 = st.columns(2)

with col_obj1:
    st.markdown("""
    ### 🔍 Objectifs Principaux
    
    1. **Caractérisation spatiale**
       - Distribution géographique des foyers
       - Zones à haute densité d'incendies
       - Patterns de clustering spatial
    
    2. **Analyse temporelle**
       - Évolution saisonnière de l'activité
       - Cycles journaliers et hebdomadaires
       - Identification des périodes critiques
    
    3. **Analyse d'intensité**
       - Classification par FRP (Fire Radiative Power)
       - Analyse de luminosité (brightness)
       - Durée et intensification des événements
    """)

with col_obj2:
    st.markdown("""
    ### 🌡️ Objectifs Secondaires
    
    1. **Corrélations météorologiques**
       - Relations température × intensité du feu
       - Impact du vent sur la propagation
       - Rôle de l'humidité des sols
    
    2. **Conditions critiques**
       - Identification des seuils météo favorables
       - Score de risque combiné
       - Modèle prédictif simple
    
    3. **Visualisation interactive**
       - Cartes dynamiques multi-couches
       - Tableaux de bord personnalisables
       - Exportation des analyses
    """)

st.markdown("---")

# ============================================================================
# MÉTHODOLOGIE
# ============================================================================

st.markdown("""
<div class="section-card">
    <h3>🔬 Méthodologie</h3>
</div>
""", unsafe_allow_html=True)

st.markdown("""
### 📡 Sources de Données

<div style="margin: 1.5rem 0;">
""", unsafe_allow_html=True)

col_data1, col_data2 = st.columns(2)

with col_data1:
    st.markdown("""
    **🛰️ Données Incendies - VIIRS**
    
    <div class="badge badge-red">Satellite NOAA-20 (J1)</div>
    <div class="badge badge-red">Satellite Suomi-NPP (SV)</div>
    
    - **Résolution spatiale:** 375m
    - **Fréquence:** Passages quotidiens
    - **Variables clés:**
      - FRP (Fire Radiative Power)
      - Brightness temperature
      - Confidence level
      - Coordonnées géographiques
    - **Période:** Avril-Septembre 2021
    - **Format:** Parquet optimisé (compression Snappy)
    """)

with col_data2:
    st.markdown("""
    **🌡️ Données Météo - ERA5**
    
    <div class="badge badge-blue">Réanalyse ECMWF</div>
    <div class="badge badge-blue">Résolution 0.1°</div>
    
    - **Résolution temporelle:** Quotidienne
    - **Résolution spatiale:** ~10km
    - **Variables (17 paramètres):**
      - Vent (U/V à 10m)
      - Températures (air, sol, surface)
      - Humidité des sols (4 niveaux)
      - Précipitations totales
      - Pression atmosphérique
      - Radiation solaire
    - **Format:** Parquet optimisé
    """)

st.markdown("</div>", unsafe_allow_html=True)

st.markdown("""
### 🔄 Pipeline de Traitement

<div class="timeline-item">
    <strong>1. Acquisition</strong><br>
    Téléchargement des données VIIRS (FIRMS) et ERA5 (Climate Data Store)
</div>

<div class="timeline-item">
    <strong>2. Prétraitement</strong><br>
    Nettoyage, conversion d'unités, harmonisation temporelle
</div>

<div class="timeline-item">
    <strong>3. Optimisation</strong><br>
    Conversion CSV → Parquet (réduction 80-85% de la taille)
</div>

<div class="timeline-item">
    <strong>4. Fusion spatiale-temporelle</strong><br>
    Jointure des incendies avec conditions météo par date
</div>

<div class="timeline-item">
    <strong>5. Analyse & Visualisation</strong><br>
    Application Streamlit interactive avec cache optimisé
</div>
""", unsafe_allow_html=True)

st.markdown("---")

# ============================================================================
# STRUCTURE DE L'APPLICATION
# ============================================================================

st.markdown("""
<div class="section-card">
    <h3>🗺️ Structure de l'Application</h3>
</div>
""", unsafe_allow_html=True)

st.markdown("""
### 📍 Modules Disponibles

""")

col_mod1, col_mod2 = st.columns(2)

with col_mod1:
    st.markdown("""
    #### 🌡️ Analyse Météorologique
    
    <div class="badge badge-blue">Données ERA5</div>
    <div class="badge badge-green">17 variables</div>
    
    - Statistiques descriptives complètes
    - Distributions et tendances temporelles
    - Matrice de corrélations
    - Moyennes mobiles et patterns saisonniers
    - Export CSV personnalisable
    
    ---
    
    #### 🔥 Analyse des Incendies
    
    <div class="badge badge-red">274k détections</div>
    <div class="badge badge-orange">Optimisé Parquet</div>
    
    - Carte interactive (Heatmap, Cluster, Points)
    - Analyse spatiale et temporelle
    - Statistiques par satellite et confiance
    - Filtres avancés (date, FRP, brightness)
    - Échantillonnage intelligent
    """)

with col_mod2:
    st.markdown("""
    #### 🌡️🔥 Météo × Incendies
    
    <div class="badge badge-orange">Analyse croisée</div>
    <div class="badge badge-blue">Corrélations</div>
    
    - Overlay spatial incendies + météo
    - Corrélations multivariées
    - Identification conditions critiques
    - Score de risque combiné
    - Évolution temporelle comparée
    
    ---
    
    #### ℹ️ Documentation
    
    <div class="badge badge-green">Méthodologie</div>
    <div class="badge badge-blue">À propos</div>
    
    - Informations sur le projet
    - Description détaillée des variables
    - Guide d'utilisation
    - Références et sources
    """)

st.markdown("---")

# ============================================================================
# GUIDE DE DÉMARRAGE
# ============================================================================

st.markdown("""
<div class="section-card">
    <h3>🚀 Guide de Démarrage Rapide</h3>
</div>
""", unsafe_allow_html=True)

col_guide1, col_guide2, col_guide3 = st.columns(3)

with col_guide1:
    st.markdown("""
    ### 1️⃣ Navigation
    
    Utilisez la **barre latérale** pour accéder aux différents modules d'analyse.
    
    Les pages sont organisées par type d'analyse:
    - Météo seule
    - Incendies seuls  
    - Analyse croisée
    """)

with col_guide2:
    st.markdown("""
    ### 2️⃣ Filtrage
    
    Chaque module propose des **filtres interactifs**:
    - Période temporelle
    - Variables d'intérêt
    - Échantillonnage
    - Seuils personnalisés
    """)

with col_guide3:
    st.markdown("""
    ### 3️⃣ Export
    
    Les résultats peuvent être:
    - Visualisés interactivement
    - Exportés en CSV
    - Sauvegardés en images
    - Partagés via URL
    """)

st.markdown("---")

# ============================================================================
# FOOTER
# ============================================================================

st.markdown("""
<div style="text-align: center; padding: 2rem; background: #f8f9fa; border-radius: 15px; margin-top: 2rem;">
    <p style="color: #6c757d; font-size: 0.9rem; margin: 0;">
    <strong>SAFIR</strong> - Système d'Analyse des Feux et Incendies en Régions boréales<br>
    Projet de géovisualisation • 2021-2026<br>
    Données: NASA FIRMS (VIIRS) • ECMWF ERA5
    </p>
</div>
""", unsafe_allow_html=True)

