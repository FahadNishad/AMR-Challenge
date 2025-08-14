from pydantic import BaseModel
from typing import List, Dict, Optional
from datetime import datetime

class Anomaly(BaseModel):
    type: str
    description: str
    timestamp: Optional[str] = None
    expected_value: Optional[float] = None
    actual_value: Optional[float] = None

class DailyMetric(BaseModel):
    date: str
    peak_load_kw: float
    total_consumption_kwh: float
    total_production_kwh: float

class ProcessedDataResponse(BaseModel):
    status: str
    anomalies_detected: int
    anomalies: List[Anomaly]
    daily_metrics: List[DailyMetric]
    processing_time_seconds: float
    message: str