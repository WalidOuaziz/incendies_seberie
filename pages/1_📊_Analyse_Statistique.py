import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from pathlib import Path
import sys
import warnings
warnings.filterwarnings('ignore')

# Configuration de la page
st.set_page_config(
    page_title="SAFIR | Analyse Météorologique",
    page_icon="🌡️",
    layout="wide"
)

# ============================================================================
# STYLE CSS PROFESSIONNEL
# ============================================================================

st.markdown("""
<style>
    /* Header principal */
    .main-header {
        background: linear-gradient(135deg, #1e3a8a 0%, #3b82f6 100%);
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
        border-left: 5px solid #3b82f6;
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
        background: linear-gradient(135deg, #3b82f6 0%, #1e3a8a 100%);
        color: white !important;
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

# Ajouter utils au path
sys.path.insert(0, str(Path(__file__).parent.parent))

# Dictionnaire des variables ERA5
ERA5_VARIABLES = {
    'u10': {'name': 'Composante U vent 10m', 'unit': 'm/s', 'desc': 'Vent vers l\'est'},
    'v10': {'name': 'Composante V vent 10m', 'unit': 'm/s', 'desc': 'Vent vers le nord'},
    't2m': {'name': 'Température 2m', 'unit': '°C', 'desc': 'Température de l\'air'},
    'd2m': {'name': 'Point de rosée 2m', 'unit': '°C', 'desc': 'Température du point de rosée'},
    'skt': {'name': 'Température de surface', 'unit': '°C', 'desc': 'Température de la surface'},
    'snowc': {'name': 'Couverture neigeuse', 'unit': '%', 'desc': 'Fraction de neige'},
    'stl1': {'name': 'Température sol niveau 1', 'unit': '°C', 'desc': 'Sol 0-7cm'},
    'stl2': {'name': 'Température sol niveau 2', 'unit': '°C', 'desc': 'Sol 7-28cm'},
    'stl3': {'name': 'Température sol niveau 3', 'unit': '°C', 'desc': 'Sol 28-100cm'},
    'stl4': {'name': 'Température sol niveau 4', 'unit': '°C', 'desc': 'Sol 100-289cm'},
    'sp': {'name': 'Pression de surface', 'unit': 'hPa', 'desc': 'Pression atmosphérique'},
    'ssrd': {'name': 'Radiation solaire', 'unit': 'J/m²', 'desc': 'Radiation descendante'},
    'tp': {'name': 'Précipitations totales', 'unit': 'mm', 'desc': 'Pluie + neige'},
    'swvl1': {'name': 'Humidité sol niveau 1', 'unit': 'm³/m³', 'desc': 'Sol 0-7cm'},
    'swvl2': {'name': 'Humidité sol niveau 2', 'unit': 'm³/m³', 'desc': 'Sol 7-28cm'},
    'swvl3': {'name': 'Humidité sol niveau 3', 'unit': 'm³/m³', 'desc': 'Sol 28-100cm'},
    'swvl4': {'name': 'Humidité sol niveau 4', 'unit': 'm³/m³', 'desc': 'Sol 100-289cm'},
}

# Fonction de chargement
@st.cache_data(show_spinner="Chargement des données...", max_entries=1)
def load_data():
    """
    Charge les données depuis Parquet ou CSV
    """
    try:
        from utils.data_loader import load_data as load_parquet_data
        
        # Charger depuis donnees_quotidiennes_avril_septembre (plus léger)
        df = load_parquet_data('donnees_quotidiennes_avril_septembre', 'data/processed')
        
        # Conversion des colonnes de date
        date_columns = [col for col in df.columns if 'date' in col.lower() or 'time' in col.lower()]
        for col in date_columns:
            try:
                df[col] = pd.to_datetime(df[col], errors='coerce')
            except:
                pass
        
        # Créer valid_time si n'existe pas
        if 'valid_time' not in df.columns:
            if 'time' in df.columns:
                df['valid_time'] = pd.to_datetime(df['time'], errors='coerce')
            elif 'date' in df.columns:
                df['valid_time'] = pd.to_datetime(df['date'], errors='coerce')
        
        # Conversion Kelvin -> Celsius pour les températures
        temp_cols = [col for col in df.columns if any(x in col.lower() for x in ['t2m', 'd2m', 'skt', 'stl'])]
        for col in temp_cols:
            if col in df.columns and df[col].max() > 200:
                df[col] = df[col] - 273.15
        
        # Conversion Pa -> hPa pour la pression
        if 'sp' in df.columns and df['sp'].mean() > 10000:
            df['sp'] = df['sp'] / 100
        
        # Conversion m -> mm pour les précipitations
        if 'tp' in df.columns and df['tp'].max() < 1:
            df['tp'] = df['tp'] * 1000
        
        return df
    
    except Exception as e:
        st.error(f"❌ Erreur de chargement : {str(e)}")
        return None

@st.cache_data(show_spinner="Calcul des statistiques...", ttl=3600)
def compute_statistics(_df, columns):
    """Calcul optimisé des statistiques"""
    stats = {}
    for col in columns:
        if col in _df.columns:
            stats[col] = {
                'count': int(_df[col].count()),
                'mean': float(_df[col].mean()),
                'std': float(_df[col].std()),
                'min': float(_df[col].min()),
                'q25': float(_df[col].quantile(0.25)),
                'median': float(_df[col].median()),
                'q75': float(_df[col].quantile(0.75)),
                'max': float(_df[col].max()),
                'skew': float(_df[col].skew()),
                'kurt': float(_df[col].kurtosis()),
            }
    return stats

# ============================================================================
# HEADER PRINCIPAL
# ============================================================================

st.markdown("""
<div class="main-header">
    <h1 style="font-size: 2.5rem; margin-bottom: 0.5rem;">🌡️ SAFIR | ANALYSE MÉTÉOROLOGIQUE</h1>
    <p style="font-size: 1.2rem; opacity: 0.9;">Réanalyse ERA5 - Conditions météorologiques Sibérie 2021</p>
    <p style="font-size: 0.9rem; opacity: 0.7; margin-top: 1rem;">
    17 variables • Résolution 0.1° • Avril-Septembre 2021 • Format Parquet optimisé
    </p>
</div>
""", unsafe_allow_html=True)

# Chargement des données
if 'df_meteo' not in st.session_state:
    with st.spinner("Chargement des données en cours..."):
        st.session_state.df_meteo = load_data()

df = st.session_state.get('df_meteo')

if df is None:
    st.error("❌ Impossible de charger les données")
    st.stop()

# INFORMATIONS DU DATASET
st.subheader("ℹ️ Informations du Dataset")
info_col1, info_col2, info_col3, info_col4 = st.columns(4)

with info_col1:
    st.metric("📏 Lignes totales", f"{len(st.session_state.df_meteo):,}")
with info_col2:
    st.metric("📊 Colonnes", len(st.session_state.df_meteo.columns))
with info_col3:
    st.metric("📅 Période", "Avril-Sept 2021")
with info_col4:
    st.metric("🗄️ Source", "Parquet")

# Variables ERA5 disponibles
with st.expander("🌡️ Variables ERA5 disponibles"):
    var_cols = st.columns(3)
    available_era5 = [v for v in ERA5_VARIABLES.keys() if v in df.columns]
    for idx, var_key in enumerate(available_era5[:9]):
        var_info = ERA5_VARIABLES[var_key]
        with var_cols[idx % 3]:
            st.caption(f"**{var_info['name']}** ({var_info['unit']})")

st.markdown("---")

# FILTRES DANS LA PAGE PRINCIPALE (pas dans sidebar)
st.subheader("🔍 Filtres")
filter_col1, filter_col2, filter_col3 = st.columns([2, 1, 1])

with filter_col1:
    # Filtre temporel
    if 'valid_time' in df.columns:
        min_date = df['valid_time'].min().date()
        max_date = df['valid_time'].max().date()
        
        date_range = st.date_input(
            "📅 Période d'analyse",
            value=(min_date, max_date),
            min_value=min_date,
            max_value=max_date
        )
        
        if len(date_range) == 2:
            mask = (df['valid_time'].dt.date >= date_range[0]) & \
                   (df['valid_time'].dt.date <= date_range[1])
            df = df[mask]

with filter_col2:
    # Échantillonnage
    sample_pct = st.slider(
        "📊 Échantillon (%)",
        min_value=10,
        max_value=100,
        value=100,
        step=10,
        help="Réduire pour accélérer les calculs"
    )
    
    if sample_pct < 100:
        df = df.sample(frac=sample_pct/100, random_state=42)

with filter_col3:
    st.metric("📏 Lignes filtrées", f"{len(df):,}")
    memory = df.memory_usage(deep=True).sum() / 1024**2
    st.metric("💾 Mémoire", f"{memory:.1f} MB")

st.markdown("---")

# Onglets principaux
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📊 Vue d'ensemble",
    "🌡️ Variables météo",
    "📈 Analyses temporelles",
    "🔗 Corrélations",
    "📋 Données brutes"
])

# TAB 1: Vue d'ensemble
with tab1:
    st.header("📊 Vue d'ensemble des données")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("📏 Total lignes", f"{len(df):,}")
    with col2:
        st.metric("📊 Variables", len(df.columns))
    with col3:
        missing = df.isnull().sum().sum()
        st.metric("❓ Valeurs manquantes", f"{missing:,}")
    with col4:
        memory = df.memory_usage(deep=True).sum() / 1024**2
        st.metric("💾 Mémoire", f"{memory:.1f} MB")
    
    st.markdown("---")
    
    # Aperçu des données
    st.subheader("👁️ Aperçu des données")
    st.dataframe(df.head(20), use_container_width=True, height=400)
    
    # Informations sur les colonnes
    st.subheader("📋 Informations sur les colonnes")
    col_info = pd.DataFrame({
        'Type': df.dtypes,
        'Non-Null': df.count(),
        'Null': df.isnull().sum(),
        '% Null': (df.isnull().sum() / len(df) * 100).round(2)
    })
    st.dataframe(col_info, use_container_width=True)

# TAB 2: Variables météo
with tab2:
    st.header("🌡️ Analyse des Variables Météorologiques")
    
    # Sélection de variables
    available_vars = [v for v in ERA5_VARIABLES.keys() if v in df.columns]
    
    if not available_vars:
        st.warning("Aucune variable ERA5 trouvée dans les données")
    else:
        selected_vars = st.multiselect(
            "Sélectionnez les variables à analyser",
            available_vars,
            default=available_vars[:4] if len(available_vars) >= 4 else available_vars,
            format_func=lambda x: f"{ERA5_VARIABLES[x]['name']} ({ERA5_VARIABLES[x]['unit']})"
        )
        
        if selected_vars:
            # Statistiques descriptives
            st.subheader("📊 Statistiques descriptives")
            stats = compute_statistics(df, selected_vars)
            
            stats_df = pd.DataFrame(stats).T
            stats_df.index = [ERA5_VARIABLES[v]['name'] for v in stats_df.index]
            st.dataframe(stats_df.round(2), use_container_width=True)
            
            # Distributions
            st.subheader("📊 Distributions")
            
            cols_per_row = 2
            for i in range(0, len(selected_vars), cols_per_row):
                cols = st.columns(cols_per_row)
                for j, var in enumerate(selected_vars[i:i+cols_per_row]):
                    with cols[j]:
                        fig = px.histogram(
                            df,
                            x=var,
                            title=f"{ERA5_VARIABLES[var]['name']}",
                            marginal="box",
                            color_discrete_sequence=['#3b82f6']
                        )
                        fig.update_layout(
                            showlegend=False,
                            height=300,
                            margin=dict(l=20, r=20, t=40, b=20)
                        )
                        st.plotly_chart(fig, use_container_width=True)
            
            # Box plots comparatifs
            st.subheader("📦 Comparaison (Box Plots)")
            if len(selected_vars) > 1:
                # Normaliser les données pour comparaison
                df_norm = df[selected_vars].copy()
                for var in selected_vars:
                    df_norm[var] = (df_norm[var] - df_norm[var].mean()) / df_norm[var].std()
                
                df_melted = df_norm.melt(var_name='Variable', value_name='Valeur normalisée')
                df_melted['Variable'] = df_melted['Variable'].map(
                    lambda x: ERA5_VARIABLES[x]['name']
                )
                
                fig = px.box(
                    df_melted,
                    x='Variable',
                    y='Valeur normalisée',
                    color='Variable',
                    title="Comparaison des distributions (valeurs normalisées)"
                )
                fig.update_layout(showlegend=False, height=500)
                st.plotly_chart(fig, use_container_width=True)

# TAB 3: Analyses temporelles
with tab3:
    st.header("📈 Analyses Temporelles")
    
    if 'valid_time' in df.columns:
        # Sélection de variables
        available_vars = [v for v in ERA5_VARIABLES.keys() if v in df.columns]
        
        var_temp = st.selectbox(
            "Variable à analyser",
            available_vars,
            format_func=lambda x: f"{ERA5_VARIABLES[x]['name']} ({ERA5_VARIABLES[x]['unit']})"
        )
        
        if var_temp:
            # Série temporelle
            st.subheader(f"📈 Évolution temporelle - {ERA5_VARIABLES[var_temp]['name']}")
            
            # Agréger par jour
            df_daily = df.groupby(df['valid_time'].dt.date)[var_temp].agg(['mean', 'min', 'max']).reset_index()
            df_daily.columns = ['Date', 'Moyenne', 'Min', 'Max']
            
            fig = go.Figure()
            
            # Zone min-max
            fig.add_trace(go.Scatter(
                x=df_daily['Date'],
                y=df_daily['Max'],
                mode='lines',
                name='Max',
                line=dict(width=0),
                showlegend=False,
                hoverinfo='skip'
            ))
            
            fig.add_trace(go.Scatter(
                x=df_daily['Date'],
                y=df_daily['Min'],
                mode='lines',
                name='Range',
                line=dict(width=0),
                fillcolor='rgba(59, 130, 246, 0.2)',
                fill='tonexty',
                showlegend=True
            ))
            
            # Moyenne
            fig.add_trace(go.Scatter(
                x=df_daily['Date'],
                y=df_daily['Moyenne'],
                mode='lines',
                name='Moyenne',
                line=dict(color='#3b82f6', width=2)
            ))
            
            fig.update_layout(
                title=f"Évolution de {ERA5_VARIABLES[var_temp]['name']}",
                xaxis_title="Date",
                yaxis_title=f"{ERA5_VARIABLES[var_temp]['name']} ({ERA5_VARIABLES[var_temp]['unit']})",
                hovermode='x unified',
                height=500
            )
            
            st.plotly_chart(fig, use_container_width=True)
            
            # Patterns hebdomadaires
            st.subheader("📅 Patterns hebdomadaires")
            
            df_hour = df.copy()
            if 'valid_time' in df.columns:
                df_hour['hour'] = df_hour['valid_time'].dt.hour
                df_hour['day_of_week'] = df_hour['valid_time'].dt.day_name()
                
                # Moyenne par heure
                hourly_avg = df_hour.groupby('hour')[var_temp].mean().reset_index()
                
                fig = px.line(
                    hourly_avg,
                    x='hour',
                    y=var_temp,
                    title=f"Cycle journalier moyen - {ERA5_VARIABLES[var_temp]['name']}",
                    markers=True
                )
                fig.update_layout(
                    xaxis_title="Heure de la journée",
                    yaxis_title=f"{ERA5_VARIABLES[var_temp]['unit']}",
                    height=400
                )
                st.plotly_chart(fig, use_container_width=True)

# TAB 4: Corrélations
with tab4:
    st.header("🔗 Matrice de Corrélations")
    
    available_vars = [v for v in ERA5_VARIABLES.keys() if v in df.columns]
    
    if len(available_vars) >= 2:
        selected_corr_vars = st.multiselect(
            "Variables pour l'analyse de corrélation",
            available_vars,
            default=available_vars[:6] if len(available_vars) >= 6 else available_vars,
            format_func=lambda x: ERA5_VARIABLES[x]['name']
        )
        
        if len(selected_corr_vars) >= 2:
            # Matrice de corrélation
            corr_matrix = df[selected_corr_vars].corr()
            
            # Renommer pour affichage
            corr_matrix.index = [ERA5_VARIABLES[v]['name'] for v in corr_matrix.index]
            corr_matrix.columns = [ERA5_VARIABLES[v]['name'] for v in corr_matrix.columns]
            
            fig = px.imshow(
                corr_matrix,
                text_auto='.2f',
                aspect='auto',
                color_continuous_scale='RdBu_r',
                zmin=-1,
                zmax=1,
                title="Matrice de corrélation"
            )
            fig.update_layout(height=600)
            st.plotly_chart(fig, use_container_width=True)
            
            # Top corrélations
            st.subheader("🔝 Corrélations les plus fortes")
            
            # Extraire les corrélations
            corr_pairs = []
            for i in range(len(selected_corr_vars)):
                for j in range(i+1, len(selected_corr_vars)):
                    var1, var2 = selected_corr_vars[i], selected_corr_vars[j]
                    corr_val = df[[var1, var2]].corr().iloc[0, 1]
                    corr_pairs.append({
                        'Variable 1': ERA5_VARIABLES[var1]['name'],
                        'Variable 2': ERA5_VARIABLES[var2]['name'],
                        'Corrélation': corr_val,
                        'Abs': abs(corr_val)
                    })
            
            corr_df = pd.DataFrame(corr_pairs).sort_values('Abs', ascending=False)
            corr_df = corr_df[['Variable 1', 'Variable 2', 'Corrélation']].head(10)
            st.dataframe(corr_df, use_container_width=True, hide_index=True)

# TAB 5: Données brutes
with tab5:
    st.header("📋 Export des Données")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Sélection de colonnes
        selected_columns = st.multiselect(
            "Sélectionnez les colonnes à exporter",
            df.columns.tolist(),
            default=df.columns.tolist()[:10]
        )
    
    with col2:
        # Nombre de lignes
        n_rows = st.number_input(
            "Nombre de lignes à afficher",
            min_value=10,
            max_value=len(df),
            value=min(100, len(df)),
            step=10
        )
    
    if selected_columns:
        st.dataframe(df[selected_columns].head(n_rows), use_container_width=True, height=600)
        
        # Bouton d'export
        csv = df[selected_columns].head(n_rows).to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📥 Télécharger en CSV",
            data=csv,
            file_name="donnees_meteo_filtrees.csv",
            mime="text/csv"
        )
