"""Test detect_damage exactly as the endpoint calls it, with error output."""
import sys, os, base64, io, traceback
sys.path.insert(0, os.path.dirname(__file__))

import torch
orig = torch.load
def p(*a, **k):
    k['weights_only'] = False
    return orig(*a, **k)
torch.load = p

from app.config import config
from app.services.detection_service import DetectionService
from PIL import Image

print(f"MODEL_PATH from config: {config.MODEL_PATH}")

try:
    svc = DetectionService(config.MODEL_PATH)
    print(f"DetectionService created OK")
    print(f"Model classes: {svc.model.names}")
except Exception as e:
    print(f"FAILED to create DetectionService: {e}")
    traceback.print_exc()
    sys.exit(1)

# Load test image -> base64 like the frontend does
image = Image.open(r'../YOLO11m-Car-Damage-Detector/public/1.png')
buffered = io.BytesIO()
image.convert("RGB").save(buffered, format="JPEG", quality=95)
img_base64 = base64.b64encode(buffered.getvalue()).decode()

print(f"\nCalling detect_damage with base64 string (len={len(img_base64)})...")
try:
    damages, annotated = svc.detect_damage(img_base64)
    print(f"Damages returned: {len(damages)}")
    for d in damages:
        print(f"  {d}")
except Exception as e:
    print(f"EXCEPTION in detect_damage: {e}")
    traceback.print_exc()
