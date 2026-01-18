import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import folium
from streamlit_folium import folium_static
from folium.plugins import HeatMap
import os
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# Configuration de la page
st.set_page_config(
    page_title="SAFIR | Analyse Croisée Météo × Incendies",
    page_icon="🔬",
    layout="wide"
)

# ============================================================================
# STYLE CSS PROFESSIONNEL SAFIR
# ============================================================================

st.markdown("""
<style>
    /* Header principal */
    .main-header {
        background: linear-gradient(135deg, #1e3a8a 0%, #dc2626 50%, #ea580c 100%);
        padding: 2.5rem;
        border-radius: 15px;
        color: white;
        margin-bottom: 2rem;
        box-shadow: 0 10px 30px rgba(30, 58, 138, 0.3);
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
    
    /* Onglets */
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
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #dc2626 0%, #ea580c 100%);
        color: white !important;
    }
    
    /* Alertes de risque */
    .alert-high {
        background: linear-gradient(135deg, #dc2626 0%, #991b1b 100%);
        color: white;
        padding: 1rem;
        border-radius: 10px;
        margin: 0.5rem 0;
    }
    
    .alert-medium {
        background: linear-gradient(135deg, #ea580c 0%, #c2410c 100%);
        color: white;
        padding: 1rem;
        border-radius: 10px;
        margin: 0.5rem 0;
    }
    
    .alert-low {
        background: linear-gradient(135deg, #10b981 0%, #059669 100%);
        color: white;
        padding: 1rem;
        border-radius: 10px;
        margin: 0.5rem 0;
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
# CHARGEMENT DES DONNÉES
# ============================================================================

@st.cache_data(ttl=3600, show_spinner="🔥 Chargement incendies...")
def load_fire_data():
    """Charge les données d'incendies depuis Parquet"""
    try:
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        data_dir = os.path.join(base_dir, 'data', 'processed', 'incendies')
        
        files_to_load = [
            ('fire_archive_J1V-C2_705979', 'J1'),
            ('fire_archive_SV-C2_705980', 'SV')
        ]
        
        dfs = []
        for file_base, satellite in files_to_load:
            parquet_file = os.path.join(data_dir, f"{file_base}.parquet")
            csv_file = os.path.join(data_dir, f"{file_base}.csv")
            
            if os.path.exists(parquet_file):
                df_temp = pd.read_parquet(parquet_file)
            elif os.path.exists(csv_file):
                df_temp = pd.read_csv(csv_file)
            else:
                continue
            
            df_temp['satellite'] = satellite
            dfs.append(df_temp)
        
        if not dfs:
            return None
        
        df = pd.concat(dfs, ignore_index=True)
        
        # Créer acq_datetime
        if 'acq_datetime' not in df.columns:
            if 'acq_date' in df.columns and 'acq_time' in df.columns:
                df['acq_datetime'] = pd.to_datetime(
                    df['acq_date'].astype(str) + ' ' + df['acq_time'].astype(str).str.zfill(4),
                    format='%Y-%m-%d %H%M',
                    errors='coerce'
                )
        
        # Filtrer uniquement avril-septembre
        df['acq_datetime'] = pd.to_datetime(df['acq_datetime'])
        df = df[(df['acq_datetime'].dt.month >= 4) & (df['acq_datetime'].dt.month <= 9)]
        
        return df
        
    except Exception as e:
        st.error(f"❌ Erreur chargement incendies: {str(e)}")
        return None

@st.cache_data(ttl=3600, show_spinner="🌡️ Chargement météo...")
def load_meteo_data():
    """Charge les données météo depuis Parquet"""
    try:
        from utils.data_loader import load_data as load_parquet_data
        
        df = load_parquet_data('donnees_quotidiennes_avril_septembre', 'data/processed')
        
        # Convertir dates
        if 'valid_time' not in df.columns:
            if 'time' in df.columns:
                df['valid_time'] = pd.to_datetime(df['time'], errors='coerce')
            elif 'date' in df.columns:
                df['valid_time'] = pd.to_datetime(df['date'], errors='coerce')
        
        # Conversions d'unités
        temp_cols = [col for col in df.columns if any(x in col.lower() for x in ['t2m', 'd2m', 'skt'])]
        for col in temp_cols:
            if col in df.columns and df[col].max() > 200:
                df[col] = df[col] - 273.15
        
        if 'sp' in df.columns and df['sp'].mean() > 10000:
            df['sp'] = df['sp'] / 100
        
        if 'tp' in df.columns and df['tp'].max() < 1:
            df['tp'] = df['tp'] * 1000
        
        return df
        
    except Exception as e:
        st.error(f"❌ Erreur chargement météo: {str(e)}")
        return None

@st.cache_data(ttl=3600)
def merge_fire_meteo(_df_fire, _df_meteo):
    """Fusionne les données incendies et météo par date"""
    try:
        # Préparer les données incendies
        df_fire = _df_fire.copy()
        df_fire['date'] = df_fire['acq_datetime'].dt.date
        
        # Préparer les données météo
        df_meteo = _df_meteo.copy()
        df_meteo['date'] = pd.to_datetime(df_meteo['valid_time']).dt.date
        
        # Agréger les incendies par jour
        fire_daily = df_fire.groupby('date').agg({
            'frp': ['count', 'mean', 'sum', 'max'],
            'brightness': ['mean', 'max'],
            'latitude': 'mean',
            'longitude': 'mean'
        }).reset_index()
        
        fire_daily.columns = ['date', 'fire_count', 'frp_mean', 'frp_sum', 'frp_max', 
                              'brightness_mean', 'brightness_max', 'lat_center', 'lon_center']
        
        # Fusionner
        merged = pd.merge(fire_daily, df_meteo, on='date', how='inner')
        
        return merged
        
    except Exception as e:
        st.error(f"❌ Erreur fusion données: {str(e)}")
        return None

# ============================================================================
# HEADER
# ============================================================================

st.markdown("""
<div class="main-header">
    <h1 style="font-size: 2.5rem; margin-bottom: 0.5rem;">🔬 SAFIR | ANALYSE CROISÉE</h1>
    <p style="font-size: 1.2rem; opacity: 0.9;">Relations Météo × Incendies - Sibérie 2021</p>
    <p style="font-size: 0.9rem; opacity: 0.7; margin-top: 1rem;">
    Corrélations multivariées • Conditions critiques • Overlay spatial-temporel
    </p>
</div>
""", unsafe_allow_html=True)

# Chargement des données
with st.spinner('🚀 Chargement des données...'):
    df_fire = load_fire_data()
    df_meteo = load_meteo_data()

if df_fire is None or df_meteo is None:
    st.error("❌ Impossible de charger les données")
    st.stop()

# Fusion des données
df_merged = merge_fire_meteo(df_fire, df_meteo)

if df_merged is None:
    st.error("❌ Impossible de fusionner les données")
    st.stop()

# ============================================================================
# MÉTRIQUES GLOBALES
# ============================================================================

st.subheader("📊 Vue d'ensemble")

col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    st.metric("🔥 Incendies", f"{len(df_fire):,}")
with col2:
    st.metric("📅 Jours analysés", f"{len(df_merged):,}")
with col3:
    temp_moy = df_merged['t2m'].mean() if 't2m' in df_merged.columns else 0
    st.metric("🌡️ Temp. moyenne", f"{temp_moy:.1f}°C")
with col4:
    frp_total = df_merged['frp_sum'].sum()
    st.metric("💥 FRP total", f"{frp_total:.0f} MW")
with col5:
    jour_max = df_merged.loc[df_merged['fire_count'].idxmax(), 'date']
    st.metric("🔥 Pic incendies", f"{jour_max.strftime('%d/%m')}")

st.markdown("---")

# ============================================================================
# ONGLETS PRINCIPAUX
# ============================================================================

tab1, tab2, tab3, tab4 = st.tabs([
    "🗺️ OVERLAY SPATIAL",
    "📊 CORRÉLATIONS",
    "⚠️ CONDITIONS CRITIQUES",
    "📈 ÉVOLUTION TEMPORELLE"
])

# ============================================================================
# TAB 1: OVERLAY SPATIAL
# ============================================================================

with tab1:
    st.subheader("🗺️ Overlay Météo × Incendies")
    
    col_map1, col_map2 = st.columns([3, 1])
    
    with col_map2:
        st.markdown("### ⚙️ Configuration")
        
        # Sélection de date
        dates_dispo = sorted(df_merged['date'].unique())
        date_selected = st.select_slider(
            "📅 Date",
            options=dates_dispo,
            value=dates_dispo[len(dates_dispo)//2],
            format_func=lambda x: x.strftime('%d/%m/%Y')
        )
        
        # Variable météo à afficher
        meteo_vars = {
            't2m': 'Température 2m (°C)',
            'u10': 'Vent U (m/s)',
            'v10': 'Vent V (m/s)',
            'tp': 'Précipitations (mm)',
            'swvl1': 'Humidité sol (%)'
        }
        
        var_selected = st.selectbox(
            "🌡️ Variable météo",
            options=[k for k in meteo_vars.keys() if k in df_meteo.columns],
            format_func=lambda x: meteo_vars.get(x, x)
        )
        
        # Échantillon incendies
        max_fires = st.slider(
            "🔥 Max incendies",
            100, 2000, 500, 100
        )
    
    with col_map1:
        # Filtrer données du jour
        df_fire_day = df_fire[df_fire['acq_datetime'].dt.date == date_selected]
        
        if len(df_fire_day) > max_fires:
            df_fire_day = df_fire_day.nlargest(max_fires, 'frp')
        
        # Info
        st.info(f"📍 {len(df_fire_day)} incendies le {date_selected.strftime('%d/%m/%Y')}")
        
        # Créer la carte
        if len(df_fire_day) > 0:
            center_lat = df_fire_day['latitude'].mean()
            center_lon = df_fire_day['longitude'].mean()
        else:
            center_lat, center_lon = 62.0, 129.0
        
        m = folium.Map(
            location=[center_lat, center_lon],
            zoom_start=5,
            tiles='CartoDB positron'
        )
        
        # Ajouter les incendies
        for _, row in df_fire_day.iterrows():
            folium.CircleMarker(
                location=[row['latitude'], row['longitude']],
                radius=row['frp'] / 3,
                color='red',
                fill=True,
                fillColor='red',
                fillOpacity=0.6,
                popup=f"FRP: {row['frp']:.1f} MW<br>Brightness: {row['brightness']:.0f}K"
            ).add_to(m)
        
        # Afficher valeur météo du jour
        if var_selected in df_merged.columns:
            meteo_val = df_merged[df_merged['date'] == date_selected][var_selected].values
            if len(meteo_val) > 0:
                st.metric(
                    f"🌡️ {meteo_vars[var_selected]}",
                    f"{meteo_val[0]:.1f}"
                )
        
        folium_static(m, width=900, height=600)

# ============================================================================
# TAB 2: CORRÉLATIONS
# ============================================================================

with tab2:
    st.subheader("📊 Analyse de Corrélations")
    
    # Sélection de variables
    col_corr1, col_corr2 = st.columns(2)
    
    with col_corr1:
        meteo_var = st.selectbox(
            "🌡️ Variable météo",
            options=['t2m', 'u10', 'v10', 'tp', 'sp', 'swvl1', 'd2m'],
            format_func=lambda x: {
                't2m': 'Température 2m (°C)',
                'u10': 'Vent U (m/s)',
                'v10': 'Vent V (m/s)',
                'tp': 'Précipitations (mm)',
                'sp': 'Pression (hPa)',
                'swvl1': 'Humidité sol',
                'd2m': 'Point de rosée (°C)'
            }.get(x, x),
            key='meteo_corr'
        )
    
    with col_corr2:
        fire_var = st.selectbox(
            "🔥 Variable incendie",
            options=['fire_count', 'frp_mean', 'frp_sum', 'frp_max', 'brightness_mean'],
            format_func=lambda x: {
                'fire_count': 'Nombre d\'incendies',
                'frp_mean': 'FRP moyen (MW)',
                'frp_sum': 'FRP total (MW)',
                'frp_max': 'FRP max (MW)',
                'brightness_mean': 'Luminosité moyenne (K)'
            }.get(x, x),
            key='fire_corr'
        )
    
    if meteo_var in df_merged.columns and fire_var in df_merged.columns:
        # Calcul de la corrélation
        correlation = df_merged[[meteo_var, fire_var]].corr().iloc[0, 1]
        
        col_res1, col_res2, col_res3 = st.columns(3)
        
        with col_res1:
            st.metric("📈 Corrélation", f"{correlation:.3f}")
        with col_res2:
            st.metric("🔢 N° points", f"{len(df_merged):,}")
        with col_res3:
            strength = "Forte" if abs(correlation) > 0.7 else "Moyenne" if abs(correlation) > 0.4 else "Faible"
            st.metric("💪 Force", strength)
        
        # Scatter plot
        fig = px.scatter(
            df_merged,
            x=meteo_var,
            y=fire_var,
            trendline="ols",
            title=f"Corrélation: {correlation:.3f}",
            labels={
                meteo_var: meteo_vars.get(meteo_var, meteo_var),
                fire_var: {
                    'fire_count': 'Nombre d\'incendies',
                    'frp_mean': 'FRP moyen (MW)',
                    'frp_sum': 'FRP total (MW)',
                    'frp_max': 'FRP max (MW)',
                    'brightness_mean': 'Luminosité moyenne (K)'
                }.get(fire_var, fire_var)
            },
            color='fire_count',
            color_continuous_scale='YlOrRd',
            height=500
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Matrice de corrélation
        st.markdown("---")
        st.subheader("🔗 Matrice de corrélations complète")
        
        corr_cols = ['fire_count', 'frp_mean', 'frp_sum', 'frp_max']
        meteo_cols = [c for c in ['t2m', 'u10', 'v10', 'tp', 'sp', 'swvl1'] if c in df_merged.columns]
        
        all_cols = corr_cols + meteo_cols
        corr_matrix = df_merged[all_cols].corr()
        
        # Filtrer seulement corrélations fire vs météo
        corr_fire_meteo = corr_matrix.loc[corr_cols, meteo_cols]
        
        fig_heatmap = px.imshow(
            corr_fire_meteo,
            text_auto='.2f',
            aspect='auto',
            color_continuous_scale='RdBu_r',
            zmin=-1,
            zmax=1,
            title="Corrélations: Variables Incendies × Météo"
        )
        fig_heatmap.update_layout(height=400)
        
        st.plotly_chart(fig_heatmap, use_container_width=True)

# ============================================================================
# TAB 3: CONDITIONS CRITIQUES
# ============================================================================

with tab3:
    st.subheader("⚠️ Identification des Conditions Critiques")
    
    st.markdown("""
    **Analyse des seuils météorologiques favorisant les incendies**
    
    Les conditions critiques sont identifiées en comparant les jours avec forte activité incendie
    vs faible activité.
    """)
    
    # Définir seuils de risque
    col_seuil1, col_seuil2, col_seuil3 = st.columns(3)
    
    with col_seuil1:
        temp_threshold = st.slider("🌡️ Température critique (°C)", 15, 35, 25)
    with col_seuil2:
        wind_threshold = st.slider("💨 Vitesse vent critique (m/s)", 3, 15, 8)
    with col_seuil3:
        humidity_threshold = st.slider("💧 Humidité sol critique", 0.0, 0.5, 0.2, 0.05)
    
    # Calculer vitesse du vent
    if 'u10' in df_merged.columns and 'v10' in df_merged.columns:
        df_merged['wind_speed'] = np.sqrt(df_merged['u10']**2 + df_merged['v10']**2)
    
    # Classifier les jours
    df_merged['risk_level'] = 'Faible'
    
    if 't2m' in df_merged.columns:
        high_temp = df_merged['t2m'] > temp_threshold
    else:
        high_temp = False
    
    if 'wind_speed' in df_merged.columns:
        high_wind = df_merged['wind_speed'] > wind_threshold
    else:
        high_wind = False
    
    if 'swvl1' in df_merged.columns:
        low_humidity = df_merged['swvl1'] < humidity_threshold
    else:
        low_humidity = False
    
    # Risque moyen: 1 condition
    df_merged.loc[high_temp | high_wind | low_humidity, 'risk_level'] = 'Moyen'
    
    # Risque élevé: 2+ conditions
    conditions_met = high_temp.astype(int) + high_wind.astype(int) + low_humidity.astype(int)
    df_merged.loc[conditions_met >= 2, 'risk_level'] = 'Élevé'
    
    # Statistiques par niveau de risque
    st.markdown("### 📊 Statistiques par Niveau de Risque")
    
    risk_stats = df_merged.groupby('risk_level').agg({
        'fire_count': ['count', 'mean', 'sum'],
        'frp_sum': 'sum'
    }).round(1)
    
    col_risk1, col_risk2, col_risk3 = st.columns(3)
    
    risk_levels = ['Faible', 'Moyen', 'Élevé']
    risk_colors = ['#22c55e', '#f97316', '#ef4444']
    
    for idx, (level, color) in enumerate(zip(risk_levels, risk_colors)):
        with [col_risk1, col_risk2, col_risk3][idx]:
            if level in risk_stats.index:
                jours = int(risk_stats.loc[level, ('fire_count', 'count')])
                incendies_moy = risk_stats.loc[level, ('fire_count', 'mean')]
                incendies_total = int(risk_stats.loc[level, ('fire_count', 'sum')])
                
                st.markdown(f"""
                <div style="background: {color}; color: white; padding: 1.5rem; border-radius: 10px;">
                    <h3 style="margin: 0;">⚠️ Risque {level}</h3>
                    <hr style="border-color: rgba(255,255,255,0.3);">
                    <p style="font-size: 1.2rem; margin: 0.5rem 0;"><strong>{jours}</strong> jours</p>
                    <p style="font-size: 1rem; margin: 0.5rem 0;"><strong>{incendies_moy:.0f}</strong> incendies/jour</p>
                    <p style="font-size: 1rem; margin: 0;"><strong>{incendies_total:,}</strong> incendies total</p>
                </div>
                """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Graphique d'évolution
    st.markdown("### 📈 Évolution du Risque et Activité des Feux")
    
    fig = make_subplots(
        rows=2, cols=1,
        subplot_titles=('Nombre d\'incendies par jour', 'Niveau de risque'),
        vertical_spacing=0.15,
        row_heights=[0.6, 0.4]
    )
    
    # Graphique 1: Incendies
    fig.add_trace(
        go.Bar(
            x=df_merged['date'],
            y=df_merged['fire_count'],
            name='Incendies',
            marker_color='#ff6b6b'
        ),
        row=1, col=1
    )
    
    # Graphique 2: Niveau de risque (codé en couleur)
    risk_values = df_merged['risk_level'].map({'Faible': 1, 'Moyen': 2, 'Élevé': 3})
    
    fig.add_trace(
        go.Scatter(
            x=df_merged['date'],
            y=risk_values,
            mode='markers',
            name='Niveau de risque',
            marker=dict(
                size=10,
                color=risk_values,
                colorscale=[[0, '#22c55e'], [0.5, '#f97316'], [1, '#ef4444']],
                showscale=False
            )
        ),
        row=2, col=1
    )
    
    fig.update_yaxes(title_text="Nombre", row=1, col=1)
    fig.update_yaxes(
        title_text="Risque",
        tickvals=[1, 2, 3],
        ticktext=['Faible', 'Moyen', 'Élevé'],
        row=2, col=1
    )
    
    fig.update_layout(height=700, showlegend=False)
    
    st.plotly_chart(fig, use_container_width=True)

# ============================================================================
# TAB 4: ÉVOLUTION TEMPORELLE
# ============================================================================

with tab4:
    st.subheader("📈 Évolution Temporelle Croisée")
    
    # Sélection de variable
    meteo_var_temp = st.selectbox(
        "🌡️ Variable météo à comparer",
        options=[c for c in ['t2m', 'u10', 'v10', 'tp', 'sp', 'swvl1'] if c in df_merged.columns],
        format_func=lambda x: meteo_vars.get(x, x),
        key='temp_var'
    )
    
    if meteo_var_temp in df_merged.columns:
        # Créer graphique avec deux axes Y
        fig = make_subplots(
            specs=[[{"secondary_y": True}]],
            subplot_titles=[f"Incendies vs {meteo_vars.get(meteo_var_temp, meteo_var_temp)}"]
        )
        
        # Incendies (axe gauche)
        fig.add_trace(
            go.Bar(
                x=df_merged['date'],
                y=df_merged['fire_count'],
                name='Incendies',
                marker_color='#ff6b6b',
                opacity=0.6
            ),
            secondary_y=False
        )
        
        # Variable météo (axe droit)
        fig.add_trace(
            go.Scatter(
                x=df_merged['date'],
                y=df_merged[meteo_var_temp],
                name=meteo_vars.get(meteo_var_temp, meteo_var_temp),
                line=dict(color='#4ecdc4', width=3),
                mode='lines+markers'
            ),
            secondary_y=True
        )
        
        fig.update_xaxes(title_text="Date")
        fig.update_yaxes(title_text="Nombre d'incendies", secondary_y=False)
        fig.update_yaxes(title_text=meteo_vars.get(meteo_var_temp, meteo_var_temp), secondary_y=True)
        
        fig.update_layout(height=600, hovermode='x unified')
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Moyennes mobiles
        st.markdown("---")
        st.markdown("### 📊 Moyennes Mobiles (7 jours)")
        
        window = 7
        df_merged['fire_count_ma'] = df_merged['fire_count'].rolling(window=window).mean()
        df_merged[f'{meteo_var_temp}_ma'] = df_merged[meteo_var_temp].rolling(window=window).mean()
        
        fig_ma = make_subplots(specs=[[{"secondary_y": True}]])
        
        fig_ma.add_trace(
            go.Scatter(
                x=df_merged['date'],
                y=df_merged['fire_count_ma'],
                name='Incendies (MA7)',
                line=dict(color='#ff6b6b', width=2)
            ),
            secondary_y=False
        )
        
        fig_ma.add_trace(
            go.Scatter(
                x=df_merged['date'],
                y=df_merged[f'{meteo_var_temp}_ma'],
                name=f"{meteo_vars.get(meteo_var_temp, meteo_var_temp)} (MA7)",
                line=dict(color='#4ecdc4', width=2)
            ),
            secondary_y=True
        )
        
        fig_ma.update_layout(height=500, hovermode='x unified')
        
        st.plotly_chart(fig_ma, use_container_width=True)

st.markdown("---")
st.caption("🌡️🔥 Analyse Météo × Incendies | Données ERA5 × VIIRS | Sibérie 2021")
