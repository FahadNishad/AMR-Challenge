import os
from pathlib import Path

class Settings:
    PROJECT_NAME: str = "Time Series Data Processor"
    PROJECT_VERSION: str = "1.0.0"
    
    # Data processing settings
    TIME_FORMAT: str = "%d-%m-%Y %H:%M"
    INTERVAL_MINUTES: int = 15
    MAX_FILE_SIZE_MB: int = 10  # Max allowed file size
    
    # Performance settings
    CHUNK_SIZE: int = 10000  # For processing large files in chunks

settings = Settings()