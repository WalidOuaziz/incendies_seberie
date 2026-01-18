"""
ERA5 Data Processing Module
Conversion, aggregation et dérivation de variables météorologiques
"""

import pandas as pd
import numpy as np
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

class ERA5Processor:
    """Classe pour traiter les données ERA5"""
    
    def __init__(self, df):
        """
        Initialise avec un DataFrame ERA5
        
        Parameters:
        -----------
        df : pd.DataFrame
            DataFrame contenant les colonnes ERA5 (u10, v10, t2m, d2m, tp, sp, etc.)
        """
        self.df = df.copy()
        self._validate_columns()
    
    def _validate_columns(self):
        """Vérifie la présence des colonnes minimales"""
        # Accepter soit 'valid_time' soit 'date'
        has_time = 'valid_time' in self.df.columns or 'date' in self.df.columns
        has_coords = 'latitude' in self.df.columns and 'longitude' in self.df.columns
        
        if not has_time:
            raise ValueError("Colonne temporelle manquante: besoin de 'valid_time' ou 'date'")
        if not has_coords:
            raise ValueError("Colonnes spatiales manquantes: besoin de 'latitude' et 'longitude'")
    
    # ========== CONVERSIONS DE UNITS ==========
    
    def convert_temperature(self, col_name='t2m', inplace=True):
        """
        Convertit température Kelvin → Celsius
        
        Parameters:
        -----------
        col_name : str
            Nom colonne (défaut 't2m')
        inplace : bool
            Modifie DataFrame original
            
        Returns:
        --------
        pd.Series ou None
        """
        result = self.df[col_name] - 273.15
        new_col = f"{col_name}_C"
        
        if inplace:
            self.df[new_col] = result
            return None
        else:
            return result
    
    def convert_precipitation(self, col_name='tp', inplace=True):
        """
        Convertit précipitations m → mm
        
        Parameters:
        -----------
        col_name : str
            Nom colonne (défaut 'tp')
        inplace : bool
            
        Returns:
        --------
        pd.Series ou None
        """
        result = self.df[col_name] * 1000
        new_col = f"{col_name}_mm"
        
        if inplace:
            self.df[new_col] = result
            return None
        else:
            return result
    
    def convert_pressure(self, col_name='sp', inplace=True):
        """
        Convertit pression Pa → hPa
        
        Parameters:
        -----------
        col_name : str
            Nom colonne (défaut 'sp')
        inplace : bool
            
        Returns:
        --------
        pd.Series ou None
        """
        result = self.df[col_name] / 100
        new_col = f"{col_name}_hPa"
        
        if inplace:
            self.df[new_col] = result
            return None
        else:
            return result
    
    # ========== DÉRIVÉES VENT ==========
    
    def calculate_wind_speed(self, u10_col='u10', v10_col='v10', inplace=True):
        """
        Calcule vitesse du vent à partir composantes
        
        Formule: speed = sqrt(u10² + v10²)
        
        Parameters:
        -----------
        u10_col : str
            Colonne composante E-O
        v10_col : str
            Colonne composante N-S
        inplace : bool
            
        Returns:
        --------
        pd.Series ou None
        """
        result = np.sqrt(self.df[u10_col]**2 + self.df[v10_col]**2)
        
        if inplace:
            self.df['wind_speed'] = result
            return None
        else:
            return result
    
    def calculate_wind_direction(self, u10_col='u10', v10_col='v10', inplace=True):
        """
        Calcule direction du vent
        
        Convention: 0°=Nord, 90°=Est, 180°=Sud, 270°=Ouest
        Formule: dir = atan2(u10, v10) * 180/π
        
        Parameters:
        -----------
        u10_col, v10_col : str
            Colonnes composantes
        inplace : bool
            
        Returns:
        --------
        pd.Series ou None
        """
        # atan2(u, v) pour convention météo
        result = np.arctan2(self.df[u10_col], self.df[v10_col]) * 180 / np.pi
        
        # Ajuste négatifs: -180 à 0 devient 180 à 360
        result = result % 360
        
        if inplace:
            self.df['wind_direction'] = result
            return None
        else:
            return result
    
    # ========== HUMIDITÉ RELATIVE ==========
    
    def calculate_relative_humidity(self, t2m_col='t2m', d2m_col='d2m', inplace=True):
        """
        Calcule humidité relative à partir température et point de rosée
        
        Formule Magnus (très précise):
        RH = 100 * exp((17.625*Td)/(243.04+Td)) / exp((17.625*T)/(243.04+T))
        
        Où T et Td en °C
        
        Parameters:
        -----------
        t2m_col : str
            Colonne température (en Kelvin, convertie ici)
        d2m_col : str
            Colonne point de rosée (en Kelvin, convertie ici)
        inplace : bool
            
        Returns:
        --------
        pd.Series ou None
        """
        # Convertir Kelvin → Celsius
        T_C = self.df[t2m_col] - 273.15
        Td_C = self.df[d2m_col] - 273.15
        
        # Formule Magnus
        numerator = 17.625 * Td_C / (243.04 + Td_C)
        denominator = 17.625 * T_C / (243.04 + T_C)
        
        result = 100 * np.exp(numerator) / np.exp(denominator)
        
        # Limiter 0-100%
        result = result.clip(0, 100)
        
        if inplace:
            self.df['relative_humidity'] = result
            return None
        else:
            return result
    
    # ========== AGRÉGATIONS TEMPORELLES ==========
    
    def aggregate_to_daily(self, time_col='valid_time', agg_dict=None):
        """
        Agrège données horaires → quotidiennes
        
        Parameters:
        -----------
        time_col : str
            Nom colonne temps
        agg_dict : dict
            Dictionnaire {colonne: fonction_agg}
            Défaut: {'t2m_C': ['mean', 'max', 'min'], 'tp_mm': 'sum', ...}
            
        Returns:
        --------
        pd.DataFrame
        """
        if agg_dict is None:
            agg_dict = {
                't2m_C': ['mean', 'max', 'min'],
                'd2m_C': 'mean',
                'wind_speed': ['mean', 'max'],
                'wind_direction': 'mean',
                'relative_humidity': ['mean', 'min'],
                'tp_mm': 'sum',
                'sp_hPa': 'mean',
                'skt_C': 'mean',
                'swvl1': 'mean',
            }
        
        # Convertir temps en datetime si nécessaire
        if not pd.api.types.is_datetime64_any_dtype(self.df[time_col]):
            self.df[time_col] = pd.to_datetime(self.df[time_col])
        
        # Grouper par jour
        daily = self.df.set_index(time_col).groupby(
            pd.Grouper(freq='D')
        ).agg(agg_dict)
        
        daily = daily.reset_index()
        daily['date'] = daily[time_col].dt.date
        
        return daily
    
    def aggregate_to_monthly(self, time_col='valid_time', agg_dict=None):
        """
        Agrège données → mensuelles
        
        Parameters:
        -----------
        time_col : str
        agg_dict : dict
            
        Returns:
        --------
        pd.DataFrame
        """
        if agg_dict is None:
            agg_dict = {
                't2m_C': ['mean', 'max', 'min'],
                'relative_humidity': 'mean',
                'tp_mm': 'sum',
                'wind_speed': 'mean',
                'sp_hPa': 'mean',
            }
        
        if not pd.api.types.is_datetime64_any_dtype(self.df[time_col]):
            self.df[time_col] = pd.to_datetime(self.df[time_col])
        
        monthly = self.df.set_index(time_col).groupby(
            pd.Grouper(freq='M')
        ).agg(agg_dict)
        
        monthly = monthly.reset_index()
        
        return monthly
    
    # ========== INDICATEURS EXTRÊMES ==========
    
    def count_extreme_days(self, daily_df=None):
        """
        Compte jours avec conditions extrêmes
        
        Parameters:
        -----------
        daily_df : pd.DataFrame
            DataFrame quotidien (généralement sortie aggregate_to_daily)
            
        Returns:
        --------
        dict avec comptages
        """
        if daily_df is None:
            daily_df = self.aggregate_to_daily()
        
        extremes = {
            'days_temp_gt_25': (daily_df[('t2m_C', 'max')] > 25).sum(),
            'days_temp_gt_20': (daily_df[('t2m_C', 'max')] > 20).sum(),
            'days_rh_lt_30': (daily_df[('relative_humidity', 'min')] < 30).sum(),
            'days_rh_lt_20': (daily_df[('relative_humidity', 'min')] < 20).sum(),
            'days_no_rain': (daily_df[('tp_mm', 'sum')] < 0.1).sum(),
            'days_wind_gt_5': (daily_df[('wind_speed', 'max')] > 5).sum(),
        }
        
        return extremes
    
    def consecutive_dry_days(self, daily_df=None, threshold=0.1):
        """
        Calcule nombre maximal de jours consécutifs sans pluie
        
        Parameters:
        -----------
        daily_df : pd.DataFrame
            DataFrame quotidien
        threshold : float
            Minimum mm pour compter comme "jour de pluie"
            
        Returns:
        --------
        list de sequences (début, fin, durée)
        """
        if daily_df is None:
            daily_df = self.aggregate_to_daily()
        
        is_dry = daily_df[('tp_mm', 'sum')] < threshold
        sequences = []
        current_start = None
        
        for idx, is_dry_day in enumerate(is_dry):
            if is_dry_day:
                if current_start is None:
                    current_start = idx
            else:
                if current_start is not None:
                    duration = idx - current_start
                    sequences.append({
                        'start_idx': current_start,
                        'end_idx': idx,
                        'duration_days': duration
                    })
                    current_start = None
        
        if current_start is not None:
            duration = len(is_dry) - current_start
            sequences.append({
                'start_idx': current_start,
                'end_idx': len(is_dry),
                'duration_days': duration
            })
        
        return sequences
    
    # ========== INDICES COMPOSITES ==========
    
    def calculate_fire_danger_index(self, 
                                     daily_df=None,
                                     method='simplified'):
        """
        Calcule indice de danger incendie
        
        Méthode 'simplified':
        FireDanger = (T - 15) * Wind / (RH + 1) * (TP_7j + 1)
        
        Parameters:
        -----------
        daily_df : pd.DataFrame
            DataFrame quotidien
        method : str
            'simplified' ou autre
            
        Returns:
        --------
        pd.DataFrame avec colonne 'fire_danger_index'
        """
        if daily_df is None:
            daily_df = self.aggregate_to_daily()
        
        daily_df = daily_df.copy()
        
        # Aplatir colonnes MultiIndex si nécessaire
        if isinstance(daily_df.columns, pd.MultiIndex):
            daily_df.columns = ['_'.join(col).strip('_') for col in daily_df.columns.values]
        
        # Cumul pluie 7 jours
        tp = daily_df[('tp_mm', 'sum')] if isinstance(daily_df.columns, pd.MultiIndex) \
            else daily_df['tp_mm_sum']
        tp_7j = tp.rolling(window=7, min_periods=1).sum()
        
        # Variables
        t = daily_df[('t2m_C', 'mean')] if isinstance(daily_df.columns, pd.MultiIndex) \
            else daily_df['t2m_C_mean']
        wind = daily_df[('wind_speed', 'mean')] if isinstance(daily_df.columns, pd.MultiIndex) \
            else daily_df['wind_speed_mean']
        rh = daily_df[('relative_humidity', 'mean')] if isinstance(daily_df.columns, pd.MultiIndex) \
            else daily_df['relative_humidity_mean']
        
        # Formule
        fire_danger = ((t - 15) * wind) / ((rh + 1) * (tp_7j + 1))
        
        # Remplacer négatifs par 0
        fire_danger = fire_danger.clip(lower=0)
        
        daily_df['fire_danger_index'] = fire_danger
        
        return daily_df
    
    def classify_fire_danger(self, fire_danger_values):
        """
        Classe indice danger en catégories
        
        Parameters:
        -----------
        fire_danger_values : pd.Series
            Valeurs indice
            
        Returns:
        --------
        pd.Series avec catégories
        """
        categories = pd.cut(
            fire_danger_values,
            bins=[0, 1, 5, 20, np.inf],
            labels=['Low', 'Moderate', 'High', 'Extreme'],
            include_lowest=True
        )
        
        return categories
    
    # ========== ANOMALIES ==========
    
    def calculate_anomaly(self, 
                         variable_col, 
                         reference_df=None,
                         reference_period=None):
        """
        Calcule anomalie par rapport à climatologie
        
        Parameters:
        -----------
        variable_col : str
            Colonne variable
        reference_df : pd.DataFrame
            Optionnel - moyenne climatologique
        reference_period : str
            Optionnel - période pour calculer moyenne ref
            Format: '2000-01-01:2020-12-31'
            
        Returns:
        --------
        pd.Series anomalies
        """
        if reference_df is not None:
            ref_mean = reference_df[variable_col].mean()
        else:
            ref_mean = self.df[variable_col].mean()
        
        anomaly = self.df[variable_col] - ref_mean
        
        return anomaly
    
    # ========== UTILITAIRES ==========
    
    def apply_all_conversions(self):
        """
        Applique toutes conversions standard
        
        Returns:
        --------
        self (pour chaînage)
        """
        print("Conversion températures...")
        self.convert_temperature('t2m')
        self.convert_temperature('d2m')
        self.convert_temperature('skt')
        
        for i in range(1, 5):
            if f'stl{i}' in self.df.columns:
                self.convert_temperature(f'stl{i}')
        
        print("Conversion précipitations...")
        self.convert_precipitation('tp')
        
        print("Conversion pression...")
        self.convert_pressure('sp')
        
        print("Calcul vent...")
        self.calculate_wind_speed()
        self.calculate_wind_direction()
        
        print("Calcul humidité relative...")
        self.calculate_relative_humidity()
        
        return self
    
    def get_processed_df(self):
        """Retourne le DataFrame traité"""
        return self.df
    
    def summary_stats(self, daily_df=None):
        """
        Résumé statistiques par variable
        
        Parameters:
        -----------
        daily_df : pd.DataFrame
            
        Returns:
        --------
        pd.DataFrame
        """
        if daily_df is None:
            daily_df = self.aggregate_to_daily()
        
        summary = {}
        
        for col in daily_df.columns:
            if isinstance(col, tuple):
                var_name = f"{col[0]}_{col[1]}"
            else:
                var_name = col
            
            if daily_df[col].dtype in ['float64', 'float32', 'int64']:
                summary[var_name] = {
                    'mean': daily_df[col].mean(),
                    'std': daily_df[col].std(),
                    'min': daily_df[col].min(),
                    'max': daily_df[col].max(),
                    'q25': daily_df[col].quantile(0.25),
                    'q75': daily_df[col].quantile(0.75),
                }
        
        return pd.DataFrame(summary).T


# ========== FONCTIONS UTILITAIRES ==========

def get_fire_phases():
    """
    Retourne les phases d'incendies Yakoutie 2021
    
    Returns:
    --------
    dict avec dates phases
    """
    phases = {
        'Pre-fire': ('2021-04-01', '2021-05-15'),
        'Initiation': ('2021-05-16', '2021-06-15'),
        'Peak': ('2021-06-16', '2021-08-15'),
        'Decline': ('2021-08-16', '2021-09-15'),
        'Post-fire': ('2021-09-16', '2021-10-31'),
    }
    
    return phases

def filter_by_phase(df, phase_name, time_col='valid_time'):
    """
    Filtre données pour une phase
    
    Parameters:
    -----------
    df : pd.DataFrame
    phase_name : str
        Nom phase (voir get_fire_phases)
    time_col : str
        
    Returns:
    --------
    pd.DataFrame filtré
    """
    phases = get_fire_phases()
    
    if phase_name not in phases:
        raise ValueError(f"Phase unknown: {phase_name}")
    
    start, end = phases[phase_name]
    
    if not pd.api.types.is_datetime64_any_dtype(df[time_col]):
        df_copy = df.copy()
        df_copy[time_col] = pd.to_datetime(df_copy[time_col])
    else:
        df_copy = df.copy()
    
    mask = (df_copy[time_col] >= start) & (df_copy[time_col] <= end)
    
    return df_copy[mask]
