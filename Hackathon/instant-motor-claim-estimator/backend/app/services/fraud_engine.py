# fraud_engine.py
import hashlib
import imagehash
from PIL import Image
import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from ..models.schemas import FraudAssessment
from ..utils.hashing import get_perceptual_hash
from ..config import config
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
DEFAULT_CLAIMS_DB_PATH = os.path.join(BASE_DIR, "data", "claims_db.json")

class FraudEngine:
    def __init__(self, claims_db_path: str = None):
        if claims_db_path is None:
            self.claims_db_path = DEFAULT_CLAIMS_DB_PATH
        else:
            self.claims_db_path = claims_db_path
        self.duplicate_threshold = config.DUPLICATE_IMAGE_THRESHOLD
        self.max_claims_per_month = config.MAX_CLAIMS_PER_USER_PER_MONTH
    
    def assess_fraud_risk(self, image_base64: str, user_id: str, 
                         policy_number: str) -> FraudAssessment:
        """Assess fraud risk for a claim"""
        
        risk_score = 0
        risk_factors = []
        
        # Check 1: Duplicate image detection
        duplicate_check = self._check_duplicate_image(image_base64, user_id)
        if duplicate_check["is_duplicate"]:
            risk_score += 40
            risk_factors.append(f"Duplicate image detected: {duplicate_check['duplicate_of']}")
        
        # Check 2: Claims frequency
        claims_count = self._count_user_claims_last_30_days(user_id)
        if claims_count >= self.max_claims_per_month:
            risk_score += 30
            risk_factors.append(f"High claim frequency: {claims_count} claims in 30 days")
        elif claims_count == self.max_claims_per_month - 1:
            risk_score += 15
            risk_factors.append("Near claim limit")
        
        # Check 3: Policy anomaly
        policy_risk = self._check_policy_anomaly(policy_number, user_id)
        if policy_risk:
            risk_score += policy_risk["score"]
            risk_factors.append(policy_risk["reason"])
        
        # Check 4: Time-based anomaly (claims at odd hours)
        time_risk = self._check_time_anomaly()
        if time_risk:
            risk_score += time_risk
        
        # Cap risk score at 100
        risk_score = min(risk_score, 100)
        
        return FraudAssessment(
            risk_score=risk_score,
            duplicate_detected=duplicate_check["is_duplicate"],
            duplicate_of=duplicate_check.get("duplicate_of"),
            claims_last_30_days=claims_count,
            risk_factors=risk_factors
        )
    
    def _check_duplicate_image(self, image_base64: str, user_id: str) -> Dict:
        """Check if image is duplicate using perceptual hash"""
        
        # Get hash of current image
        current_hash = get_perceptual_hash(image_base64)
        
        # Check against database
        for claim_id, claim in self._load_claims_db().items():
            if claim.get("user_id") == user_id:
                stored_hash = claim.get("image_hash")
                if stored_hash:
                    # Calculate similarity
                    similarity = self._calculate_hash_similarity(current_hash, stored_hash)
                    if similarity >= self.duplicate_threshold:
                        return {
                            "is_duplicate": True,
                            "duplicate_of": claim_id,
                            "similarity": similarity
                        }
        
        return {"is_duplicate": False}

    def _get_image_hash(self, image_base64: str) -> str:
        """Get perceptual hash of an image"""
        return get_perceptual_hash(image_base64)
    
    def _calculate_hash_similarity(self, hash1: str, hash2: str) -> float:
        """Calculate similarity between two perceptual hashes"""
        # Convert hex strings to integers and count differing bits
        h1 = int(hash1, 16)
        h2 = int(hash2, 16)
        
        # XOR and count bits (Hamming distance)
        xor_result = h1 ^ h2
        different_bits = bin(xor_result).count("1")
        
        # Convert to similarity percentage (assuming 64-bit hash)
        max_bits = 64
        similarity = ((max_bits - different_bits) / max_bits) * 100
        
        return similarity
    
    def _count_user_claims_last_30_days(self, user_id: str) -> int:
        """Count number of claims by user in last 30 days"""
        cutoff_date = datetime.now() - timedelta(days=30)
        count = 0
        
        for claim in self._load_claims_db().values():
            if claim.get("user_id") == user_id:
                claim_date = datetime.fromisoformat(claim.get("timestamp", "2000-01-01"))
                if claim_date >= cutoff_date:
                    count += 1
        
        return count
    
    def _check_policy_anomaly(self, policy_number: str, user_id: str) -> Optional[Dict]:
        """Check for policy-related anomalies"""
        
        # Get policy from database (mock)
        policy = self._get_policy(policy_number)
        
        if not policy:
            return {"score": 20, "reason": "Policy not found"}
        
        if policy.get("user_id") != user_id:
            return {"score": 50, "reason": "Policy belongs to different user"}
        
        if policy.get("status") != "active":
            return {"score": 30, "reason": f"Policy status: {policy.get('status')}"}
        
        # Check claim amount against policy limit (would be in real implementation)
        
        return None
    
    def _check_time_anomaly(self) -> int:
        """Check if claim is being filed at unusual time (2 AM - 5 AM)"""
        current_hour = datetime.now().hour
        
        if 2 <= current_hour <= 5:
            return 10  # Suspicious time
        
        return 0
    
    def _get_policy(self, policy_number: str) -> Dict:
        """Mock policy database lookup"""
        # In production, this would query a real database
        mock_policies = {
            "POL123456": {
                "user_id": "user123",
                "status": "active",
                "coverage": 50000
            }
        }
        return mock_policies.get(policy_number)
    
    def _load_claims_db(self) -> Dict:
        """Load claims database from JSON file"""
        try:
            with open(self.claims_db_path, 'r') as f:
                return json.load(f)
        except Exception:
            return {}
    
    def save_claim(self, claim_id: str, claim_data: Dict):
        """Save claim to database"""
        db = self._load_claims_db()
        db[claim_id] = claim_data
        with open(self.claims_db_path, 'w') as f:
            json.dump(db, f, indent=2)