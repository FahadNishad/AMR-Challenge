from datetime import datetime, timedelta
from typing import List

def parse_timestamp(ts_str: str, time_format: str) -> datetime:
    """Parse timestamp string to datetime object"""
    return datetime.strptime(ts_str, time_format)

def generate_expected_timestamps(start: datetime, end: datetime, interval_minutes: int) -> List[datetime]:
    """Generate sequence of expected timestamps"""
    current = start
    expected = []
    
    while current <= end:
        expected.append(current)
        current += timedelta(minutes=interval_minutes)
        
    return expected