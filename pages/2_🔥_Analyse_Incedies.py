import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import folium
from streamlit_folium import folium_static
import numpy as np
from datetime import datetime, timedelta
import pyarrow.parquet as pq
import os
from folium.plugins import MarkerCluster, HeatMap
import warnings
warnings.filterwarnings('ignore')

# ============================================================================
# CONFIGURATION DE LA PAGE
# ============================================================================

st.set_page_config(
    page_title="SAFIR | Analyse des Incendies VIIRS",
    page_icon="🔥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================================
# STYLE CSS PROFESSIONNEL SAFIR
# ============================================================================

st.markdown("""
<style>
    /* Header principal */
    .main-header {
        background: linear-gradient(135deg, #dc2626 0%, #ea580c 100%);
        padding: 2.5rem;
        border-radius: 15px;
        color: white;
        margin-bottom: 2rem;
        box-shadow: 0 10px 30px rgba(220, 38, 38, 0.3);
        text-align: center;
    }
    
    /* Cartes de métriques */
    .metric-card {
        background: linear-gradient(135deg, #ffffff 0%, #f8f9fa 100%);
        padding: 1.5rem;
        border-radius: 12px;
        border-left: 5px solid #dc2626;
        box-shadow: 0 4px 12px rgba(0,0,0,0.08);
        transition: transform 0.3s ease;
    }
    
    .metric-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 8px 20px rgba(0,0,0,0.12);
    }
    
    /* Onglets stylisés */
    .stTabs [data-baseweb="tab-list"] {
        gap: 4px;
        background-color: #f8f9fa;
        padding: 8px;
        border-radius: 10px;
    }
    
    .stTabs [data-baseweb="tab"] {
        background-color: white;
        border-radius: 8px;
        padding: 12px 24px;
        font-weight: 500;
        border: 1px solid #e9ecef;
        transition: all 0.3s ease;
    }
    
    .stTabs [data-baseweb="tab"]:hover {
        background-color: #fff5f5;
        border-color: #dc2626;
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #dc2626 0%, #ea580c 100%);
        color: white !important;
        border-color: #dc2626;
        box-shadow: 0 4px 12px rgba(220, 38, 38, 0.3);
    }
    
    /* Boutons */
    .stButton button {
        background: linear-gradient(135deg, #dc2626 0%, #ea580c 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 10px 20px;
        font-weight: 500;
        transition: all 0.3s ease;
    }
    
    .stButton button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 15px rgba(220, 38, 38, 0.4);
    }
    
    /* Sliders */
    .stSlider [data-baseweb="slider"] {
        color: #dc2626;
    }
    
    /* Dataframe */
    .dataframe {
        border-radius: 10px;
        overflow: hidden;
    }
    
    /* Alertes */
    .stAlert {
        border-radius: 10px;
        border-left: 5px solid;
    }
    
    /* Expander */
    .streamlit-expanderHeader {
        background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
        border-radius: 10px;
        font-weight: 600;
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
# FONCTIONS UTILITAIRES
# ============================================================================

def get_color_by_frp(frp):
    """Retourne la couleur basée sur l'intensité FRP"""
    if frp < 3:
        return '#22c55e'  # Vert - très faible
    elif frp < 6:
        return '#eab308'  # Jaune - faible
    elif frp < 9:
        return '#f97316'  # Orange - moyen
    elif frp < 15:
        return '#ef4444'  # Rouge - élevé
    else:
        return '#7c2d12'  # Marron - très élevé

def get_color_by_brightness(brightness):
    """Retourne la couleur basée sur la luminosité"""
    if brightness < 320:
        return '#22c55e'
    elif brightness < 330:
        return '#eab308'
    elif brightness < 340:
        return '#f97316'
    elif brightness < 350:
        return '#ef4444'
    else:
        return '#7c2d12'

def format_date(date_str):
    """Formate une date pour l'affichage"""
    try:
        return pd.to_datetime(date_str).strftime('%d/%m/%Y')
    except:
        return date_str

def format_time(time_int):
    """Formate l'heure pour l'affichage"""
    time_str = str(int(time_int)).zfill(4)
    return f"{time_str[:2]}:{time_str[2:4]}"

# ============================================================================
# CHARGEMENT DES DONNÉES OPTIMISÉES
# ============================================================================

def csv_to_parquet(csv_path, parquet_path):
    """
    Convertit un fichier CSV en Parquet optimisé
    """
    try:
        st.info(f"🔄 Conversion de {os.path.basename(csv_path)} en Parquet...")
        
        # Lire le CSV
        df = pd.read_csv(csv_path, low_memory=False)
        
        # Optimisations des types de données
        if 'frp' in df.columns:
            df['frp'] = df['frp'].astype('float32')
        if 'brightness' in df.columns:
            df['brightness'] = df['brightness'].astype('float32')
        if 'latitude' in df.columns:
            df['latitude'] = df['latitude'].astype('float32')
        if 'longitude' in df.columns:
            df['longitude'] = df['longitude'].astype('float32')
        if 'confidence' in df.columns:
            df['confidence'] = df['confidence'].astype('category')
        if 'daynight' in df.columns:
            df['daynight'] = df['daynight'].astype('category')
        
        # Sauvegarder en Parquet avec compression
        df.to_parquet(parquet_path, engine='pyarrow', compression='snappy')
        st.success(f"✅ Fichier Parquet créé: {os.path.basename(parquet_path)}")
        
        return df
        
    except Exception as e:
        st.error(f"❌ Erreur lors de la conversion: {str(e)}")
        return None

@st.cache_data(ttl=3600, show_spinner=True)
def load_optimized_data():
    """
    Charge les données depuis le fichier Parquet optimisé
    Si le fichier Parquet n'existe pas, convertit le CSV en Parquet
    """
    try:
        # Définir les chemins relatifs au dossier du script
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        data_dir = os.path.join(base_dir, 'data', 'processed', 'incendies')
        
        # Liste des fichiers à charger (J1 et SV)
        files_to_load = [
            ('fire_archive_J1V-C2_705979', 'J1'),
            ('fire_archive_SV-C2_705980', 'SV')
        ]
        
        dfs = []
        
        for file_base, satellite in files_to_load:
            # Chercher d'abord le fichier _optimized, sinon le fichier normal
            parquet_optimized = os.path.join(data_dir, f"{file_base}_optimized.parquet")
            parquet_file = os.path.join(data_dir, f"{file_base}.parquet")
            csv_file = os.path.join(data_dir, f"{file_base}.csv")
            
            df_temp = None
            
            # 1. Essayer de charger le Parquet optimisé s'il existe
            if os.path.exists(parquet_optimized):
                df_temp = pd.read_parquet(parquet_optimized)
            
            # 2. Essayer de charger le Parquet normal s'il existe
            elif os.path.exists(parquet_file):
                df_temp = pd.read_parquet(parquet_file)
                
            # 3. Sinon, chercher le CSV et le convertir
            elif os.path.exists(csv_file):
                df_temp = csv_to_parquet(csv_file, parquet_file)
            
            else:
                st.warning(f"⚠️ Fichier {satellite} non trouvé")
                continue
            
            if df_temp is not None:
                # Ajouter colonne satellite
                df_temp['satellite'] = satellite
                dfs.append(df_temp)
        
        if not dfs:
            st.error("❌ Aucun fichier de données trouvé")
            st.info(f"""
            Chemin de recherche: {data_dir}
            Fichiers attendus:
            - fire_archive_J1V-C2_705979.csv (ou .parquet)
            - fire_archive_SV-C2_705980.csv (ou .parquet)
            """)
            return None
        
        # Combiner les DataFrames
        df = pd.concat(dfs, ignore_index=True)
        
        # Vérifier et créer les colonnes nécessaires
        if 'acq_datetime' not in df.columns:
            if 'acq_date' in df.columns and 'acq_time' in df.columns:
                df['acq_datetime'] = pd.to_datetime(
                    df['acq_date'].astype(str) + ' ' + df['acq_time'].astype(str).str.zfill(4),
                    format='%Y-%m-%d %H%M',
                    errors='coerce'
                )
        
        # Créer des colonnes dérivées pour l'analyse
        if 'acq_datetime' in df.columns:
            df['hour'] = df['acq_datetime'].dt.hour
            df['day_of_week'] = df['acq_datetime'].dt.day_name()
            df['month_name'] = df['acq_datetime'].dt.month_name()
            df['date_only'] = df['acq_datetime'].dt.date
            
        # Calculer la densité (pour heatmap)
        if 'latitude' in df.columns and 'longitude' in df.columns:
            df['density'] = 1
        
        return df
        
    except Exception as e:
        st.error(f"❌ Erreur de chargement : {str(e)}")
        st.exception(e)
        return None

# ============================================================================
# CHARGEMENT DES DONNÉES
# ============================================================================

# Header avec animation
st.markdown("""
<div class="main-header">
    <h1 style="font-size: 2.5rem; margin-bottom: 0.5rem;">🔥 SAFIR | DÉTECTIONS SATELLITAIRES</h1>
    <p style="font-size: 1.2rem; opacity: 0.9;">Analyse des incendies VIIRS - Sibérie 2021</p>
    <p style="font-size: 0.9rem; opacity: 0.7; margin-top: 1rem;">
    NOAA-20 & Suomi-NPP • Résolution 375m • 274,011 détections • Format Parquet optimisé
    </p>
</div>
""", unsafe_allow_html=True)

# Barre de progression pour le chargement
with st.spinner('🚀 Chargement des données optimisées...'):
    df = load_optimized_data()

if df is None:
    st.stop()

# ============================================================================
# FILTRES DANS LA PAGE PRINCIPALE
# ============================================================================

st.markdown("## 🔍 FILTRES")

filter_col1, filter_col2, filter_col3, filter_col4 = st.columns(4)

# Filtre par date
with filter_col1:
    if 'acq_datetime' in df.columns:
        min_date = df['acq_datetime'].min().date()
        max_date = df['acq_datetime'].max().date()
        
        date_range = st.date_input(
            "📅 Période",
            [min_date, max_date],
            min_value=min_date,
            max_value=max_date
        )
        
        if len(date_range) == 2:
            mask = (df['acq_datetime'].dt.date >= date_range[0]) & \
                   (df['acq_datetime'].dt.date <= date_range[1])
            df = df[mask]

# Filtre par confiance (HAUTE PAR DÉFAUT pour optimiser)
with filter_col2:
    confidence_options = ['Haute (h)', 'Nominale (n)', 'Faible (l)', 'Tous']
    confidence_filter = st.selectbox(
        "🎯 Confiance",
        confidence_options,
        index=0  # Haute confiance par défaut
    )
    
    if confidence_filter != "Tous":
        conf_value = confidence_filter.split(' ')[1].strip('()')
        df = df[df['confidence'] == conf_value]

# Filtre Jour/Nuit
with filter_col3:
    daynight_filter = st.selectbox(
        "🌓 Période",
        ["Tous", "Jour (D)", "Nuit (N)"]
    )
    
    if daynight_filter != "Tous":
        dn_value = 'D' if daynight_filter == "Jour (D)" else 'N'
        df = df[df['daynight'] == dn_value]

# Satellite
with filter_col4:
    if 'satellite' in df.columns:
        sat_options = ['Tous'] + sorted(df['satellite'].unique().tolist())
        sat_filter = st.selectbox("🛰️ Satellite", sat_options)
        
        if sat_filter != 'Tous':
            df = df[df['satellite'] == sat_filter]

# Filtres avancés (pliable)
with st.expander("🎛️ Filtres avancés (FRP, Luminosité)"):
    col_adv1, col_adv2 = st.columns(2)
    
    with col_adv1:
        frp_min = float(df['frp'].min())
        frp_max = float(df['frp'].max())
        
        if frp_min < frp_max:
            frp_range = st.slider(
                "💥 FRP (MW)",
                frp_min,
                frp_max,
                (frp_min, frp_max)
            )
            df = df[(df['frp'] >= frp_range[0]) & (df['frp'] <= frp_range[1])]
        else:
            st.info(f"💥 FRP unique : {frp_min:.2f} MW")
    
    with col_adv2:
        brightness_min = float(df['brightness'].min())
        brightness_max = float(df['brightness'].max())
        
        if brightness_min < brightness_max:
            brightness_range = st.slider(
                "💡 Luminosité (K)",
                brightness_min,
                brightness_max,
                (brightness_min, brightness_max)
            )
            df = df[(df['brightness'] >= brightness_range[0]) & 
                    (df['brightness'] <= brightness_range[1])]
        else:
            st.info(f"💡 Luminosité unique : {brightness_min:.1f} K")

# ============================================================================
# KPI DASHBOARD
# ============================================================================

st.markdown("## 📈 TABLEAU DE BORD SYNTHÉTIQUE")

# Calcul des métriques
total_fires = len(df)
mean_frp = df['frp'].mean()
max_frp = df['frp'].max()
total_frp = df['frp'].sum()
mean_brightness = df['brightness'].mean()
high_conf_count = len(df[df['confidence'] == 'h']) if 'confidence' in df.columns else 0
night_fires = len(df[df['daynight'] == 'N']) if 'daynight' in df.columns else 0

# Affichage des KPIs
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown("""
    <div class="metric-card">
        <div style="font-size: 2rem; font-weight: bold; color: #ee5a24;">{:,}</div>
        <div style="color: #666; font-size: 0.9rem;">🔥 INCENDIES DÉTECTÉS</div>
        <div style="margin-top: 0.5rem; font-size: 0.8rem; color: #888;">
            Dont {:,} de nuit • {:,} haute confiance
        </div>
    </div>
    """.format(total_fires, night_fires, high_conf_count), unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div class="metric-card">
        <div style="font-size: 2rem; font-weight: bold; color: #ee5a24;">{:.1f} MW</div>
        <div style="color: #666; font-size: 0.9rem;">💥 FRP TOTAL</div>
        <div style="margin-top: 0.5rem; font-size: 0.8rem; color: #888;">
            Moyenne: {:.1f} MW • Max: {:.1f} MW
        </div>
    </div>
    """.format(total_frp, mean_frp, max_frp), unsafe_allow_html=True)

with col3:
    st.markdown("""
    <div class="metric-card">
        <div style="font-size: 2rem; font-weight: bold; color: #ee5a24;">{:.1f}K</div>
        <div style="color: #666; font-size: 0.9rem;">💡 LUMINOSITÉ MOYENNE</div>
        <div style="margin-top: 0.5rem; font-size: 0.8rem; color: #888;">
            Min: {:.1f}K • Max: {:.1f}K
        </div>
    </div>
    """.format(mean_brightness, df['brightness'].min(), df['brightness'].max()), unsafe_allow_html=True)

with col4:
    if 'acq_datetime' in df.columns:
        date_range_str = f"{df['acq_datetime'].min().strftime('%d/%m')} - {df['acq_datetime'].max().strftime('%d/%m/%Y')}"
    else:
        date_range_str = "N/A"
    
    st.markdown(f"""
    <div class="metric-card">
        <div style="font-size: 1.8rem; font-weight: bold; color: #ee5a24;">{date_range_str}</div>
        <div style="color: #666; font-size: 0.9rem;">📅 PÉRIODE ANALYSÉE</div>
        <div style="margin-top: 0.5rem; font-size: 0.8rem; color: #888;">
            Données après filtres
        </div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("---")

# ============================================================================
# ONGLETS PRINCIPAUX
# ============================================================================

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "🗺️ CARTE INTERACTIVE", 
    "📊 ANALYSE SPATIALE", 
    "📈 ANALYSE TEMPORELLE",
    "🔍 ANALYSE STATISTIQUE",
    "📋 DONNÉES BRUTES"
])

# ============================================================================
# TAB 1 - CARTE INTERACTIVE
# ============================================================================

with tab1:
    st.subheader("🌍 CARTE INTERACTIVE DES INCENDIES")
    
    # Options de visualisation au-dessus de la carte
    opt_col1, opt_col2, opt_col3, opt_col4 = st.columns(4)
    
    with opt_col1:
        map_type = st.selectbox(
            "Type de visualisation",
            ["Heatmap", "Points colorés", "Cluster"],
            index=0  # Heatmap par défaut
        )
    
    with opt_col2:
        # Limites adaptées au type de visualisation
        if map_type == "Heatmap":
            max_sample = min(5000, len(df))
            default_sample = min(1000, len(df))
        elif map_type == "Cluster":
            max_sample = min(3000, len(df))
            default_sample = min(800, len(df))
        else:  # Points colorés
            max_sample = min(2000, len(df))
            default_sample = min(500, len(df))
        
        sample_size = st.slider(
            "Échantillon",
            min_value=100,
            max_value=max_sample,
            value=default_sample,
            step=100,
            help="⚠️ Plus de points = temps de chargement plus long"
        )
    
    with opt_col3:
        if map_type == "Points colorés":
            color_by = st.selectbox(
                "Couleur",
                ["FRP", "Luminosité", "Confiance", "Jour/Nuit"],
                index=0
            )
        else:
            color_by = "FRP"
    
    with opt_col4:
        if map_type == "Points colorés":
            size_by = st.selectbox(
                "Taille",
                ["FRP", "Luminosité", "Constante"],
                index=0
            )
        else:
            size_by = "FRP"
    
    # Échantillonnage intelligent des données
    if sample_size < len(df):
        # Échantillonnage stratifié pour garder les incendies importants
        if 'frp' in df.columns:
            # Garder les 20% plus intenses + échantillon aléatoire du reste
            top_percent = int(sample_size * 0.2)
            random_percent = sample_size - top_percent
            
            df_sorted = df.nlargest(top_percent, 'frp')
            df_remaining = df.drop(df_sorted.index)
            
            if len(df_remaining) > random_percent:
                df_random = df_remaining.sample(random_percent, random_state=42)
            else:
                df_random = df_remaining
            
            map_df = pd.concat([df_sorted, df_random]).reset_index(drop=True)
        else:
            map_df = df.sample(sample_size, random_state=42)
    else:
        map_df = df
    
    st.info(f"📍 Affichage de {len(map_df):,} points sur {len(df):,} ({len(map_df)/len(df)*100:.1f}%)")
    
    # Création de la carte
    center_lat = map_df['latitude'].mean()
    center_lon = map_df['longitude'].mean()
    
    m = folium.Map(
        location=[center_lat, center_lon],
        zoom_start=6,
        tiles='CartoDB positron',
        control_scale=True
    )
    
    # Ajouter une couche de tuiles satellite
    folium.TileLayer(
        'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',
        attr='Esri',
        name='Satellite',
        overlay=False,
        control=True
    ).add_to(m)
    
    # Visualisation par points colorés
    if map_type == "Points colorés":
        for idx, row in map_df.iterrows():
            # Déterminer la couleur
            if color_by == "FRP":
                color = get_color_by_frp(row['frp'])
            elif color_by == "Luminosité":
                color = get_color_by_brightness(row['brightness'])
            elif color_by == "Confiance":
                color = '#ef4444' if row['confidence'] == 'h' else '#f97316'
            else:  # Jour/Nuit
                color = '#fbbf24' if row['daynight'] == 'D' else '#1e40af'
            
            # Déterminer la taille
            if size_by == "FRP":
                radius = max(3, min(row['frp'], 15))
            elif size_by == "Luminosité":
                radius = max(3, min((row['brightness'] - 300) / 10, 15))
            else:
                radius = 5
            
            # Popup d'information
            popup_text = f"""
            <div style="font-family: Arial; max-width: 250px;">
                <h4 style="color: {color}; margin-bottom: 8px;">🔥 Incendie</h4>
                <hr style="margin: 5px 0;">
                <p><b>📌 Position:</b><br>
                {row['latitude']:.4f}°N, {row['longitude']:.4f}°E</p>
                <p><b>💥 FRP:</b> {row['frp']:.2f} MW</p>
                <p><b>💡 Luminosité:</b> {row['brightness']:.1f} K</p>
                <p><b>🎯 Confiance:</b> {'Haute' if row['confidence'] == 'h' else 'Nominale'}</p>
                <p><b>🌓 Période:</b> {'Jour' if row['daynight'] == 'D' else 'Nuit'}</p>
                <p><b>📅 Date:</b> {format_date(row.get('acq_date', 'N/A'))}</p>
                <p><b>🕐 Heure:</b> {format_time(row.get('acq_time', 0))}</p>
            </div>
            """
            
            folium.CircleMarker(
                location=[row['latitude'], row['longitude']],
                radius=radius,
                popup=folium.Popup(popup_text, max_width=300),
                color=color,
                fill=True,
                fillColor=color,
                fillOpacity=0.7,
                weight=1
            ).add_to(m)
    
    # Heatmap
    elif map_type == "Heatmap":
        heat_data = [[row['latitude'], row['longitude'], row['frp']] 
                    for _, row in map_df.iterrows()]
        HeatMap(heat_data, radius=15, blur=10, max_zoom=1).add_to(m)
    
    # Cluster
    elif map_type == "Cluster":
        marker_cluster = MarkerCluster(name="Incendies").add_to(m)
        
        for idx, row in map_df.iterrows():
            color = get_color_by_frp(row['frp'])
            
            popup_text = f"""
            <div style="font-family: Arial; max-width: 250px;">
                <h4 style="color: {color}; margin-bottom: 8px;">🔥 Incendie</h4>
                <hr style="margin: 5px 0;">
                <p><b>📌 Position:</b><br>
                {row['latitude']:.4f}°N, {row['longitude']:.4f}°E</p>
                <p><b>💥 FRP:</b> {row['frp']:.2f} MW</p>
                <p><b>💡 Luminosité:</b> {row['brightness']:.1f} K</p>
                <p><b>🎯 Confiance:</b> {'Haute' if row['confidence'] == 'h' else 'Nominale'}</p>
                <p><b>🌓 Période:</b> {'Jour' if row['daynight'] == 'D' else 'Nuit'}</p>
                <p><b>📅 Date:</b> {format_date(row.get('acq_date', 'N/A'))}</p>
                <p><b>🕐 Heure:</b> {format_time(row.get('acq_time', 0))}</p>
            </div>
            """
            
            folium.CircleMarker(
                location=[row['latitude'], row['longitude']],
                radius=5,
                popup=folium.Popup(popup_text, max_width=300),
                color=color,
                fill=True,
                fillColor=color,
                fillOpacity=0.7,
                weight=1
            ).add_to(marker_cluster)
    
    # Contrôles de la carte
    folium.LayerControl().add_to(m)
    
    # Afficher la carte
    folium_static(m, width=1200, height=600)
    
    # Statistiques de la carte
    st.markdown("---")
    col_stats1, col_stats2, col_stats3 = st.columns(3)
    with col_stats1:
        st.metric("Points affichés", f"{len(map_df):,}")
    with col_stats2:
        st.metric("Zone couverte", 
                 f"{(map_df['latitude'].max()-map_df['latitude'].min()):.1f}° lat × {(map_df['longitude'].max()-map_df['longitude'].min()):.1f}° lon")
    with col_stats3:
        st.metric("FRP moyen", f"{map_df['frp'].mean():.2f} MW")

# ============================================================================
# TAB 2 - ANALYSE SPATIALE
# ============================================================================

with tab2:
    st.subheader("📍 ANALYSE SPATIALE DES INCENDIES")
    
    col_spat1, col_spat2 = st.columns(2)
    
    with col_spat1:
        # Carte de densité Plotly
        st.markdown("### 🗺️ Carte de Densité")
        fig_density = px.density_mapbox(
            df,
            lat='latitude',
            lon='longitude',
            z='frp',
            radius=15,
            center=dict(lat=df['latitude'].mean(), lon=df['longitude'].mean()),
            zoom=5,
            mapbox_style="carto-positron",
            color_continuous_scale='YlOrRd',
            labels={'frp': 'FRP (MW)'},
            hover_data=['brightness', 'confidence']
        )
        fig_density.update_layout(height=500, margin=dict(l=0, r=0, t=30, b=0))
        st.plotly_chart(fig_density, use_container_width=True)
    
    with col_spat2:
        # Distribution spatiale
        st.markdown("### 📍 Distribution Spatiale")
        
        # Grille de densité
        fig_scatter = px.scatter(
            df,
            x='longitude',
            y='latitude',
            color='frp',
            size='frp',
            color_continuous_scale='YlOrRd',
            hover_name='frp',
            hover_data=['brightness', 'confidence', 'daynight'],
            labels={
                'longitude': 'Longitude',
                'latitude': 'Latitude',
                'frp': 'FRP (MW)'
            }
        )
        fig_scatter.update_layout(
            height=500,
            title="Distribution géographique des incendies",
            xaxis_title="Longitude",
            yaxis_title="Latitude"
        )
        st.plotly_chart(fig_scatter, use_container_width=True)
    
    # Analyse par quadrant
    st.markdown("### 🧭 Analyse par Quadrants")
    
    # Diviser la zone en quadrants
    lat_mid = df['latitude'].mean()
    lon_mid = df['longitude'].mean()
    
    df['quadrant'] = pd.cut(df['latitude'], bins=5, labels=['S-Sud', 'Sud', 'Centre', 'Nord', 'N-Nord'])
    df['sector'] = pd.cut(df['longitude'], bins=5, labels=['O-Ouest', 'Ouest', 'Centre', 'Est', 'E-Est'])
    
    col_quad1, col_quad2 = st.columns(2)
    
    with col_quad1:
        # Heatmap des quadrants
        pivot_table = df.pivot_table(
            values='frp',
            index='quadrant',
            columns='sector',
            aggfunc='mean'
        ).fillna(0)
        
        fig_heatmap = px.imshow(
            pivot_table,
            text_auto='.1f',
            aspect='auto',
            color_continuous_scale='YlOrRd',
            title='FRP moyen par secteur géographique'
        )
        fig_heatmap.update_layout(height=400)
        st.plotly_chart(fig_heatmap, use_container_width=True)
    
    with col_quad2:
        # Top 10 des zones les plus actives
        st.markdown("#### 🏆 Top 10 Zones d'Activité")
        
        # Regrouper par zone (arrondi à 0.1 degré)
        df['lat_rounded'] = (df['latitude'] * 10).round() / 10
        df['lon_rounded'] = (df['longitude'] * 10).round() / 10
        
        hotspots = df.groupby(['lat_rounded', 'lon_rounded']).agg({
            'frp': ['count', 'sum', 'mean'],
            'brightness': 'mean'
        }).round(2)
        
        hotspots.columns = ['count', 'frp_sum', 'frp_mean', 'brightness_mean']
        hotspots = hotspots.sort_values('count', ascending=False).head(10)
        
        # Afficher le DataFrame avec mise en forme
        st.dataframe(
            hotspots.style.background_gradient(cmap='YlOrRd', subset=['count'])
                       .background_gradient(cmap='Reds', subset=['frp_sum'])
                       .format({'frp_mean': '{:.1f}', 'brightness_mean': '{:.1f}'}),
            height=400,
            use_container_width=True
        )

# ============================================================================
# TAB 3 - ANALYSE TEMPORELLE
# ============================================================================

with tab3:
    st.subheader("📅 ANALYSE TEMPORELLE DES INCENDIES")
    
    if 'acq_datetime' in df.columns:
        # Évolution quotidienne
        st.markdown("### 📈 Évolution Quotidienne")
        
        daily_stats = df.groupby(df['acq_datetime'].dt.date).agg({
            'frp': ['count', 'sum', 'mean'],
            'brightness': 'mean'
        }).round(2)
        
        daily_stats.columns = ['nombre_incendies', 'frp_total', 'frp_moyen', 'luminosite_moyenne']
        
        col_time1, col_time2 = st.columns(2)
        
        with col_time1:
            # Graphique du nombre d'incendies
            fig_daily_count = px.line(
                daily_stats.reset_index(),
                x='acq_datetime',
                y='nombre_incendies',
                markers=True,
                title='Nombre d\'incendies par jour',
                labels={'acq_datetime': 'Date', 'nombre_incendies': 'Nombre d\'incendies'}
            )
            fig_daily_count.update_layout(height=400)
            st.plotly_chart(fig_daily_count, use_container_width=True)
        
        with col_time2:
            # Graphique du FRP total
            fig_daily_frp = px.bar(
                daily_stats.reset_index(),
                x='acq_datetime',
                y='frp_total',
                title='FRP total par jour (MW)',
                labels={'acq_datetime': 'Date', 'frp_total': 'FRP total (MW)'},
                color='frp_total',
                color_continuous_scale='YlOrRd'
            )
            fig_daily_frp.update_layout(height=400)
            st.plotly_chart(fig_daily_frp, use_container_width=True)
        
        # Analyse horaire
        st.markdown("### 🕐 Distribution Horaire")
        
        if 'hour' in df.columns:
            hourly_stats = df.groupby('hour').agg({
                'frp': ['count', 'mean'],
                'brightness': 'mean'
            }).round(2)
            
            hourly_stats.columns = ['nombre_incendies', 'frp_moyen', 'luminosite_moyenne']
            
            fig_hourly = px.line(
                hourly_stats.reset_index(),
                x='hour',
                y='nombre_incendies',
                markers=True,
                title='Distribution horaire des incendies',
                labels={'hour': 'Heure de la journée', 'nombre_incendies': 'Nombre d\'incendies'}
            )
            fig_hourly.update_layout(height=400, xaxis=dict(tickmode='linear', dtick=1))
            st.plotly_chart(fig_hourly, use_container_width=True)
        
        # Analyse par jour de la semaine
        st.markdown("### 📅 Analyse par Jour de la Semaine")
        
        if 'day_of_week' in df.columns:
            weekday_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
            df['day_of_week'] = pd.Categorical(df['day_of_week'], categories=weekday_order, ordered=True)
            
            weekly_stats = df.groupby('day_of_week').agg({
                'frp': ['count', 'mean'],
                'brightness': 'mean'
            }).round(2)
            
            weekly_stats.columns = ['nombre_incendies', 'frp_moyen', 'luminosite_moyenne']
            
            fig_weekly = px.bar(
                weekly_stats.reset_index(),
                x='day_of_week',
                y='nombre_incendies',
                title='Nombre d\'incendies par jour de la semaine',
                labels={'day_of_week': 'Jour', 'nombre_incendies': 'Nombre d\'incendies'},
                color='nombre_incendies',
                color_continuous_scale='YlOrRd'
            )
            fig_weekly.update_layout(height=400, xaxis_title="", yaxis_title="Nombre d'incendies")
            st.plotly_chart(fig_weekly, use_container_width=True)
    else:
        st.warning("⚠️ Les données temporelles ne sont pas disponibles")

# ============================================================================
# TAB 4 - ANALYSE STATISTIQUE
# ============================================================================

with tab4:
    st.subheader("📊 ANALYSE STATISTIQUE AVANCÉE")
    
    col_stat1, col_stat2 = st.columns(2)
    
    with col_stat1:
        # Distribution FRP
        st.markdown("#### 📊 Distribution du FRP")
        
        fig_frp_dist = px.histogram(
            df,
            x='frp',
            nbins=30,
            title='Distribution de la Puissance Radiative (FRP)',
            labels={'frp': 'FRP (MW)', 'count': 'Nombre'},
            color_discrete_sequence=['#ee5a24'],
            marginal='box'
        )
        fig_frp_dist.update_layout(height=400)
        st.plotly_chart(fig_frp_dist, use_container_width=True)
        
        # Statistiques descriptives FRP
        st.markdown("**Statistiques FRP :**")
        frp_stats = df['frp'].describe().round(2)
        st.dataframe(frp_stats, use_container_width=True)
    
    with col_stat2:
        # Distribution luminosité
        st.markdown("#### 💡 Distribution de la Luminosité")
        
        fig_bright_dist = px.histogram(
            df,
            x='brightness',
            nbins=30,
            title='Distribution de la Luminosité',
            labels={'brightness': 'Luminosité (K)', 'count': 'Nombre'},
            color_discrete_sequence=['#3b82f6'],
            marginal='violin'
        )
        fig_bright_dist.update_layout(height=400)
        st.plotly_chart(fig_bright_dist, use_container_width=True)
        
        # Statistiques descriptives luminosité
        st.markdown("**Statistiques Luminosité :**")
        bright_stats = df['brightness'].describe().round(2)
        st.dataframe(bright_stats, use_container_width=True)
    
    # Corrélations
    st.markdown("### 🔗 MATRICE DE CORRÉLATION")
    
    # Sélectionner les colonnes numériques
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    
    if len(numeric_cols) > 1:
        corr_matrix = df[numeric_cols].corr()
        
        fig_corr = px.imshow(
            corr_matrix,
            text_auto='.2f',
            aspect='auto',
            color_continuous_scale='RdBu',
            title='Corrélations entre variables numériques'
        )
        fig_corr.update_layout(height=500)
        st.plotly_chart(fig_corr, use_container_width=True)
    
    # Scatter plot FRP vs Luminosité
    st.markdown("### 📈 FRP vs LUMINOSITÉ")
    
    fig_scatter_frp = px.scatter(
        df,
        x='brightness',
        y='frp',
        color='confidence',
        size='frp',
        hover_data=['latitude', 'longitude', 'daynight'],
        title='Relation entre Luminosité et FRP',
        labels={
            'brightness': 'Luminosité (K)',
            'frp': 'FRP (MW)',
            'confidence': 'Confiance'
        },
        color_discrete_map={'h': '#ef4444', 'n': '#f97316'}
    )
    fig_scatter_frp.update_layout(height=500)
    st.plotly_chart(fig_scatter_frp, use_container_width=True)
    
    # Analyse par catégorie
    st.markdown("### 📋 ANALYSE PAR CATÉGORIES")
    
    col_cat1, col_cat2 = st.columns(2)
    
    with col_cat1:
        # Par confiance
        if 'confidence' in df.columns:
            conf_analysis = df.groupby('confidence').agg({
                'frp': ['count', 'mean', 'std'],
                'brightness': 'mean'
            }).round(2)
            
            st.markdown("**Par niveau de confiance :**")
            st.dataframe(conf_analysis, use_container_width=True)
    
    with col_cat2:
        # Jour/Nuit
        if 'daynight' in df.columns:
            daynight_analysis = df.groupby('daynight').agg({
                'frp': ['count', 'mean', 'max'],
                'brightness': 'mean'
            }).round(2)
            
            st.markdown("**Comparaison Jour/Nuit :**")
            st.dataframe(daynight_analysis, use_container_width=True)

# ============================================================================
# TAB 5 - DONNÉES BRUTES (SECTION CORRIGÉE)
# ============================================================================

with tab5:
    st.subheader("📋 DONNÉES BRUTES ET EXPORT")
    
    # Informations sur le dataset
    st.markdown(f"""
    **📊 Informations sur le dataset :**
    - **Nombre total d'incendies :** {len(df):,}
    - **Période couverte :** {df['acq_datetime'].min().strftime('%d/%m/%Y') if 'acq_datetime' in df.columns else 'N/A'} au {df['acq_datetime'].max().strftime('%d/%m/%Y') if 'acq_datetime' in df.columns else 'N/A'}
    - **Nombre de colonnes :** {len(df.columns)}
    - **Mémoire utilisée :** {df.memory_usage(deep=True).sum() / 1024 / 1024:.1f} MB
    """)
    
    # Options d'affichage
    col_data1, col_data2, col_data3 = st.columns(3)
    
    with col_data1:
        rows_to_show = st.slider("Nombre de lignes", 10, 1000, 100, 10)
    
    with col_data2:
        sort_column = st.selectbox("Trier par", df.columns.tolist(), index=0)
    
    with col_data3:
        sort_order = st.radio("Ordre", ["Descendant", "Ascendant"], horizontal=True)
    
    # Filtrer les colonnes à afficher
    default_cols = ['latitude', 'longitude', 'brightness', 'frp', 'confidence', 
                   'acq_date', 'acq_time', 'daynight', 'bright_t31']
    available_cols = [col for col in default_cols if col in df.columns]
    
    display_cols = st.multiselect(
        "Colonnes à afficher",
        df.columns.tolist(),
        default=available_cols
    )
    
    # Trier les données
    sorted_df = df.sort_values(
        by=sort_column,
        ascending=(sort_order == "Ascendant")
    )
    
    # Boutons d'export
    col_export1, col_export2, col_export3 = st.columns(3)
    
    with col_export1:
        # Export CSV
        csv_data = sorted_df.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📥 Télécharger CSV",
            data=csv_data,
            file_name=f'incendies_export_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv',
            mime='text/csv',
            help="Export au format CSV"
        )
    
    with col_export2:
        # Export JSON
        json_data = sorted_df.to_json(orient='records', indent=2)
        st.download_button(
            label="📥 Télécharger JSON",
            data=json_data,
            file_name=f'incendies_export_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json',
            mime='application/json',
            help="Export au format JSON"
        )
    
    with col_export3:
        # Export Parquet
        parquet_buffer = sorted_df.to_parquet(index=False)
        st.download_button(
            label="📥 Télécharger Parquet",
            data=parquet_buffer,
            file_name=f'incendies_export_{datetime.now().strftime("%Y%m%d_%H%M%S")}.parquet',
            mime='application/octet-stream',
            help="Export au format Parquet optimisé"
        )
    
    # Affichage du dataframe
    st.markdown("### 📄 Aperçu des Données")
    
    st.dataframe(
        sorted_df[display_cols].head(rows_to_show).style.background_gradient(
            subset=['frp'], cmap='YlOrRd'
        ).background_gradient(
            subset=['brightness'], cmap='Blues'
        ).format({
            'latitude': '{:.4f}',
            'longitude': '{:.4f}',
            'brightness': '{:.1f}',
            'frp': '{:.2f}',
            'bright_t31': '{:.2f}'
        }),
        height=600,
        use_container_width=True
    )
    
    # Statistiques descriptives complètes
    with st.expander("📊 Statistiques descriptives complètes"):
        st.dataframe(df.describe().round(2), use_container_width=True)
    
    # CORRECTION ICI : Informations sur les types
    with st.expander("🔧 Informations techniques"):
        col_info1, col_info2 = st.columns(2)
        
        with col_info1:
            st.markdown("**Types de données :**")
            # CORRIGÉ : Conversion en listes
            dtype_info = pd.DataFrame({
                'Colonne': df.columns.tolist(),
                'Type': df.dtypes.astype(str).tolist(),
                'Valeurs uniques': df.nunique().tolist(),
                'Valeurs nulles': df.isnull().sum().tolist()
            })
            st.dataframe(dtype_info, height=300, use_container_width=True)
        
        with col_info2:
            st.markdown("**Mémoire par colonne :**")
            # CORRIGÉ : Conversion en listes et exclusion de l'index
            memory_usage = df.memory_usage(deep=True, index=False) / 1024 / 1024
            
            memory_info = pd.DataFrame({
                'Colonne': df.columns.tolist(),
                'Mémoire (MB)': memory_usage.round(3).tolist()
            }).sort_values('Mémoire (MB)', ascending=False)
            
            st.dataframe(memory_info, height=300, use_container_width=True)

# ============================================================================
# FOOTER ET INFORMATIONS
# ============================================================================

st.markdown("---")

# Informations sur les performances
with st.expander("⚡ Informations de performance"):
    try:
        import psutil
        process = psutil.Process()
        memory_usage = process.memory_info().rss / 1024 / 1024
        
        col_perf1, col_perf2, col_perf3 = st.columns(3)
        
        with col_perf1:
            st.metric("Mémoire utilisée", f"{memory_usage:.1f} MB")
        
        with col_perf2:
            st.metric("Incendies chargés", f"{len(df):,}")
        
        with col_perf3:
            st.metric("Colonnes", len(df.columns))
    except:
        st.info("Impossible de charger les informations de performance")

# Footer
st.markdown("""
<div style='text-align: center; color: #64748b; padding: 2rem;'>
    <p style='font-size: 0.9rem; margin-bottom: 0.5rem;'>
        <b>🔥 Dashboard d'Analyse des Incendies VIIRS</b>
    </p>
    <p style='font-size: 0.8rem; opacity: 0.7; margin-bottom: 0.5rem;'>
        Données optimisées au format Parquet • Chargement ultra-rapide • Visualisations interactives
    </p>
    <p style='font-size: 0.7rem; opacity: 0.5;'>
        Satellite: NOAA-20 VIIRS • Résolution: 375m • Données: NASA FIRMS • Interface: Streamlit
    </p>
</div>
""", unsafe_allow_html=True)

# ============================================================================
# SCRIPT D'AUTOMATISATION (dans la sidebar)
# ============================================================================

with st.sidebar.expander("⚙️ Outils avancés"):
    st.markdown("**Optimisation des données**")
    
    if st.button("🔄 Vérifier l'optimisation"):
        try:
            original_size = os.path.getsize('incendies/fire_archive_J1V-C2_705979.csv') if os.path.exists('incendies/fire_archive_J1V-C2_705979.csv') else 0
            optimized_size = os.path.getsize('fire_archive_J1V-C2_705979_optimized.parquet') if os.path.exists('fire_archive_J1V-C2_705979_optimized.parquet') else 0
            
            if original_size > 0 and optimized_size > 0:
                reduction = ((original_size - optimized_size) / original_size) * 100
                st.success(f"✅ Optimisation active : {reduction:.1f}% de réduction")
            else:
                st.warning("⚠️ Les fichiers optimisés ne sont pas trouvés")
        except:
            st.warning("⚠️ Impossible de vérifier l'optimisation")
    
    if st.button("🗑️ Nettoyer le cache"):
        try:
            st.cache_data.clear()
            st.success("Cache nettoyé avec succès !")
        except:
            st.warning("⚠️ Impossible de nettoyer le cache")