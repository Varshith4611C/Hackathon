# config.py
import os
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

load_dotenv()

class Config(BaseSettings):
    # Model paths
    MODEL_PATH: str = os.getenv("MODEL_PATH", "models/yolov8n.pt")
    
    # Fraud detection thresholds
    DUPLICATE_IMAGE_THRESHOLD: int = 90  # Perceptual hash similarity %
    MAX_CLAIMS_PER_USER_PER_MONTH: int = 2
    HIGH_RISK_SCORE_THRESHOLD: int = 70
    
    # Cost factors
    BASE_COST_MAPPING: dict = {
        "bumper": 8000,
        "headlight": 5000,
        "door": 12000,
        "windshield": 10000,
        "hood": 9000,
        "taillight": 4500,
        "fender": 7000,
        "mirror": 3000
    }
    
    SEVERITY_MULTIPLIERS: dict = {
        "minor": 0.5,
        "moderate": 1.0,
        "severe": 2.0
    }
    
    # Car segment factors (multiplier)
    CAR_SEGMENT_FACTORS: dict = {
        "economy": 0.8,
        "mid_size": 1.0,
        "luxury": 1.5,
        "suv": 1.3,
        "premium_suv": 1.8
    }

config = Config()