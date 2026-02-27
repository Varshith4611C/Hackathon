# schemas.py
from pydantic import BaseModel, Field
from typing import List, Optional, Dict
from datetime import datetime
from enum import Enum

class SeverityLevel(str, Enum):
    MINOR = "minor"
    MODERATE = "moderate"
    SEVERE = "severe"

class DamageType(str, Enum):
    DENT = "dent"
    SCRATCH = "scratch"
    BUMPER = "bumper"
    HEADLIGHT = "headlight"
    DOOR = "door"
    WINDSHIELD = "windshield"
    HOOD = "hood"
    TAILLIGHT = "taillight"
    FENDER = "fender"
    MIRROR = "mirror"

class DamageDetection(BaseModel):
    damage_type: DamageType
    severity: SeverityLevel
    confidence: float
    bbox: List[float]  # [x1, y1, x2, y2]
    damage_area_percentage: float

class FraudAssessment(BaseModel):
    risk_score: int = Field(..., ge=0, le=100)
    duplicate_detected: bool = False
    duplicate_of: Optional[str] = None
    claims_last_30_days: int = 0
    risk_factors: List[str] = []

class CostEstimate(BaseModel):
    damages: List[DamageDetection]
    total_base_cost: float
    severity_multiplier: float
    car_segment_factor: float
    final_cost: float
    cost_breakdown: Dict[str, float]

class ClaimRequest(BaseModel):
    image_base64: str
    policy_number: str
    user_id: str
    car_model: str
    car_segment: str = "mid_size"
    timestamp: datetime = Field(default_factory=datetime.now)

class ClaimResponse(BaseModel):
    claim_id: str
    damages: List[DamageDetection]
    cost_estimate: CostEstimate
    fraud_assessment: FraudAssessment
    approval_status: str  # "AUTO_APPROVED" or "MANUAL_REVIEW"
    processing_time_ms: int
    annotated_image_base64: Optional[str] = None
    disclaimer: str = "This is an AI-generated estimate for pre-approval. Final assessment may vary."