# approval_service.py
from ..models.schemas import FraudAssessment, CostEstimate
from ..config import config

class ApprovalService:
    def __init__(self):
        self.high_risk_threshold = config.HIGH_RISK_SCORE_THRESHOLD
    
    def determine_approval(self, fraud_assessment: FraudAssessment, 
                          cost_estimate: CostEstimate) -> str:
        """Determine if claim should be auto-approved or sent for manual review"""
        
        # Rule 1: High fraud risk -> Manual Review
        if fraud_assessment.risk_score >= self.high_risk_threshold:
            return "MANUAL_REVIEW"
        
        # Rule 2: Duplicate image -> Manual Review
        if fraud_assessment.duplicate_detected:
            return "MANUAL_REVIEW"
        
        # Rule 3: Very high cost -> Manual Review (threshold: ₹50,000)
        if cost_estimate.final_cost > 50000:
            return "MANUAL_REVIEW"
        
        # Rule 4: Severe damage -> Manual Review
        has_severe_damage = any(
            d.severity.value == "severe" for d in cost_estimate.damages
        )
        if has_severe_damage and cost_estimate.final_cost > 30000:
            return "MANUAL_REVIEW"
        
        # Rule 5: Multiple damage types but low fraud risk -> Auto Approve
        if len(cost_estimate.damages) > 2 and fraud_assessment.risk_score < 30:
            return "AUTO_APPROVED"
        
        # Default: Auto approve for low-medium risk, low-medium cost
        if fraud_assessment.risk_score < 50 and cost_estimate.final_cost < 25000:
            return "AUTO_APPROVED"
        
        # Otherwise, manual review
        return "MANUAL_REVIEW"