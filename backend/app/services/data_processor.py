import pandas as pd
from typing import List, Dict, Any
from datetime import datetime
import numpy as np
import logging
from collections import defaultdict

logger = logging.getLogger(__name__)

class DataProcessor:
    def __init__(self):
        # List of supported timestamp formats
        self.time_formats = [
            "%d-%m-%Y %H:%M",      # 25-04-2021 14:45
            "%d/%m/%Y %H:%M",      # 25/04/2021 14:45
            "%m/%d/%Y %H:%M:%S",   # 04/25/2021 14:45:00
            "%m/%d/%Y %H:%M",      # 04/25/2021 14:45
            "%Y-%m-%d %H:%M:%S",   # 2021-04-25 14:45:00
        ]
        self.interval_minutes = 15
        self.dominant_format = None

    def _parse_timestamp(self, ts_str):
        """Parse timestamp using detected format"""
        if not isinstance(ts_str, str):
            return None
            
        ts_str = ' '.join(ts_str.strip().split())  # Clean whitespace
        
        if self.dominant_format:
            try:
                return datetime.strptime(ts_str, self.dominant_format)
            except ValueError:
                pass
                
        for fmt in self.time_formats:
            try:
                return datetime.strptime(ts_str, fmt)
            except ValueError:
                continue
        return None

    def _detect_dominant_format(self, df: pd.DataFrame):
        """Detect most common timestamp format in the data"""
        format_counts = defaultdict(int)
        
        for ts in df['timestamp'].head(100):  # Check first 100 rows
            if not isinstance(ts, str):
                continue
                
            ts = ' '.join(ts.strip().split())
            for fmt in self.time_formats:
                try:
                    datetime.strptime(ts, fmt)
                    format_counts[fmt] += 1
                    break
                except ValueError:
                    continue
                    
        if format_counts:
            self.dominant_format = max(format_counts.items(), key=lambda x: x[1])[0]
            logger.info(f"Detected dominant timestamp format: {self.dominant_format}")

    def correct_anomalies(self, df: pd.DataFrame, anomalies: List[Dict[str, Any]]) -> pd.DataFrame:
        """
        Correct detected anomalies in the DataFrame.
        
        Args:
            df: Raw DataFrame with time series data
            anomalies: List of detected anomalies
            
        Returns:
            Corrected DataFrame
        """
        corrected_df = df.copy()
        
        # First detect the dominant timestamp format
        self._detect_dominant_format(corrected_df)
        
        # Convert all timestamps to datetime objects
        corrected_df['parsed_timestamp'] = corrected_df['timestamp'].apply(self._parse_timestamp)
        
        for anomaly in anomalies:
            if anomaly['type'] == 'missing_timestamp':
                # Parse the missing timestamp string to datetime
                try:
                    missing_dt = datetime.strptime(anomaly['timestamp'], self.dominant_format)
                except ValueError:
                    logger.warning(f"Could not parse missing timestamp: {anomaly['timestamp']}")
                    continue
                    
                # Find surrounding data points
                prev_data = corrected_df[corrected_df['parsed_timestamp'] < missing_dt]
                next_data = corrected_df[corrected_df['parsed_timestamp'] > missing_dt]
                
                if not prev_data.empty and not next_data.empty:
                    prev_idx = prev_data.index[-1]
                    next_idx = next_data.index[0]
                    
                    # Linear interpolation for missing values
                    prev_load = corrected_df.at[prev_idx, 'load_kw']
                    next_load = corrected_df.at[next_idx, 'load_kw']
                    interpolated_load = (prev_load + next_load) / 2
                    
                    prev_prod = corrected_df.at[prev_idx, 'production_kw']
                    next_prod = corrected_df.at[next_idx, 'production_kw']
                    interpolated_prod = (prev_prod + next_prod) / 2
                    
                    new_row = {
                        'timestamp': anomaly['timestamp'],
                        'load_kw': interpolated_load,
                        'production_kw': interpolated_prod,
                        'parsed_timestamp': missing_dt
                    }
                    corrected_df = pd.concat([corrected_df, pd.DataFrame([new_row])], ignore_index=True)
            
            elif anomaly['type'] == 'invalid_value':
                # Replace invalid values with rolling average
                idx = anomaly['index']
                window_size = 4  # 1 hour window  ==> 15 + 15 + 15 +15  = one hour 
                
                # Make a copy and temporarily remove the bad value
                series = corrected_df['load_kw'].copy()
                series.loc[idx] = np.nan
                  # Get rolling mean centered on idx
                rolling_mean_at_idx = (
                    series.rolling(window=window_size, min_periods=1, center=True)
                        .mean()
                        .loc[idx]
                    # Replace the anomaly with local average
                )
                corrected_df.at[idx, 'load_kw'] = rolling_mean_at_idx
        
        # Sort by timestamp after corrections
        corrected_df = corrected_df.sort_values('parsed_timestamp').reset_index(drop=True)
        corrected_df.drop(columns=['parsed_timestamp'], inplace=True)
        
        return corrected_df
    
    def calculate_daily_metrics(self, df: pd.DataFrame) -> List[Dict[str, Any]]:
        """
        Calculate daily peak load and energy consumption/production.
        
        Args:
            df: Corrected DataFrame with time series data
            
        Returns:
            List of daily metrics dictionaries
        """
        if df.empty:
            return []
            
        # First detect the dominant timestamp format
        self._detect_dominant_format(df)
        
        # Convert all timestamps to datetime objects
        df['parsed_timestamp'] = df['timestamp'].apply(self._parse_timestamp)
        df = df.dropna(subset=['parsed_timestamp'])
        
        # Group by date
        df['date'] = df['parsed_timestamp'].dt.date
        daily_groups = df.groupby('date')
        
        metrics = []
        
        for date, group in daily_groups:
            # Calculate peak load (maximum load in the day)
            peak_load = group['load_kw'].max()
            
            # Calculate total energy consumption (sum of load * 0.25 hours)
            total_consumption = (group['load_kw'] * 0.25).sum()
            
            # Calculate total energy production (sum of production * 0.25 hours)
            total_production = (group['production_kw'] * 0.25).sum()
            
            metrics.append({
                'date': date.strftime("%Y-%m-%d"),
                'peak_load_kw': round(peak_load, 2),
                'total_consumption_kwh': round(total_consumption, 2),
                'total_production_kwh': round(total_production, 2)
            })
        
        return metrics