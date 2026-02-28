# endpoints.py
from fastapi import APIRouter, HTTPException, UploadFile, File
from fastapi.responses import JSONResponse
import base64
import uuid
import time
import logging
import traceback
from typing import Dict
import numpy as np

logger = logging.getLogger(__name__)

from ..models.schemas import ClaimRequest, ClaimResponse
from ..services.detection_service import DetectionService
from ..services.cost_engine import CostEngine
from ..services.fraud_engine import FraudEngine
from ..services.approval_service import ApprovalService
from ..utils.image_utils import encode_image_to_base64
from ..config import config

router = APIRouter()

# Initialize services
detection_service = DetectionService(config.MODEL_PATH)
cost_engine = CostEngine()
fraud_engine = FraudEngine()
approval_service = ApprovalService()

@router.post("/assess-claim", response_model=ClaimResponse)
async def assess_claim(request: ClaimRequest):
    """Process a motor claim and return assessment"""
    
    start_time = time.time()
    
    try:
        # Step 1: Detect damages
        damages, annotated_image = detection_service.detect_damage(request.image_base64)
        
        # Step 2: Calculate cost estimate
        cost_estimate = cost_engine.calculate_cost(damages, request.car_segment)
        
        # Step 3: Assess fraud risk
        fraud_assessment = fraud_engine.assess_fraud_risk(
            request.image_base64, request.user_id, request.policy_number
        )
        
        # Step 4: Determine approval status
        approval_status = approval_service.determine_approval(
            fraud_assessment, cost_estimate
        )
        
        # Generate claim ID
        claim_id = str(uuid.uuid4())[:8]
        
        # Save claim to database
        claim_data = {
            "claim_id": claim_id,
            "user_id": request.user_id,
            "policy_number": request.policy_number,
            "timestamp": request.timestamp.isoformat(),
            "image_hash": fraud_engine._get_image_hash(request.image_base64),
            "damages": [d.dict() for d in damages],
            "final_cost": cost_estimate.final_cost,
            "fraud_score": fraud_assessment.risk_score,
            "approval_status": approval_status
        }
        fraud_engine.save_claim(claim_id, claim_data)
        
        # Calculate processing time
        processing_time = int((time.time() - start_time) * 1000)
        
        # Convert annotated image to base64
        annotated_image_b64 = encode_image_to_base64(annotated_image)
        
        # Prepare response
        response = ClaimResponse(
            claim_id=claim_id,
            damages=damages,
            cost_estimate=cost_estimate,
            fraud_assessment=fraud_assessment,
            approval_status=approval_status,
            processing_time_ms=processing_time,
            annotated_image_base64=annotated_image_b64
        )
        
        return response
        
    except Exception as e:
        logger.error(f"assess_claim failed: {e}")
        logger.error(traceback.format_exc())
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/upload-image")
async def upload_image(file: UploadFile = File(...)):
    """Upload image and return base64 encoded string"""
    contents = await file.read()
    base64_image = base64.b64encode(contents).decode('utf-8')
    return {"image_base64": base64_image}

@router.get("/health")
async def health_check():
    return {"status": "healthy", "service": "Motor Claim Estimator"}