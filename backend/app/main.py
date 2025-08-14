from fastapi import FastAPI, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from typing import List, Dict, Any
import pandas as pd
from app.schemas import  ProcessedDataResponse
from app.services.data_processor import DataProcessor
from app.services.anomaly_detector import AnomalyDetector
import logging
from pathlib import Path
import time

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Time Series Data Processor",
    description="API for processing 15-minute interval time series data",
    version="1.0.0"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/process-data/", response_model=ProcessedDataResponse)
async def process_time_series_data(file: UploadFile):
    """
    Endpoint to process uploaded time series CSV data.
    
    Steps:
    1. Validate file type
    2. Read and parse CSV
    3. Detect anomalies
    4. Correct anomalies
    5. Calculate daily metrics
    6. Return processed data
    
    Args:
        file: UploadFile - CSV file with time series data
        
    Returns:
        JSON response with processed data and anomalies
    """
    start_time = time.time()
    
    # Validate file type
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="Only CSV files are accepted")
    
    try:
        # Read CSV file into DataFrame
          # Read CSV file into DataFrame - MODIFIED THIS PART
        df = pd.read_csv(file.file)  # Let pandas auto-detect header
        
        # Check if we need to rename columns
        if 'Datetime' in df.columns:
            df = df.rename(columns={
                'Datetime': 'timestamp',
                'Consumption_kW': 'load_kw',
                'Production_kW': 'production_kw'
            })
         # Clean timestamp column
        df['timestamp'] = df['timestamp'].str.strip()  # Remove whitespace
        df['timestamp'] = df['timestamp'].str.replace('  ', ' ')  # Fix double spaces
        
        print("this is data", df.head())
        
        
        # Initialize services
        anomaly_detector = AnomalyDetector()
        data_processor = DataProcessor()
        
        # Detect anomalies
        anomalies = anomaly_detector.detect_anomalies(df)
        
        # Correct anomalies
        corrected_df = data_processor.correct_anomalies(df, anomalies)
        
        # Calculate daily metrics
        daily_metrics = data_processor.calculate_daily_metrics(corrected_df)
        
        # Prepare response
        processing_time = time.time() - start_time
        response = {
            "status": "success",
            "anomalies_detected": len(anomalies),
            "anomalies": anomalies,
            "daily_metrics": daily_metrics,
            "processing_time_seconds": round(processing_time, 4),
            "message": f"Processed {len(corrected_df)} records in {processing_time:.2f} seconds"
        }
        
        return response
        
    except Exception as e:
        logger.error(f"Error processing file: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error processing file: {str(e)}")

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}