"""
Utilitaire pour charger et convertir les données en format Parquet
"""
import pandas as pd
import os
from pathlib import Path


def csv_to_parquet(csv_path, parquet_path=None, optimize=True):
    """
    Convertit un fichier CSV en Parquet optimisé
    
    Args:
        csv_path: Chemin vers le fichier CSV
        parquet_path: Chemin de sortie Parquet (optionnel)
        optimize: Si True, optimise les types de données
        
    Returns:
        DataFrame chargé
    """
    # Générer le chemin parquet si non fourni
    if parquet_path is None:
        parquet_path = csv_path.replace('.csv', '.parquet')
    
    print(f"🔄 Conversion: {os.path.basename(csv_path)} → Parquet...")
    
    # Lire le CSV
    df = pd.read_csv(csv_path, low_memory=False)
    
    if optimize:
        # Optimiser les types de données pour économiser de la mémoire
        for col in df.columns:
            # Float64 → Float32
            if df[col].dtype == 'float64':
                df[col] = df[col].astype('float32')
            
            # Int64 → Int32 (si les valeurs le permettent)
            elif df[col].dtype == 'int64':
                if df[col].min() >= -2147483648 and df[col].max() <= 2147483647:
                    df[col] = df[col].astype('int32')
            
            # Colonnes catégorielles (peu de valeurs uniques)
            elif df[col].dtype == 'object':
                unique_ratio = len(df[col].unique()) / len(df[col])
                if unique_ratio < 0.5:  # Si moins de 50% de valeurs uniques
                    df[col] = df[col].astype('category')
    
    # Sauvegarder en Parquet avec compression Snappy
    df.to_parquet(parquet_path, engine='pyarrow', compression='snappy', index=False)
    
    # Afficher les économies d'espace
    csv_size = os.path.getsize(csv_path) / 1024 / 1024  # MB
    parquet_size = os.path.getsize(parquet_path) / 1024 / 1024  # MB
    reduction = ((csv_size - parquet_size) / csv_size) * 100
    
    print(f"✅ Terminé!")
    print(f"   CSV: {csv_size:.2f} MB → Parquet: {parquet_size:.2f} MB")
    print(f"   Réduction: {reduction:.1f}%")
    
    return df


def load_data(file_base, data_dir='data/processed', file_type=None):
    """
    Charge les données depuis Parquet si disponible, sinon CSV (et convertit)
    
    Args:
        file_base: Nom de base du fichier (sans extension)
        data_dir: Répertoire des données
        file_type: 'parquet', 'csv' ou None (auto-détection)
        
    Returns:
        DataFrame chargé
    """
    # Construire les chemins
    if not os.path.isabs(data_dir):
        base_dir = Path(__file__).parent.parent
        data_dir = base_dir / data_dir
    else:
        data_dir = Path(data_dir)
    
    parquet_file = data_dir / f"{file_base}.parquet"
    csv_file = data_dir / f"{file_base}.csv"
    
    # 1. Forcer un type spécifique
    if file_type == 'parquet':
        if parquet_file.exists():
            print(f"✅ Chargement Parquet: {file_base}.parquet")
            return pd.read_parquet(parquet_file)
        else:
            raise FileNotFoundError(f"Fichier Parquet non trouvé: {parquet_file}")
    
    elif file_type == 'csv':
        if csv_file.exists():
            print(f"⚠️ Chargement CSV: {file_base}.csv")
            return pd.read_csv(csv_file)
        else:
            raise FileNotFoundError(f"Fichier CSV non trouvé: {csv_file}")
    
    # 2. Auto-détection (priorité Parquet)
    else:
        # Essayer Parquet d'abord
        if parquet_file.exists():
            print(f"✅ Chargement Parquet: {file_base}.parquet")
            return pd.read_parquet(parquet_file)
        
        # Sinon, chercher CSV et convertir
        elif csv_file.exists():
            print(f"⚠️ CSV trouvé, conversion en Parquet...")
            df = csv_to_parquet(str(csv_file), str(parquet_file))
            return df
        
        else:
            raise FileNotFoundError(
                f"Aucun fichier trouvé: {file_base}.csv ou {file_base}.parquet dans {data_dir}"
            )


def convert_all_csv_in_directory(directory):
    """
    Convertit tous les fichiers CSV d'un répertoire en Parquet
    
    Args:
        directory: Chemin du répertoire à scanner
    """
    directory = Path(directory)
    
    if not directory.exists():
        print(f"❌ Répertoire non trouvé: {directory}")
        return
    
    csv_files = list(directory.glob("*.csv"))
    
    if not csv_files:
        print(f"ℹ️ Aucun fichier CSV trouvé dans {directory}")
        return
    
    print(f"\n📁 Répertoire: {directory}")
    print(f"📄 {len(csv_files)} fichier(s) CSV trouvé(s)\n")
    
    for csv_file in csv_files:
        parquet_file = csv_file.with_suffix('.parquet')
        
        # Vérifier si le parquet existe déjà
        if parquet_file.exists():
            print(f"⏭️ Déjà converti: {csv_file.name}")
            continue
        
        try:
            csv_to_parquet(str(csv_file), str(parquet_file))
        except Exception as e:
            print(f"❌ Erreur avec {csv_file.name}: {e}")
    
    print("\n✅ Conversion terminée!")


if __name__ == "__main__":
    """
    Script autonome pour convertir tous les CSV en Parquet
    """
    import sys
    
    print("=" * 60)
    print("  CONVERSION CSV → PARQUET")
    print("=" * 60)
    
    # Répertoires à scanner
    base_dir = Path(__file__).parent.parent
    directories = [
        base_dir / "data" / "processed",
        base_dir / "data" / "processed" / "incendies",
    ]
    
    for directory in directories:
        if directory.exists():
            convert_all_csv_in_directory(directory)
            print()
    
    print("\n🎉 Toutes les conversions sont terminées!")
