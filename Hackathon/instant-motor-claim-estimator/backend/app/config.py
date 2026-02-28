# config.py
import os
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

load_dotenv()

class Config(BaseSettings):
    # Model paths — use absolute path so it works regardless of server cwd
    _backend_dir: str = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    MODEL_PATH: str = os.getenv("MODEL_PATH", os.path.join(_backend_dir, "models", "trained.pt"))
    
    # Fraud detection thresholds
    DUPLICATE_IMAGE_THRESHOLD: int = 90  # Perceptual hash similarity %
    MAX_CLAIMS_PER_USER_PER_MONTH: int = 2
    HIGH_RISK_SCORE_THRESHOLD: int = 70
    
    # Cost factors
    BASE_COST_MAPPING: dict = {
        "dent": 2500,
        "scratch": 1000,
        "crack": 2500,
        "shattered_glass": 5000,
        "broken_lamp": 5000,
        "flat_tire": 1000,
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