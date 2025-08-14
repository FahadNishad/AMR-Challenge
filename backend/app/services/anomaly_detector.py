import pandas as pd
from typing import List, Dict, Any
from datetime import datetime
from collections import defaultdict
import logging
import os

logger = logging.getLogger(__name__)

class AnomalyDetector:
    def __init__(self):
        # Clear any cached data
        self._clear_cache()
        
        self.time_formats = [
            "%d-%m-%Y %H:%M",      # 25-04-2021 14:45
            "%d/%m/%Y %H:%M",       # 25/04/2021 14:45
            "%m/%d/%Y %H:%M:%S",    # 04/25/2021 14:45:00
            "%m/%d/%Y %H:%M",       # 04/25/2021 14:45
            "%Y-%m-%d %H:%M:%S",    # 2021-04-25 14:45:00
        ]
        self.interval_minutes = 15
        self.dominant_format = None

    def _clear_cache(self):
        """Clear any cached data or temporary files"""
        try:
            # Clear pandas memory
            pd.DataFrame().empty
            # Add any other cache clearing needed
        except Exception as e:
            logger.warning(f"Cache clearing warning: {str(e)}")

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
        """Detect most common timestamp format"""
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
        else:
    # Fallback to safe default if none detected
            self.dominant_format = "%Y-%m-%d %H:%M"
            logger.warning(f"No dominant format detected — using fallback {self.dominant_format}")

    def detect_anomalies(self, df: pd.DataFrame) -> List[Dict[str, Any]]:
        """Main anomaly detection method"""
        anomalies = []
        
        try:
            # Clean and parse timestamps
            self._detect_dominant_format(df)
            df['parsed_timestamp'] = df['timestamp'].apply(self._parse_timestamp)
            
            # Find invalid timestamps
            invalid_mask = df['parsed_timestamp'].isna()
            if invalid_mask.any():
                invalid_df = df[invalid_mask]
                anomalies.extend(
                    {
                        'type': 'invalid_timestamp',
                        'description': f"Invalid timestamp at row {idx}",
                        'timestamp': str(row['timestamp']),
                        'index': idx
                    }
                    for idx, row in invalid_df.iterrows()
                )
            
            # Process valid timestamps
            valid_df = df[~invalid_mask].copy()
            if not valid_df.empty:
                valid_df = valid_df.sort_values('parsed_timestamp')
                anomalies.extend(self._detect_missing_timestamps(valid_df))
                anomalies.extend(self._detect_non_sequential_data(valid_df))
                anomalies.extend(self._detect_value_anomalies(valid_df))
                anomalies.extend(self._detect_value_anomalies(valid_df))
                
        except Exception as e:
            logger.error(f"Anomaly detection failed: {str(e)}")
            raise
            
        return anomalies

    def _detect_missing_timestamps(self, df: pd.DataFrame) -> List[Dict[str, Any]]:
        """Detect gaps in the time series"""
        anomalies = []
        
        try:
            timestamps = df['parsed_timestamp']
            expected = pd.date_range(
                start=timestamps.min(),
                end=timestamps.max(),
                freq=f"{self.interval_minutes}min"  # Changed from 'T' to 'min'
            )
            
            missing = set(expected) - set(timestamps)
            anomalies.extend(
                {
                    'type': 'missing_timestamp',
                    'description': f"Missing timestamp at {ts.strftime(self.dominant_format)}",
                    'timestamp': ts.strftime(self.dominant_format)
                }
                for ts in missing
            )
            
        except Exception as e:
            logger.error(f"Missing timestamp detection failed: {str(e)}")
            
        return anomalies

    def _detect_non_sequential_data(self, df: pd.DataFrame) -> List[Dict[str, Any]]:
        """Detect incorrect time intervals"""
        anomalies = []
        
        try:
            diffs = df['parsed_timestamp'].diff().dt.total_seconds() / 60
            incorrect = diffs[(diffs != self.interval_minutes) & ~diffs.isna()]
            
            anomalies.extend(
                {
                    'type': 'non_sequential_data',
                    'description': f"Time gap of {gap} minutes at row {idx}",
                    'timestamp': df.at[idx, 'timestamp'],
                    'index': idx
                }
                for idx, gap in incorrect.items()
            )
            
        except Exception as e:
            logger.error(f"Non-sequential detection failed: {str(e)}")
            
        return anomalies

    def _detect_value_anomalies(self, df: pd.DataFrame) -> List[Dict[str, Any]]:
        """Detect statistical outliers"""
        anomalies = []
        
        try:
            window = 12  # 3 hour window
            df['mean'] = df['load_kw'].rolling(window, min_periods=1).mean()
            df['std'] = df['load_kw'].rolling(window, min_periods=1).std()
            
            threshold = 3
            outliers = df[
                (df['load_kw'] > (df['mean'] + threshold * df['std'])) |
                (df['load_kw'] < (df['mean'] - threshold * df['std']))
            ]
            
            anomalies.extend(
                {
                    'type': 'invalid_value',
                    'description': f"Outlier value {row['load_kw']:.2f}",
                    'timestamp': row['timestamp'],
                    'expected_value': round(row['mean'], 2),
                    'actual_value': round(row['load_kw'], 2),
                    'index': idx
                }
                for idx, row in outliers.iterrows()
            )
            
        except Exception as e:
            logger.error(f"Value anomaly detection failed: {str(e)}")
            
        return anomalies
    
    def _detect_duplicate_timestamps(self, df: pd.DataFrame) -> List[Dict[str, Any]]:
        """Detect duplicate timestamps"""
        anomalies = []
        try:
            duplicates = df[df['parsed_timestamp'].duplicated(keep=False)]
            for idx, row in duplicates.iterrows():
                anomalies.append({
                    'type': 'duplicate_timestamp',
                    'description': f"Duplicate timestamp found at row {idx}",
                    'timestamp': row['timestamp'],
                    'index': idx
                })
        except Exception as e:
            logger.error(f"Duplicate detection failed: {str(e)}")
        return anomalies
