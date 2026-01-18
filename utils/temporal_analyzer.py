"""
Module d'analyse temporelle avancée
Séries temporelles, agrégations et détections d'extrêmes
"""

import pandas as pd
import numpy as np
from datetime import timedelta
import warnings
warnings.filterwarnings('ignore')


class TemporalAnalyzer:
    """Analyses temporelles spécialisées"""
    
    @staticmethod
    def moving_average(series, window=7):
        """
        Moyenne mobile
        
        Parameters:
        -----------
        series : pd.Series
        window : int
            Nombre jours
            
        Returns:
        --------
        pd.Series
        """
        return series.rolling(window=window, center=True).mean()
    
    @staticmethod
    def anomaly_by_month(df, variable_col, time_col='valid_time'):
        """
        Calcule anomalie (écart à la moyenne du mois)
        
        Parameters:
        -----------
        df : pd.DataFrame
        variable_col : str
        time_col : str
            
        Returns:
        --------
        pd.Series
        """
        if not pd.api.types.is_datetime64_any_dtype(df[time_col]):
            df = df.copy()
            df[time_col] = pd.to_datetime(df[time_col])
        
        # Ajouter colonne mois
        df_copy = df.copy()
        df_copy['month'] = df_copy[time_col].dt.month
        
        # Moyenne par mois
        monthly_mean = df_copy.groupby('month')[variable_col].transform('mean')
        
        # Anomalie
        anomaly = df[variable_col] - monthly_mean
        
        return anomaly
    
    @staticmethod
    def extreme_value_analysis(daily_df, variable_col, threshold_type='percentile', value=90):
        """
        Analyse des valeurs extrêmes
        
        Parameters:
        -----------
        daily_df : pd.DataFrame
            Données quotidiennes
        variable_col : str
            Colonne à analyser
        threshold_type : str
            'percentile', 'value', 'std' (écart-type)
        value : float
            Seuil
            
        Returns:
        --------
        dict avec statistiques extrêmes
        """
        data = daily_df[variable_col].dropna()
        
        if threshold_type == 'percentile':
            threshold = data.quantile(value / 100)
        elif threshold_type == 'std':
            threshold = data.mean() + value * data.std()
        else:
            threshold = value
        
        extreme_days = data[data >= threshold]
        
        result = {
            'threshold': threshold,
            'count': len(extreme_days),
            'percentage': len(extreme_days) / len(data) * 100,
            'mean': extreme_days.mean(),
            'max': extreme_days.max(),
            'dates': extreme_days.index.tolist(),
        }
        
        return result
    
    @staticmethod
    def peak_detection(series, distance=7):
        """
        Détecte pics locaux dans série
        
        Parameters:
        -----------
        series : pd.Series
        distance : int
            Distance minimale entre pics
            
        Returns:
        --------
        dict
        """
        peaks = []
        
        for i in range(distance, len(series) - distance):
            if series.iloc[i] > series.iloc[i-distance:i].max() and \
               series.iloc[i] > series.iloc[i+1:i+distance+1].max():
                peaks.append({
                    'index': i,
                    'value': series.iloc[i],
                    'date': series.index[i] if hasattr(series.index, '__getitem__') else None
                })
        
        return peaks
    
    @staticmethod
    def trend_analysis(daily_df, variable_col, period='monthly'):
        """
        Analyse tendance (slope) sur période
        
        Parameters:
        -----------
        daily_df : pd.DataFrame
            Données quotidiennes
        variable_col : str
        period : str
            'monthly' ou 'weekly'
            
        Returns:
        --------
        dict avec tendances
        """
        if period == 'monthly':
            grouped = daily_df.groupby(daily_df.index.to_period('M'))
        elif period == 'weekly':
            grouped = daily_df.groupby(daily_df.index.to_period('W'))
        else:
            raise ValueError("period doit être 'monthly' ou 'weekly'")
        
        trends = []
        
        for period_name, group_data in grouped:
            if len(group_data) > 1:
                x = np.arange(len(group_data))
                y = group_data[variable_col].values
                
                # Regression linéaire simple
                z = np.polyfit(x, y, 1)
                slope = z[0]
                
                trends.append({
                    'period': str(period_name),
                    'slope': slope,
                    'mean': group_data[variable_col].mean(),
                    'std': group_data[variable_col].std(),
                })
        
        return pd.DataFrame(trends)
    
    @staticmethod
    def wet_dry_periods(daily_df, tp_col, threshold_mm=0.1):
        """
        Identifie périodes humides/sèches
        
        Parameters:
        -----------
        daily_df : pd.DataFrame
        tp_col : str
            Colonne précipitations
        threshold_mm : float
            Seuil pour "jour humide"
            
        Returns:
        --------
        list de périodes
        """
        if isinstance(tp_col, tuple):
            precip = daily_df[tp_col]
        else:
            precip = daily_df[tp_col]
        
        is_wet = precip > threshold_mm
        
        periods = []
        current_type = None
        current_start = None
        
        for idx, (date, is_wet_day) in enumerate(is_wet.items()):
            if current_start is None:
                current_start = idx
                current_type = is_wet_day
            elif is_wet_day != current_type:
                # Changement de régime
                periods.append({
                    'type': 'wet' if current_type else 'dry',
                    'start_idx': current_start,
                    'end_idx': idx,
                    'duration_days': idx - current_start,
                    'mean_precip': precip.iloc[current_start:idx].mean(),
                })
                current_start = idx
                current_type = is_wet_day
        
        # Ajouter dernière période
        if current_start is not None:
            periods.append({
                'type': 'wet' if current_type else 'dry',
                'start_idx': current_start,
                'end_idx': len(is_wet),
                'duration_days': len(is_wet) - current_start,
                'mean_precip': precip.iloc[current_start:].mean(),
            })
        
        return periods
    
    @staticmethod
    def calculate_cumulative(daily_df, variable_col, col_suffix='cumul'):
        """
        Calcule cumul d'une variable
        
        Parameters:
        -----------
        daily_df : pd.DataFrame
        variable_col : str
        col_suffix : str
            
        Returns:
        --------
        pd.DataFrame avec colonne cumul
        """
        result = daily_df.copy()
        
        if isinstance(variable_col, tuple):
            var_data = daily_df[variable_col]
        else:
            var_data = daily_df[variable_col]
        
        cumul_name = f"{variable_col}_{col_suffix}" if isinstance(variable_col, str) \
                    else f"{'_'.join(variable_col)}_{col_suffix}"
        
        result[cumul_name] = var_data.cumsum()
        
        return result
    
    @staticmethod
    def monthly_comparison(daily_df, variable_col, agg_func='mean'):
        """
        Compare statistiques par mois
        
        Parameters:
        -----------
        daily_df : pd.DataFrame
        variable_col : str
        agg_func : str
            'mean', 'sum', 'std', etc.
            
        Returns:
        --------
        pd.DataFrame
        """
        if isinstance(variable_col, tuple):
            var_data = daily_df[variable_col]
        else:
            var_data = daily_df[variable_col]
        
        # Ajouter mois si index datetime
        if pd.api.types.is_datetime64_any_dtype(daily_df.index):
            monthly = var_data.groupby(daily_df.index.month).agg(agg_func)
            monthly.index = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 
                            'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
        else:
            monthly = None
        
        return monthly
    
    @staticmethod
    def heat_wave_detection(daily_df, temp_col, threshold_days=5, threshold_temp=25):
        """
        Détecte vagues de chaleur (jours chauds consécutifs)
        
        Parameters:
        -----------
        daily_df : pd.DataFrame
        temp_col : str
            Colonne température (max)
        threshold_days : int
            Nombre jours minimum
        threshold_temp : float
            Température seuil (°C)
            
        Returns:
        --------
        list d'événements
        """
        if isinstance(temp_col, tuple):
            temps = daily_df[temp_col]
        else:
            temps = daily_df[temp_col]
        
        is_hot = temps > threshold_temp
        
        events = []
        current_start = None
        
        for idx, (date, is_hot_day) in enumerate(is_hot.items()):
            if is_hot_day:
                if current_start is None:
                    current_start = idx
            else:
                if current_start is not None:
                    duration = idx - current_start
                    if duration >= threshold_days:
                        events.append({
                            'start_idx': current_start,
                            'end_idx': idx,
                            'duration_days': duration,
                            'max_temp': temps.iloc[current_start:idx].max(),
                            'mean_temp': temps.iloc[current_start:idx].mean(),
                        })
                    current_start = None
        
        # Ajouter dernier événement
        if current_start is not None:
            duration = len(is_hot) - current_start
            if duration >= threshold_days:
                events.append({
                    'start_idx': current_start,
                    'end_idx': len(is_hot),
                    'duration_days': duration,
                    'max_temp': temps.iloc[current_start:].max(),
                    'mean_temp': temps.iloc[current_start:].mean(),
                })
        
        return events


class SpatialTemporalAnalyzer:
    """Analyses combinant espace et temps"""
    
    @staticmethod
    def grid_statistics(df, 
                       lat_col='latitude', 
                       lon_col='longitude',
                       variable_col=None,
                       agg_func='mean',
                       grid_size=0.5):
        """
        Statistiques variables sur grille spatiale
        
        Parameters:
        -----------
        df : pd.DataFrame
        lat_col, lon_col : str
        variable_col : str
        agg_func : str
        grid_size : float
            Taille cellule grille (degrés)
            
        Returns:
        --------
        pd.DataFrame avec grille
        """
        # Créer bins latitude/longitude
        lat_bins = np.arange(df[lat_col].min(), 
                            df[lat_col].max() + grid_size, 
                            grid_size)
        lon_bins = np.arange(df[lon_col].min(), 
                            df[lon_col].max() + grid_size, 
                            grid_size)
        
        # Assigner chaque point à une cellule grille
        df_copy = df.copy()
        df_copy['lat_bin'] = pd.cut(df_copy[lat_col], bins=lat_bins)
        df_copy['lon_bin'] = pd.cut(df_copy[lon_col], bins=lon_bins)
        
        # Agréger par cellule
        if variable_col:
            grid_stats = df_copy.groupby(['lat_bin', 'lon_bin'])[variable_col].agg(agg_func)
        else:
            grid_stats = df_copy.groupby(['lat_bin', 'lon_bin']).size()
        
        return grid_stats
    
    @staticmethod
    def temporal_evolution_by_region(df, 
                                    regions_dict,
                                    time_col='valid_time',
                                    lat_col='latitude',
                                    lon_col='longitude',
                                    variable_col=None):
        """
        Évolution temporelle d'une variable par région
        
        Parameters:
        -----------
        df : pd.DataFrame
        regions_dict : dict
            {'name': {'lat_min', 'lat_max', 'lon_min', 'lon_max'}}
        time_col : str
        variable_col : str
            
        Returns:
        --------
        dict avec évolution par région
        """
        results = {}
        
        for region_name, bounds in regions_dict.items():
            # Filtrer région
            mask = (df[lat_col] >= bounds['lat_min']) & \
                   (df[lat_col] <= bounds['lat_max']) & \
                   (df[lon_col] >= bounds['lon_min']) & \
                   (df[lon_col] <= bounds['lon_max'])
            
            region_data = df[mask].copy()
            
            if len(region_data) > 0:
                # Agréger par temps
                if not pd.api.types.is_datetime64_any_dtype(region_data[time_col]):
                    region_data[time_col] = pd.to_datetime(region_data[time_col])
                
                temporal = region_data.groupby(region_data[time_col].dt.date)[variable_col].agg(['mean', 'std', 'min', 'max'])
                
                results[region_name] = temporal
        
        return results
