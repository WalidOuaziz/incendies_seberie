# Guide d'utilisation - Analyse ERA5 Incendies Sibérie 2021

## Installation et Configuration

### 1. Installer les dépendances
```bash
pip install -r requirements.txt
```

### 2. Structure des données

Votre CSV ERA5 doit contenir:
```
valid_time | latitude | longitude | u10 | v10 | t2m | d2m | tp | sp | skt | stl1-4 | swvl1-4
```

---

## Utilisation du module de traitement

### Exemple 1: Conversions de base

```python
import pandas as pd
from utils import ERA5Processor

# Charger données
df = pd.read_csv('data/processed/donnees_avril_mai.csv')

# Créer processeur
processor = ERA5Processor(df)

# Appliquer conversions (automatique)
processor.apply_all_conversions()

# Récupérer données traitées
df_processed = processor.get_processed_df()
```

**Résultat:** Les colonnes suivantes sont créées:
- `t2m_C`, `d2m_C`, `skt_C`, `stl1_C`, etc. (températures en °C)
- `tp_mm` (précipitations en mm)
- `sp_hPa` (pression en hPa)
- `wind_speed` (vitesse du vent en m/s)
- `wind_direction` (direction en degrés)
- `relative_humidity` (humidité relative en %)

---

### Exemple 2: Agrégation quotidienne

```python
# Agréger à données quotidiennes
daily_df = processor.aggregate_to_daily()

print(daily_df.head())
# Colonnes MultiIndex avec statistiques journalières
```

**Contient pour chaque jour:**
- Température: moy, max, min
- Humidité relative: moy, min
- Précipitations: somme
- Vent: moy, max
- Pression: moy

---

### Exemple 3: Compter jours extrêmes

```python
# Jours avec conditions extrêmes
extremes = processor.count_extreme_days(daily_df)

print(f"Jours T > 25°C: {extremes['days_temp_gt_25']}")
print(f"Jours RH < 30%: {extremes['days_rh_lt_30']}")
print(f"Jours sans pluie: {extremes['days_no_rain']}")
print(f"Jours vent > 5 m/s: {extremes['days_wind_gt_5']}")
```

---

### Exemple 4: Périodes sèches consécutives

```python
# Identifier périodes longues sans pluie
dry_periods = processor.consecutive_dry_days(daily_df, threshold=0.1)

for period in dry_periods:
    if period['duration_days'] > 7:  # Périodes > 7 jours
        print(f"Période sèche: {period['duration_days']} jours")
```

---

## Utilisation du module temporal

```python
from utils import TemporalAnalyzer

# Moyenne mobile 7 jours
temp_7j = TemporalAnalyzer.moving_average(daily_df[('t2m_C', 'mean')], window=7)

# Détection pics de température
peaks = TemporalAnalyzer.peak_detection(temp_7j, distance=7)

# Analyse vagues de chaleur (T > 25°C pendant 5+ jours)
heat_waves = TemporalAnalyzer.heat_wave_detection(daily_df, 
                                                   temp_col=('t2m_C', 'max'),
                                                   threshold_days=5,
                                                   threshold_temp=25)

print(f"Nombre vagues chaleur: {len(heat_waves)}")
```

---

## Utilisation du module spatial

```python
from utils import SpatialAnalyzer

# Créer grille spatiale 0.5° × 0.5°
grid = SpatialAnalyzer.create_spatial_grid(df_processed,
                                          variable_col='t2m_C',
                                          agg_func='mean',
                                          resolution=0.5)

# Carte anomalies (nécessite climatologie)
anomalies = SpatialAnalyzer.calculate_anomaly_map(current_data=df_processed,
                                                  reference_data=df_climatology,
                                                  variable_col='t2m_C')

# Rose des vents
rose = SpatialAnalyzer.wind_rose_data(df_processed,
                                      u_col='u10',
                                      v_col='v10',
                                      direction_bins=16)
```

---

## Indice de danger incendie

```python
# Calculer indice danger
daily_with_danger = processor.calculate_fire_danger_index(daily_df)

# Classifier en catégories
danger_categories = processor.classify_fire_danger(daily_with_danger['fire_danger_index'])

# Résumé
print(f"Jours danger 'High': {(danger_categories == 'High').sum()}")
print(f"Jours danger 'Extreme': {(danger_categories == 'Extreme').sum()}")
```

---

## Analyse par phase d'incendies

```python
from utils import filter_by_phase, get_fire_phases

# Phases disponibles
phases = get_fire_phases()
# {'Pre-fire': ('2021-04-01', '2021-05-15'),
#  'Initiation': ('2021-05-16', '2021-06-15'),
#  'Peak': ('2021-06-16', '2021-08-15'),
#  'Decline': ('2021-08-16', '2021-09-15'),
#  'Post-fire': ('2021-09-16', '2021-10-31')}

# Filtrer données pour phase pic
peak_data = filter_by_phase(df_processed, 'Peak', time_col='valid_time')

# Statistiques phase pic
print(f"T moy (°C): {peak_data['t2m_C'].mean():.1f}")
print(f"RH moy (%): {peak_data['relative_humidity'].mean():.1f}")
print(f"Vent moy (m/s): {peak_data['wind_speed'].mean():.1f}")
```

---

## Comparaison phases

```python
# Tableau comparatif
comparison = {}

for phase_name in phases.keys():
    phase_data = filter_by_phase(df_processed, phase_name, time_col='valid_time')
    
    comparison[phase_name] = {
        'T_moy': phase_data['t2m_C'].mean(),
        'RH_min': phase_data['relative_humidity'].min(),
        'TP_cumul': phase_data['tp_mm'].sum(),
        'Vent_moy': phase_data['wind_speed'].mean(),
    }

comparison_df = pd.DataFrame(comparison).T
print(comparison_df.round(2))
```

---

## Corrélations météo ↔ incendies

```python
# Si vous avez données incendies (NASA FIRMS ou similaire)
# fires_df avec colonnes: 'date', 'num_fires', 'FRP'

# Joindre météo + incendies
daily_with_fires = daily_df.merge(fires_df, left_index=True, right_on='date')

# Corrélation Pearson
correlations = {}
for var in ['t2m_C_mean', 'relative_humidity_mean', 'wind_speed_mean', 'tp_mm_sum']:
    corr = daily_with_fires[var].corr(daily_with_fires['num_fires'])
    correlations[var] = corr

print("Corrélations avec nombre feux:")
for var, corr in sorted(correlations.items(), key=lambda x: abs(x[1]), reverse=True):
    print(f"  {var}: {corr:.3f}")
```

---

## Sortie rapport scientifique

```python
# Générer tableau synthèse
summary = processor.summary_stats(daily_df)
print(summary.to_markdown())

# Exporter résultats
daily_df.to_csv('resultats_quotidiens.csv')
daily_with_danger.to_csv('danger_index.csv')
```

---

## Recommandations visualisations Streamlit

### 1. Onglet 1: Série temporelle 5 variables
```python
# Montrer évolution sur 6 mois avec phases marquées
```

### 2. Onglet 2: Cartes spatiales
```python
# Température moyenne par phase
# Cumul précipitations par phase
# Humidité minimale
```

### 3. Onglet 3: Extrêmes
```python
# % jours avec conditions extrêmes par phase
# Tableau comparatif phases
# Histogrammes distributions
```

### 4. Onglet 4: Indices composites
```python
# Carte indice danger incendie
# Série temporelle danger
# Corrélations météo ↔ feux
```

### 5. Onglet 5: Vents et humidité
```python
# Rose des vents par phase
# Évolution RH sur temps
# Seuils critiques (RH<30%, T>25°C)
```

---

## Documentation complète

Voir le fichier `METHODOLOGY.md` pour la méthodologie scientifique détaillée et les interprétations attendues.

---

**Créé:** Janvier 2026  
**Projet:** Incendies Sibérie 2021 - Analyse ERA5
