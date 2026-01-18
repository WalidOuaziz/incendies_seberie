"""
Analyse spatiale et cartographie
Cartes, grilles et analyses géographiques
"""

import pandas as pd
import numpy as np
import warnings
warnings.filterwarnings('ignore')


class SpatialAnalyzer:
    """Analyses spatiales et cartographiques"""
    
    @staticmethod
    def create_spatial_grid(df, 
                           lat_col='latitude',
                           lon_col='longitude',
                           variable_col=None,
                           agg_func='mean',
                           resolution=0.5):
        """
        Crée grille spatiale régulière
        
        Parameters:
        -----------
        df : pd.DataFrame
        lat_col, lon_col : str
            Colonnes géographiques
        variable_col : str
            Variable à gridder
        agg_func : str
            Fonction agrégation ('mean', 'sum', 'max', etc.)
        resolution : float
            Résolution grille en degrés
            
        Returns:
        --------
        pd.DataFrame avec colonnes lat, lon, value
        """
        # Créer grille
        lat_min, lat_max = df[lat_col].min(), df[lat_col].max()
        lon_min, lon_max = df[lon_col].min(), df[lon_col].max()
        
        lat_edges = np.arange(lat_min, lat_max + resolution, resolution)
        lon_edges = np.arange(lon_min, lon_max + resolution, resolution)
        
        lat_centers = lat_edges[:-1] + resolution / 2
        lon_centers = lon_edges[:-1] + resolution / 2
        
        # Assigner cellules
        df_copy = df.copy()
        df_copy['lat_idx'] = pd.cut(df_copy[lat_col], bins=lat_edges, labels=False)
        df_copy['lon_idx'] = pd.cut(df_copy[lon_col], bins=lon_edges, labels=False)
        
        # Agréger
        if variable_col:
            grid = df_copy.groupby(['lat_idx', 'lon_idx'])[variable_col].agg(agg_func)
        else:
            grid = df_copy.groupby(['lat_idx', 'lon_idx']).size()
        
        # Recréer coordonnées
        grid_df = grid.reset_index()
        grid_df['latitude'] = grid_df['lat_idx'].map(dict(enumerate(lat_centers)))
        grid_df['longitude'] = grid_df['lon_idx'].map(dict(enumerate(lon_centers)))
        
        grid_df = grid_df.rename(columns={0: 'value'} if variable_col is None else {variable_col: 'value'})
        
        return grid_df[['latitude', 'longitude', 'value']]
    
    @staticmethod
    def calculate_anomaly_map(current_data, 
                             reference_data,
                             lat_col='latitude',
                             lon_col='longitude',
                             variable_col=None,
                             resolution=0.5):
        """
        Calcule carte anomalies (écart à climatologie)
        
        Parameters:
        -----------
        current_data : pd.DataFrame
            Données actuelles (p.ex. 2021)
        reference_data : pd.DataFrame
            Données climatologie (p.ex. moyenne 1980-2020)
        variable_col : str
        resolution : float
            
        Returns:
        --------
        pd.DataFrame avec anomalies
        """
        # Gridder données
        current_grid = SpatialAnalyzer.create_spatial_grid(
            current_data, lat_col, lon_col, variable_col, 'mean', resolution
        )
        reference_grid = SpatialAnalyzer.create_spatial_grid(
            reference_data, lat_col, lon_col, variable_col, 'mean', resolution
        )
        
        # Fusionner et calculer anomalies
        merged = current_grid.merge(
            reference_grid,
            on=['latitude', 'longitude'],
            suffixes=('_current', '_ref')
        )
        
        merged['anomaly'] = merged['value_current'] - merged['value_ref']
        
        return merged[['latitude', 'longitude', 'anomaly']]
    
    @staticmethod
    def wind_rose_data(df, u_col='u10', v_col='v10', 
                      direction_bins=16, speed_bins=None):
        """
        Prépare données pour rose des vents
        
        Parameters:
        -----------
        df : pd.DataFrame
        u_col, v_col : str
            Composantes vent
        direction_bins : int
            Nombre directions (8, 16, 32)
        speed_bins : list
            Limites vitesse (défaut: [0, 2, 5, 10, 15])
            
        Returns:
        --------
        dict pour rose des vents
        """
        if speed_bins is None:
            speed_bins = [0, 2, 5, 10, 15, 100]
        
        # Calculer direction et vitesse
        direction = np.arctan2(df[u_col], df[v_col]) * 180 / np.pi
        direction = direction % 360
        
        speed = np.sqrt(df[u_col]**2 + df[v_col]**2)
        
        # Binning direction
        angle_step = 360 / direction_bins
        dir_bins = np.arange(0, 360 + angle_step, angle_step)
        direction_cat = pd.cut(direction, bins=dir_bins, labels=False, include_lowest=True)
        
        # Binning vitesse
        speed_cat = pd.cut(speed, bins=speed_bins, labels=False, include_lowest=True)
        
        # Croiser direction × vitesse
        result = pd.crosstab(
            direction_cat,
            speed_cat,
            normalize='index'
        ) * 100
        
        return {
            'direction_bins': direction_bins,
            'speed_bins': speed_bins,
            'frequency': result,
            'mean_speed': speed.mean(),
            'max_speed': speed.max(),
        }
    
    @staticmethod
    def regional_statistics(df, 
                           regions_dict,
                           lat_col='latitude',
                           lon_col='longitude',
                           variable_cols=None):
        """
        Statistiques par région définie
        
        Parameters:
        -----------
        df : pd.DataFrame
        regions_dict : dict
            {'region_name': {'lat_min', 'lat_max', 'lon_min', 'lon_max'}}
        variable_cols : list
            Variables à analyser
            
        Returns:
        --------
        dict avec stats par région
        """
        results = {}
        
        for region_name, bounds in regions_dict.items():
            mask = (df[lat_col] >= bounds['lat_min']) & \
                   (df[lat_col] <= bounds['lat_max']) & \
                   (df[lon_col] >= bounds['lon_min']) & \
                   (df[lon_col] <= bounds['lon_max'])
            
            region_data = df[mask]
            
            if len(region_data) > 0 and variable_cols:
                stats = {}
                for var in variable_cols:
                    if var in region_data.columns:
                        stats[var] = {
                            'mean': region_data[var].mean(),
                            'std': region_data[var].std(),
                            'min': region_data[var].min(),
                            'max': region_data[var].max(),
                            'q25': region_data[var].quantile(0.25),
                            'q75': region_data[var].quantile(0.75),
                        }
                results[region_name] = stats
        
        return results
    
    @staticmethod
    def hotspot_detection(df, 
                         variable_col,
                         lat_col='latitude',
                         lon_col='longitude',
                         method='zscore',
                         threshold=2.0):
        """
        Détecte zones chaudes (hotspots) spatiaux
        
        Parameters:
        -----------
        df : pd.DataFrame
        variable_col : str
            Variable à analyser
        method : str
            'zscore' ou 'percentile'
        threshold : float
            Seuil détection
            
        Returns:
        --------
        pd.DataFrame points anomalies
        """
        if method == 'zscore':
            mean = df[variable_col].mean()
            std = df[variable_col].std()
            z_scores = (df[variable_col] - mean) / std
            hotspots = df[z_scores > threshold]
        
        elif method == 'percentile':
            threshold_value = df[variable_col].quantile(threshold / 100)
            hotspots = df[df[variable_col] >= threshold_value]
        
        return hotspots[[lat_col, lon_col, variable_col]]
    
    @staticmethod
    def spatial_interpolation_simple(df,
                                    lat_col='latitude',
                                    lon_col='longitude',
                                    variable_col=None,
                                    method='nearest',
                                    resolution=0.1):
        """
        Interpolation spatiale simple (NN ou moyenne)
        
        Parameters:
        -----------
        df : pd.DataFrame
        variable_col : str
        method : str
            'nearest' ou 'weighted'
        resolution : float
            Résolution grille
            
        Returns:
        --------
        pd.DataFrame grille interpolée
        """
        # Créer grille cible
        lat_grid = np.arange(df[lat_col].min(), df[lat_col].max() + resolution, resolution)
        lon_grid = np.arange(df[lon_col].min(), df[lon_col].max() + resolution, resolution)
        
        lat_mesh, lon_mesh = np.meshgrid(lat_grid, lon_grid)
        
        if method == 'nearest':
            # Nearest neighbor
            from scipy.spatial import cKDTree
            
            points = df[[lat_col, lon_col]].values
            tree = cKDTree(points)
            
            grid_points = np.column_stack([lat_mesh.ravel(), lon_mesh.ravel()])
            distances, indices = tree.query(grid_points, k=1)
            
            values = df[variable_col].values[indices]
            values_mesh = values.reshape(lat_mesh.shape)
        
        else:  # weighted
            # Moyenne pondérée par distance
            values_mesh = np.zeros_like(lat_mesh, dtype=float)
            
            for i in range(lat_mesh.shape[0]):
                for j in range(lat_mesh.shape[1]):
                    grid_lat, grid_lon = lat_mesh[i, j], lon_mesh[i, j]
                    
                    distances = np.sqrt(
                        (df[lat_col] - grid_lat)**2 + 
                        (df[lon_col] - grid_lon)**2
                    )
                    
                    # Poids inverses distance
                    weights = 1 / (distances + 1e-6)
                    weights /= weights.sum()
                    
                    values_mesh[i, j] = (df[variable_col] * weights).sum()
        
        return {
            'lat_grid': lat_grid,
            'lon_grid': lon_grid,
            'values': values_mesh
        }
    
    @staticmethod
    def distance_to_coast(df, 
                         lat_col='latitude',
                         lon_col='longitude',
                         coast_mask=None):
        """
        Calcule distance à côte (si données côtes disponibles)
        
        Parameters:
        -----------
        df : pd.DataFrame
        coast_mask : array-like, optionnel
            Grille côtes (0=terrestre, 1=océan)
            
        Returns:
        --------
        pd.Series distances
        """
        if coast_mask is None:
            # Approximation basique: distance aux limites zone d'étude
            lat_range = df[lat_col].max() - df[lat_col].min()
            lon_range = df[lon_col].max() - df[lon_col].min()
            
            distances = np.minimum(
                np.minimum(df[lat_col] - df[lat_col].min(),
                          df[lat_col].max() - df[lat_col]),
                np.minimum(df[lon_col] - df[lon_col].min(),
                          df[lon_col].max() - df[lon_col])
            )
        else:
            # Utiliser grille côtes fournie
            from scipy.ndimage import distance_transform_edt
            distances = distance_transform_edt(coast_mask)
        
        return distances
