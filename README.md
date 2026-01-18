# 🔥 SAFIR - Système d'Analyse des Feux et Incendies en Régions boréales

![Version](https://img.shields.io/badge/version-2.0-blue.svg)
![Python](https://img.shields.io/badge/python-3.11+-blue.svg)
![Streamlit](https://img.shields.io/badge/streamlit-1.30+-red.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)

**Application professionnelle d'analyse géospatiale et météorologique des incendies de forêt en Sibérie (2021)**

---

## 📋 Description

**SAFIR** est un système d'analyse avancé combinant:

### 🛰️ Données Satellitaires VIIRS
- **274,011 détections** d'incendies
- **2 satellites**: NOAA-20 (J1) et Suomi-NPP (SV)
- **Résolution**: 375m
- **Période**: Avril-Septembre 2021

### 🌡️ Réanalyses Météorologiques ERA5
- **17 variables** atmosphériques et de surface
- **Résolution temporelle**: Quotidienne
- **Résolution spatiale**: ~10km (0.1°)

### 📊 Analyses Intégrées
- ✅ Analyse météorologique complète (ERA5)
- ✅ Visualisation interactive des incendies (cartes dynamiques)
- ✅ Analyse croisée Météo × Incendies
- ✅ Identification des conditions critiques
- ✅ Corrélations multivariées
- ✅ Export et filtrage avancé

---

## 🚀 Installation & Démarrage

### Prérequis
- Python 3.11+
- pip

### Installation

1. **Cloner le projet**
```bash
git clone [votre-repo]
cd analyse_incedies_seberie
```

2. **Créer un environnement virtuel** (recommandé)
```bash
python -m venv .venv
.venv\Scripts\activate  # Windows
# ou
source .venv/bin/activate  # Linux/Mac
```

3. **Installer les dépendances**
```bash
pip install -r requirements.txt
```

4. **Lancer l'application**
```bash
streamlit run app.py
```

L'application s'ouvrira automatiquement dans votre navigateur à l'adresse `http://localhost:8501`

---

## 📂 Structure du Projet

```
analyse_incedies_seberie/
│
├── 📄 app.py                                    # Page d'accueil SAFIR
│
├── 📁 pages/                                    # Modules d'analyse
│   ├── 1_Analyse_Meteorologique.py             # 🌡️ Analyse ERA5
│   ├── 2_Meteo_x_Incendies.py                  # 🔬 Analyse croisée
│   ├── 3_A_propos.py                           # ℹ️ Documentation
│   └── 5_Analyse_Incedies.py                   # 🔥 Détections VIIRS
│
├── 📁 utils/                                    # Modules utilitaires
│   ├── data_loader.py                          # Chargement Parquet optimisé
│   ├── era5_processor.py                       # Traitement ERA5
│   ├── temporal_analyzer.py                    # Analyses temporelles
│   ├── spatial_analyzer.py                     # Analyses spatiales
│   └── __init__.py
│
├── 📁 data/
│   └── processed/
│       ├── donnees_quotidiennes_avril_septembre.parquet  # ⭐ Utilisé
│       ├── donnees_avril_septembre.parquet
│       └── incendies/
│           ├── fire_archive_J1V-C2_705979.parquet
│           └── fire_archive_SV-C2_705980.parquet
│
├── 📄 requirements.txt                          # Dépendances Python
├── 📄 CHANGELOG.md                              # Historique des versions
├── 📄 METHODOLOGY.md                            # Méthodologie scientifique
├── 📄 PROJECT_SUMMARY.md                        # Résumé du projet
└── 📄 README.md                                 # Ce fichier
```

---

## 🎯 Fonctionnalités Principales

### 🏠 Page d'Accueil
- Présentation complète du projet SAFIR
- Statistiques clés (274k incendies, 6 mois, 2 satellites)
- Objectifs de recherche détaillés
- Méthodologie et sources de données
- Guide de démarrage rapide

### 🌡️ Analyse Météorologique
- **17 variables ERA5** (température, vent, humidité sol, etc.)
- Statistiques descriptives complètes
- Distributions et histogrammes
- Évolutions temporelles
- Matrice de corrélations
- Export CSV personnalisable

### 🔬 Analyse Croisée Météo × Incendies
- **Overlay spatial** incendies + météo sur carte interactive
- **Corrélations** entre variables météo et intensité du feu
- **Conditions critiques**: identification automatique (3 niveaux de risque)
- **Évolution temporelle** comparée sur graphiques dual-axis
- **Moyennes mobiles** 7 jours

### 🔥 Détections Satellitaires VIIRS
- **Carte interactive** avec 3 modes de visualisation:
  - Heatmap (défaut)
  - Cluster
  - Points colorés (FRP/Brightness)
- **Filtres avancés**: date, satellite, confiance, FRP, luminosité
- **Échantillonnage intelligent** (stratifié sur intensité)
- **Analyse temporelle et spatiale** des incendies
- **Statistiques par satellite** (J1 vs SV)

---

## 📊 Données

### Sources

#### 🛰️ VIIRS (Visible Infrared Imaging Radiometer Suite)
- **Source**: NASA FIRMS (Fire Information for Resource Management System)
- **Satellites**: NOAA-20 (J1), Suomi-NPP (SV)
- **Format original**: CSV
- **Format optimisé**: Parquet (compression Snappy, -85%)

#### 🌡️ ERA5
- **Source**: ECMWF (European Centre for Medium-Range Weather Forecasts)
- **Type**: Réanalyse atmosphérique
- **Résolution spatiale**: 0.1° × 0.1° (~10km)
- **Résolution temporelle**: Quotidienne (agrégée depuis horaire)

### Variables ERA5 Disponibles

| Catégorie | Variables |
|-----------|-----------|
| **Vent** | u10 (composante U), v10 (composante V) |
| **Température** | t2m (air 2m), d2m (point de rosée), skt (surface), stl1-4 (sols) |
| **Humidité** | swvl1-4 (humidité volumétrique sols, 4 niveaux) |
| **Précipitations** | tp (précipitations totales) |
| **Radiation** | ssrd (radiation solaire descendante) |
| **Pression** | sp (pression de surface) |
| **Couverture** | snowc (couverture neigeuse) |

---

## ⚙️ Optimisations Techniques

### Format Parquet
- **Compression Snappy**: 80-85% de réduction vs CSV
- **Chargement 10-100x plus rapide**
- **Types optimisés**: float32, int32, category

### Cache Streamlit
- `@st.cache_data` pour chargement des données
- TTL 3600s pour analyses
- Réutilisation entre sessions

### Échantillonnage Intelligent
- **Stratifié**: 20% top FRP + aléatoire
- **Adaptatif**: limites selon type de visualisation
- **Filtrage par défaut**: haute confiance uniquement

---

## 📈 Exemples d'Utilisation

### Analyser les corrélations Météo × Feu
1. Aller dans **"Météo × Incendies"**
2. Onglet **"CORRÉLATIONS"**
3. Sélectionner:
   - Variable météo: `t2m` (Température)
   - Variable incendie: `fire_count` (Nombre)
4. Observer le scatter plot et la corrélation

### Identifier les conditions critiques
1. Onglet **"CONDITIONS CRITIQUES"**
2. Ajuster les seuils:
   - Température: 25°C
   - Vent: 8 m/s
   - Humidité sol: 0.2
3. Analyser les statistiques par niveau de risque

### Visualiser l'évolution temporelle
1. Onglet **"ÉVOLUTION TEMPORELLE"**
2. Choisir une variable météo
3. Observer la superposition incendies + météo

---

## 🛠️ Dépendances Principales

```
streamlit >= 1.30.0
pandas >= 2.0.0
numpy >= 1.24.0
plotly >= 5.14.0
folium >= 0.14.0
streamlit-folium >= 0.13.0
pyarrow >= 12.0.0
```

Voir `requirements.txt` pour la liste complète.

---

## 📝 Documentation Complémentaire

- **CHANGELOG.md**: Historique des versions et modifications
- **METHODOLOGY.md**: Méthodologie scientifique détaillée
- **PROJECT_SUMMARY.md**: Résumé exécutif du projet
- **USAGE_GUIDE.md**: Guide d'utilisation avancé

---

## 🤝 Contribution

Les contributions sont bienvenues ! Pour contribuer:

1. Fork le projet
2. Créer une branche (`git checkout -b feature/amelioration`)
3. Commit vos changements (`git commit -m 'Ajout fonctionnalité'`)
4. Push vers la branche (`git push origin feature/amelioration`)
5. Ouvrir une Pull Request

---

## 📄 Licence

Ce projet est sous licence MIT. Voir le fichier `LICENSE` pour plus de détails.

---

## 📧 Contact

Pour toute question ou suggestion:
- **Projet**: SAFIR - Système d'Analyse des Feux et Incendies en Régions boréales
- **Année**: 2021-2026
- **Institution**: [Votre institution]

---

## 🙏 Remerciements

- **NASA FIRMS** pour les données VIIRS
- **ECMWF** pour les réanalyses ERA5
- **Streamlit** pour le framework d'application
- **Communauté open-source** pour les bibliothèques Python

---

**Dernière mise à jour**: Janvier 2026  
**Version**: 2.0 (SAFIR)  
**Statut**: ✅ Production

## 🎯 Utilisation

Lancez l'application avec la commande:

```bash
streamlit run app.py
```

L'application s'ouvrira dans votre navigateur par défaut à l'adresse `http://localhost:8501`

## 📊 Fonctionnalités

### Page 1: Analyse Statistique
- Vue d'ensemble des données
- Statistiques descriptives (moyenne, médiane, écart-type, etc.)
- Visualisations interactives (histogrammes, box plots, violin plots)
- Analyse de corrélation
- Export des données filtrées

### Page 2: Cartographie
- En cours de développement
- Visualisations géospatiales prévues

### Page 3: À propos
- Informations sur le projet
- Méthodologie
- Guide d'utilisation

### Page 4: Analyse Scientifique ⭐ **NOUVEAU**
- **Traitement ERA5 avancé**: Conversions automatiques (K→°C, Pa→hPa, m→mm)
- **Analyses temporelles**: Séries chronologiques, moyennes mobiles, détection extrêmes
- **Agrégations**: Quotidienne, mensuelle, par phase d'incendies
- **Indice de danger incendie**: Composite scientifique
- **Comparaisons spatiales**: Grilles, anomalies, hotspots
- **Corrélations**: Analyse relations entre variables météo

## 🛠️ Technologies utilisées

- **Streamlit**: Framework pour l'application web
- **Pandas/NumPy**: Manipulation et calculs de données
- **Plotly**: Visualisations interactives avancées
- **SciPy**: Analyses spatiales et statistiques
- **Scikit-learn**: Machine learning optionnel
- **Matplotlib/Seaborn**: Graphiques complémentaires

## 📖 Documentation scientifique

### Méthodologie complète: [METHODOLOGY.md](METHODOLOGY.md)
- Structure spatio-temporelle des données
- Découpage en 5 phases d'incendies
- Analyses obligatoires (temporelles, spatiales, spatio-temporelles)
- Indicateurs synthétiques
- Checklist complète d'analyses

### Guide d'utilisation: [USAGE_GUIDE.md](USAGE_GUIDE.md)
- Exemples d'utilisation modules Python
- Code exemples commenté
- Workflow complet analyse
- Visualisations Streamlit recommandées

## 🔬 Modules Python (utils/)

### `ERA5Processor`
```python
from utils import ERA5Processor

processor = ERA5Processor(df)
processor.apply_all_conversions()  # K→°C, Pa→hPa, m→mm, etc.
daily = processor.aggregate_to_daily()
danger = processor.calculate_fire_danger_index(daily)
```

### `TemporalAnalyzer`
```python
from utils import TemporalAnalyzer

heat_waves = TemporalAnalyzer.heat_wave_detection(daily, 
                                                   temp_col='t2m_C',
                                                   threshold_days=5)
peaks = TemporalAnalyzer.peak_detection(series, distance=7)
trends = TemporalAnalyzer.trend_analysis(daily, 'tp_mm', period='monthly')
```

### `SpatialAnalyzer`
```python
from utils import SpatialAnalyzer

grid = SpatialAnalyzer.create_spatial_grid(df, 
                                          variable_col='t2m_C',
                                          resolution=0.5)
anomalies = SpatialAnalyzer.calculate_anomaly_map(current, reference)
wind_rose = SpatialAnalyzer.wind_rose_data(df, u_col='u10', v_col='v10')
```

## 🔥 Phases d'incendies Yakoutie 2021

| Phase | Période | Objectif |
|-------|---------|----------|
| Pré-incendies | Avr - mi-mai | Conditions précurseurs |
| Initiation | Fin avr - mi-juin | Dynamique amorçage |
| Pic | Mi-juin - mi-août | Conditions extrêmes |
| Déclin | Mi-août - mi-sept | Faiblissement |
| Post-incendie | Mi-sept - oct | Retour normalité |

## 📊 Variables ERA5 incluses (17 variables)

**Température** (K → °C):
- `t2m`: Température 2m
- `d2m`: Point de rosée 2m  
- `skt`: Température surface
- `stl1-4`: Température sol (4 niveaux)

**Humidité**:
- `swvl1-4`: Humidité volumique sol (4 niveaux)
- `relative_humidity`: Humidité relative (calculée)

**Vent**:
- `u10`, `v10`: Composantes 10m
- `wind_speed`, `wind_direction`: Dérivées

**Autres**:
- `tp`: Précipitations (m → mm)
- `sp`: Pression surface (Pa → hPa)

## 📝 Prérequis

- Python 3.8 ou supérieur
- Fichier CSV des données dans `data/processed/donnees_avril_mai.csv`

## 📄 Format des données

Le fichier CSV doit contenir les données des incendies avec:
- Colonnes numériques pour les analyses statistiques
- Colonnes temporelles (dates) si disponibles
- Colonnes géographiques (coordonnées) pour la cartographie future

## 🤝 Contribution

Projet académique dans le cadre du cours de Géovisualisation - GMS

## 📅 Version

Version 1.0 - Janvier 2026

## 🔮 Développements futurs

- Implémentation complète de la cartographie interactive
- Ajout de filtres avancés
- Analyses temporelles approfondies
- Export de rapports PDF
- Comparaisons entre périodes

---

**Note**: Assurez-vous d'avoir placé votre fichier de données dans le bon emplacement avant de lancer l'application.
