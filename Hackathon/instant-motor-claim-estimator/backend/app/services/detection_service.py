# detection_service.py
import cv2
import numpy as np
from ultralytics import YOLO
from typing import List, Tuple
import base64

import torch
original_load = torch.load
def patched_load(*args, **kwargs):
    kwargs['weights_only'] = False
    return original_load(*args, **kwargs)
torch.load = patched_load

from ..models.schemas import DamageDetection, SeverityLevel, DamageType
from ..utils.image_utils import decode_base64_image, calculate_damage_area

class DetectionService:
    def __init__(self, model_path: str):
        self.model = YOLO(model_path)
        
        # Damage type to part mapping
        self.damage_to_part = {
            'dent': ['door', 'fender', 'hood', 'bumper'],
            'scratch': ['door', 'bumper', 'fender'],
            'bumper_damage': ['bumper'],
            'headlight_damage': ['headlight'],
            'door_damage': ['door'],
            'windshield_damage': ['windshield'],
            'taillight_damage': ['taillight']
        }
        
    def detect_damage(self, image_base64: str) -> Tuple[List[DamageDetection], np.ndarray]:
        """Detect damage in image and return detections with annotated image"""
        
        # Decode image
        image = decode_base64_image(image_base64)
        
        # Run YOLO inference
        results = self.model(image)[0]
        
        detections = []
        
        for box in results.boxes:
            # Get box coordinates
            x1, y1, x2, y2 = box.xyxy[0].tolist()
            confidence = float(box.conf[0])
            class_id = int(box.cls[0])
            class_name = results.names[class_id]
            
            # Calculate severity based on confidence and area
            severity = self._calculate_severity(confidence, x1, y1, x2, y2)
            
            # Calculate damage area percentage
            damage_area_pct = calculate_damage_area(
                image.shape[:2], [x1, y1, x2, y2]
            )

            # Map to damage type using actual YOLO class
            damage_type = self._map_to_damage_type(class_name)
            
            detections.append(DamageDetection(
                damage_type=damage_type,
                severity=severity,
                confidence=confidence,
                bbox=[x1, y1, x2, y2],
                damage_area_percentage=damage_area_pct
            ))
        
        # Draw bounding boxes on image
        annotated_image = self._draw_detections(image, detections)
        
        return detections, annotated_image
    
    def _map_to_damage_type(self, class_name: str) -> DamageType:
        """Map YOLO class to standardized damage type"""
        mapping = {
            'dent': DamageType.DENT,
            'scratch': DamageType.SCRATCH,
            'bumper': DamageType.BUMPER,
            'headlight': DamageType.HEADLIGHT,
            'door': DamageType.DOOR,
            'windshield': DamageType.WINDSHIELD,
            'hood': DamageType.HOOD,
            'taillight': DamageType.TAILLIGHT,
            'fender': DamageType.FENDER,
            'mirror': DamageType.MIRROR
        }
        return mapping.get(class_name.lower(), DamageType.DENT)
    
    
    def _calculate_severity(self, confidence: float, x1: float, y1: float, 
                           x2: float, y2: float) -> SeverityLevel:
        """Calculate severity based on confidence and area"""
        area = (x2 - x1) * (y2 - y1)
        
        if area > 50000 or confidence > 0.85:  # Large area or high confidence
            return SeverityLevel.SEVERE
        elif area > 20000 or confidence > 0.6:
            return SeverityLevel.MODERATE
        else:
            return SeverityLevel.MINOR
    
    def _draw_detections(self, image: np.ndarray, detections: List[DamageDetection]) -> np.ndarray:
        """Draw semi-transparent bounding boxes and labels on image"""
        color_map = {
            SeverityLevel.MINOR: (0, 255, 0),    # Green
            SeverityLevel.MODERATE: (0, 255, 255),  # Yellow
            SeverityLevel.SEVERE: (0, 0, 255)    # Red
        }
        
        overlay = image.copy()
        
        # First pass: Draw filled rectangles for transparency
        for det in detections:
            x1, y1, x2, y2 = map(int, det.bbox)
            color = color_map[det.severity]
            cv2.rectangle(overlay, (x1, y1), (x2, y2), color, -1)
            
        # Blend overlay with original image
        alpha = 0.3  # Transparency factor
        image = cv2.addWeighted(overlay, alpha, image, 1 - alpha, 0)
        
        # Second pass: Draw borders and text labels
        for det in detections:
            x1, y1, x2, y2 = map(int, det.bbox)
            color = color_map[det.severity]
            
            # Draw solid bounding box outline
            cv2.rectangle(image, (x1, y1), (x2, y2), color, 2)
            
            # Prepare label (e.g., "dent 0.8" or "damaged hood 0.9")
            label = f"{det.damage_type.value} {det.confidence:.1f}"
            font = cv2.FONT_HERSHEY_SIMPLEX
            font_scale = 0.6
            thickness = 2
            
            # Get text size for background rectangle
            (text_width, text_height), baseline = cv2.getTextSize(label, font, font_scale, thickness)
            
            # Ensure text doesn't go off top of image
            text_y_pos = y1 - 10 if y1 - 10 > text_height else y1 + text_height + 10
            
            # Draw filled rectangle for text background
            cv2.rectangle(image, (x1, text_y_pos - text_height - 5), (x1 + text_width, text_y_pos + 5), color, -1)
            
            # Draw text (black for yellow background, white for others)
            text_color = (0, 0, 0) if det.severity == SeverityLevel.MODERATE else (255, 255, 255)
            cv2.putText(image, label, (x1, text_y_pos), font, font_scale, text_color, thickness)
        
        return image