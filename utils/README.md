# Utilitaires de Chargement de Données

Ce module fournit des fonctions pour charger efficacement les données en utilisant le format Parquet.

## Fonctionnalités

### 1. Conversion automatique CSV → Parquet
- Détecte automatiquement les fichiers CSV
- Convertit en format Parquet avec compression Snappy
- Optimise les types de données (float32, int32, category)
- Réduit la taille des fichiers de 80-85%

### 2. Chargement intelligent
- Priorité au format Parquet si disponible
- Fallback sur CSV avec conversion automatique
- Cache les données pour performance

## Utilisation

### Dans vos scripts Python

```python
from utils.data_loader import load_data

# Charge automatiquement depuis Parquet ou CSV
df = load_data('donnees_quotidiennes', 'data/processed')
```

### Conversion manuelle de tous les CSV

```bash
python utils/data_loader.py
```

Cela convertira automatiquement tous les fichiers CSV dans :
- `data/processed/`
- `data/processed/incendies/`

## Avantages du format Parquet

- ✅ **Taille réduite** : 80-85% plus petit que CSV
- ✅ **Lecture rapide** : 10-100x plus rapide que CSV
- ✅ **Types préservés** : Pas de conversion à chaque lecture
- ✅ **Compression** : Snappy pour équilibre taille/vitesse
- ✅ **Colonnes optimisées** : Lecture sélective possible

## Résultats de conversion

| Fichier | CSV | Parquet | Réduction |
|---------|-----|---------|-----------|
| donnees_avril_mai.csv | 540.73 MB | 89.18 MB | 83.5% |
| donnees_avril_mai_.csv | 172.35 MB | 34.08 MB | 80.2% |
| fire_archive_J1V-C2.csv | 10.70 MB | 2.01 MB | 81.2% |
| fire_archive_SV-C2.csv | 10.29 MB | 1.98 MB | 80.8% |

## Structure du code

```python
# Conversion simple
csv_to_parquet('data.csv', 'data.parquet')

# Chargement avec auto-détection
df = load_data('nom_fichier', 'chemin/dossier')

# Conversion batch
convert_all_csv_in_directory('data/processed')
```
