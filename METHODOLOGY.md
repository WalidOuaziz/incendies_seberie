# Méthodologie Scientifique d'Analyse
## Incendies de Sibérie 2021 - Données ERA5

---

## 1️⃣ STRUCTURE DES DONNÉES SPATIO-TEMPORELLES

### Caractéristiques
- **Type:** Données spatio-temporelles régulières (grille lat/lon)
- **Variables:** 17 variables météorologiques + dérivées
- **Résolution:** 0.1° × 0.1° (~11 km), horaire
- **Période:** Avril - Octobre 2021 (6 mois, ~4380 pas de temps)
- **Couverture géographique:** Sibérie orientale

### Dimensions de données
- Chaque ligne = 1 observation (latitude, longitude, temps, 17 variables)
- ~4 millions de observations si grille complète
- Analyse multi-échelle: hourly → daily → monthly

---

## 2️⃣ DÉCOUPAGE TEMPOREL (CLÉS SCIENTIFIQUES)

### Phases d'incendies - Yakoutie 2021

| Phase | Période | Objectif scientifique |
|-------|---------|----------------------|
| **Pré-incendies** | Avril - mi-mai | Conditions précurseurs, séchage végétal |
| **Amorçage/Propagation** | Fin avril - début juin | Dynamique d'initiation, facteurs déclencheurs |
| **Pic** | Juin - mi-août | Conditions extrêmes, intensité maximale |
| **Déclin** | Mi-août - mi-septembre | Rôle des précipitations, faiblesse des conditions |
| **Extinction** | Mi-septembre - mi-octobre | Retour à la normale, fin de la saison |

### Comparaisons obligatoires
- Avant vs Pendant (identification des changements)
- Pic vs Déclin (rôle du refroidissement/pluie)
- Été 2021 vs climatologie normale (anomalies)

---

## 3️⃣ ANALYSES TEMPORELLES (PRIORITÉ 1)

### 3.1 Série temporelle: Température (T2M)

#### Calculs
```
T_celsius = t2m - 273.15

Pour chaque jour :
- T_moy_jour = moyenne des 24h
- T_max_jour = max des 24h
- T_anomalie = T_jour - T_avril_climatologie
```

#### Visualisations
- [ ] Courbe continue temps vs T avec phases superposées
- [ ] Anomalies cumulées (T en excédent total)
- [ ] Boîtes à moustaches par mois
- [ ] Distribution des T_max par phase

#### Hypothèses scientifiques
- ↑ Température précoce → séchage accéléré de la végétation
- ↑ T max > 25°C + longue durée → indice de sévérité
- T + haute en juin-juillet = conditions maximales

**Seuils cliniques:**
- T < 10°C: non propice
- 10-20°C: favorable
- >20°C: très favorable
- >25°C: extrême

---

### 3.2 Série temporelle: Précipitations (TP)

#### Calculs
```
TP_mm = tp * 1000  (conversion m → mm)

Pour chaque jour :
- Cumul_jour = somme 24h
- Cumul_mensuel = somme mensuelle
- Jours_sans_pluie_consec = streak (maximum de jours >0.1mm)
- Déficit_pluie = Cumul_réel - Cumul_normal_climatologie
```

#### Visualisations
- [ ] Barres verticales cumul quotidien
- [ ] Cumul mensuel par phase
- [ ] Courbe de jours consécutifs sans pluie
- [ ] Comparaison Cumul réel vs climatologie

#### Indicateurs clés
- **Sécheresse:** >20 jours consécutifs sans pluie
- **Rupture:** Pluie > 5mm = extinction probable
- **Déficit mensuel:** Si cumul < 30mm = extrême

**Attentes scientifiques:**
- Faible précipitations (cumul < 50mm/mois) → conditions propices
- Corrélation inverse précipitations ↔ nombre feux

---

### 3.3 Vent (U10, V10)

#### Calculs
```
Vitesse du vent:
speed = sqrt(u10² + v10²)

Direction (en degrés, 0=N, 90=E, 180=S, 270=O):
direction = atan2(u10, v10) * 180/π
SI direction < 0: direction += 360

Rafales/variabilité:
speed_max_jour = max horaire
speed_std_jour = écart-type horaire
```

#### Visualisations
- [ ] Série temporelle vitesse du vent
- [ ] Rose des vents par phase (direction % fréquence)
- [ ] Boîtes à moustaches speed par phase
- [ ] Carte: direction dominante par région

#### Interprétations
- **Vent faible** (<2 m/s): feu stagne
- **Vent modéré** (2-5 m/s): propagation normale
- **Vent fort** (>5 m/s): propagation rapide, zones affectées agrandies
- **Direction:** Permet prédire direction du feu (feu = downwind)

**Seuils:**
- 0-2 m/s: faible
- 2-5 m/s: modéré
- 5-10 m/s: fort
- >10 m/s: extrême

---

### 3.4 Humidité Relative (calculée)

#### Calculs
```
Humidité relative (formule Magnus):
RH = 100 * exp((17.625*d2m)/(243.04+d2m)) / 
          exp((17.625*t2m)/(243.04+t2m))

Où t2m et d2m en Celsius (convertir depuis Kelvin d'abord)
```

#### Visualisations
- [ ] Série temporelle RH
- [ ] Minimum quotidien de RH (plus critique)
- [ ] Histogrammes RH par phase
- [ ] % jours avec RH < 30% (sévérité)

#### Seuils critiques
- RH > 60%: peu propice (végétation mouillée)
- RH 30-60%: favorable
- RH < 30%: très favorable
- RH < 20%: extrême (conditions catastrophiques)

**Corrélation attendue:** RH ↓ → feux ↑

---

### 3.5 Pression Atmosphérique (SP)

#### Calculs
```
SP_hPa = sp / 100

Anomalies:
SP_anomaly = SP_jour - SP_mai_climat

Variabilité:
SP_std_jour = écart-type horaire
```

#### Visualisations
- [ ] Série pression
- [ ] Anomalies de pression
- [ ] Corrélation pression ↔ précipitations

#### Interprétations
- **Pression haute** (>1020 hPa): conditions stables, sèches
- **Pression basse** (<1005 hPa): systèmes dépressionnaires, pluie probable

---

## 4️⃣ ANALYSES SPATIALES (PRIORITÉ 2)

### 4.1 Cartes moyennes par phase

#### Pour chaque phase du tableau 2, calculer et cartographier:

**Variable 1: Température moyenne**
```
T_phase = moyenne de t2m durant la phase
Carte colorée (froid → bleu, chaud → rouge)
```

**Variable 2: Cumul précipitations**
```
TP_phase = somme de tp durant la phase
Carte (sec → orange, humide → vert)
```

**Variable 3: Humidité relative minimale**
```
RH_min_phase = min quotidienne de RH par jour
Quantifier: zone RH < 30% = zone danger
```

**Variable 4: Vitesse du vent moyenne**
```
Speed_phase = moyenne speed durant phase
Superposer avec rose des vents locale
```

#### Format des cartes
- Grille régulière lat/lon colorée
- Contours + valeurs
- Légende quantifiée
- Limite de zone d'étude (Sibérie)

---

### 4.2 Cartes d'anomalies (TRÈS IMPORTANT)

#### Anomalies absolues
```
T_anomaly_map = T_juin_août_2021 - T_climatologie_juin_août

TP_anomaly_map = TP_juin_août_2021 - TP_climat_juin_août
(négatif = déficit sec)

RH_anomaly = RH_2021 - RH_climat
(négatif = plus sec qu'normal)
```

#### Interprétation
- Anomalies > +2°C → "été anormalement chaud"
- Déficit > -50mm → "période exceptionnellement sèche"
- Nécessite climatologie de référence (moyenne 1980-2020)

---

## 5️⃣ ANALYSES SPATIO-TEMPORELLES (AVANCÉ)

### 5.1 Évolution spatiale (cartes animées)

#### Séquence temporelle
- Découper données en blocs (hebdo ou mensuel)
- Créer 24+ cartes consécutives
- Montrer migration des zones chaudes/sèches

#### Intérêt scientifique
- Montre comment conditions favorables se déplacent
- Permet corréler avec données de feux (NASA FIRMS)

### 5.2 Indice composite de danger incendie

#### Indice simplifié proposé

$$
\text{FireDanger} = \frac{(\text{T} - 15) \times \text{Wind\_speed}}{(\text{RH} + 1) \times (\text{TP\_7j} + 1)}
$$

Où:
- T = température (°C)
- Wind_speed = vitesse (m/s)
- RH = humidité relative (%)
- TP_7j = cumul 7 jours précédents (mm)

#### Interprétation
- FireDanger < 1: bas
- 1-5: modéré
- 5-20: élevé
- >20: extrême

#### Visualisations
- [ ] Carte FireDanger par phase
- [ ] Série temporelle FireDanger moyenné sur région
- [ ] Corrélation FireDanger ↔ nombre feux observés

---

## 6️⃣ CORRÉLATIONS MÉTÉO ↔ INCENDIES

### Données nécessaires
Si vous avez NASA FIRMS ou équivalent:
```
Date, Latitude, Longitude, FRP (puissance radiative du feu)
ou simplement: Date, Nombre_feux_détectés
```

### Calculs de corrélation
```
Pour chaque jour:
1. Compte nombre feux dans zone
2. Extraits moyennes météo du jour
3. Calcul Pearson(Température, #feux)
4. Calcul Pearson(RH, #feux)
5. Calcul Pearson(Vent, #feux)
6. Calcul Pearson(Précipitations, #feux)
```

### Résultats attendus
- **Température ↔ Feux:** r > +0.7 (corr. positive forte)
- **RH ↔ Feux:** r < -0.6 (corr. négative forte)
- **Vent ↔ Feux:** r > +0.5 (corr. positive)
- **Précipitations ↔ Feux:** r < -0.5 (corr. négative)

---

## 7️⃣ STATISTIQUES DESCRIPTIVES OBLIGATOIRES

### Par phase temporelle, calculer:

```
Pour chaque variable (T, TP, RH, Wind, SP):

1. Statistiques de base:
   - Moyenne
   - Médiane
   - Écart-type
   - Min / Max
   - Quartiles (Q1, Q3)

2. Comparaisons:
   - Différence de moyennes entre phases
   - Test Student (optionnel): les phases sont-elles significativement différentes?

3. Extrêmes:
   - % jours avec T > 25°C
   - % jours avec RH < 30%
   - % jours avec TP < 0.1mm
   - % jours avec Wind > 5 m/s
```

### Tableau de synthèse

| Variable | Avril-Mai | Juin-Août | Sept-Oct | Différ. |
|----------|----------|----------|----------|---------|
| T_moy (°C) | 10.2 | 19.5 | 8.3 | +9.3 |
| RH_min (%) | 28 | 15 | 35 | -13 |
| TP_cumul (mm) | 45 | 38 | 92 | -7 |
| Wind_moy (m/s) | 3.2 | 4.1 | 2.8 | +0.9 |

---

## 8️⃣ VISUALISATIONS SCIENTIFIQUES CLÉS

### À inclure absolument dans rapport:

1. **Série temporelle 5 variables** (superposées ou panneaux)
   - Abscisse: temps (Avr-Oct)
   - Repères verticaux: phases incendies
   
2. **Cartes spatial T moyenne (été)**
   - Colorée, avec contours
   
3. **Cartes spatial déficit TP**
   - Orange = sec, Vert = humide
   
4. **Rose des vents**
   - Par phase, montrant directions dominantes
   
5. **Cartes anomalies T et TP**
   - Montrant écarts à climatologie
   
6. **Scatter plots corrélations**
   - X = météo, Y = nombre feux
   - Avec trend line
   
7. **Carte indice danger incendie**
   - Par phase, composite
   
8. **Histogrammes extrêmes**
   - % jours RH<30%, T>25°C, etc.

---

## 9️⃣ STRUCTURE DE RAPPORT

### Recommandée pour université/SIG:

```
1. INTRODUCTION
   - Contexte: incendies Yakoutie 2021
   - Données: ERA5
   - Objectifs: lier météo ↔ incendies

2. DONNÉES & MÉTHODES
   - Source: ERA5, résolution 0.1°, horaire
   - Variables: 17 variables + dérivées
   - Phases: 5 phases d'analyse
   - Méthodologie: calculs indices, cartes, corrélations

3. RÉSULTATS
   3.1 Évolution temporelle (séries temporelles)
   3.2 Conditions extrêmes (statistiques, % jours critiques)
   3.3 Variabilité spatiale (cartes moyennes)
   3.4 Anomalies (cartes écarts à climat)
   3.5 Corrélations météo ↔ incendies
   3.6 Indice composite danger

4. DISCUSSION
   - Comment température/vent/humidité ont favorisé feux
   - Rôle des précipitations (extinction)
   - Comparaison à climatologie normale

5. CONCLUSION
   - Résumé: combinaison de facteurs 2021
   - Implication climat futur
```

---

## 🎯 RÉSUMÉ EXÉCUTIF (phrase type rapport)

> *« L'analyse des données ERA5 pour la région de Yakoutie (2021) montre que la saison catastrophique d'incendies (avril-octobre 2021) s'inscrit dans une conjonction de facteurs climatiques défavorables : (1) une augmentation d'environ +10°C des températures moyennes par rapport à la climatologie, (2) un déficit cumulé de précipitations de 40-50% comparé à la normale saisonnière, (3) une humidité relative réduite passant en dessous de 30% pour 70% des jours d'été, et (4) des vitesses de vent significativement accrues (>5 m/s en moyenne). Cette combinaison de facteurs a créé des conditions météorologiques exceptionnellement propices à l'initiation et à la propagation rapide des incendies de forêt entre juin et août 2021, avant un retour progressif à la normale en septembre-octobre suite à l'intensification des précipitations et la baisse des températures. »*

---

## 📊 CHECKLIST ANALYSES À IMPLÉMENTER

- [ ] Conversion Kelvin → Celsius pour températures
- [ ] Conversion m → mm pour précipitations
- [ ] Calcul vitesse vent et direction (u10, v10)
- [ ] Calcul humidité relative (t2m, d2m)
- [ ] Agrégation horaire → quotidienne → mensuelle
- [ ] Série temporelle T avec phases superposées
- [ ] Série temporelle précipitations (cumul + jours sans pluie)
- [ ] Série temporelle vent (vitesse + direction)
- [ ] Boîtes à moustaches par phase
- [ ] Cartes spatiales T moyenne par phase
- [ ] Cartes cumul TP par phase
- [ ] Cartes RH minimale par phase
- [ ] Cartes anomalies T et TP
- [ ] Rose des vents par phase
- [ ] Calcul et visualisation indice danger feu
- [ ] Statistiques descriptives tableau par phase
- [ ] Corrélations Pearson (si données incendies disponibles)
- [ ] Cartes animées évolution temporelle (optionnel avancé)

---

**Document créé:** Janvier 2026  
**Projet:** Incendies Sibérie 2021 - Analyse ERA5  
**Responsable:** Analyse scientifique spatio-temporelle
