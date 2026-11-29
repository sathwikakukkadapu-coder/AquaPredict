"""
AquaPredict Backend Settings & Configuration
"""

import os
from pydantic import BaseModel

class Settings(BaseModel):
    PROJECT_NAME: str = "AquaPredict"
    API_V1_STR: str = "/api"
    HOST: str = "127.0.0.1"
    PORT: int = 8000
    
    BASE_DIR: str = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../"))
    DATA_DIR: str = os.path.join(BASE_DIR, "data", "processed")
    RAW_DATA_DIR: str = os.path.join(BASE_DIR, "data", "raw")
    MODELS_DIR: str = os.path.join(BASE_DIR, "models")
    REPORTS_DIR: str = os.path.join(BASE_DIR, "reports")
    
    STUDY_DISTRICTS: list = [
        "Hyderabad", "Rangareddy", "Medchal-Malkajgiri", "Sangareddy", "Siddipet"
    ]

settings = Settings()
