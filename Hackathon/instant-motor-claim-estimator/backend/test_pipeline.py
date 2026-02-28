"""
Simulate the exact pipeline used in the backend:
  1. Read image file -> base64 (same as frontend)
  2. decode_base64_image() -> numpy array (same as detection_service)
  3. Run YOLO inference on the numpy array
"""
import sys, os, base64
sys.path.insert(0, os.path.dirname(__file__))

import torch
orig = torch.load
def p(*a, **k):
    k['weights_only'] = False
    return orig(*a, **k)
torch.load = p

from ultralytics import YOLO
from app.utils.image_utils import decode_base64_image
import cv2

model = YOLO('models/trained.pt')
test_img = r'../YOLO11m-Car-Damage-Detector/public/1.png'

# Step 1: Read file and encode to base64 (simulating PIL save like frontend does)
from PIL import Image
import io

image = Image.open(test_img)
print(f"PIL image mode: {image.mode}, size: {image.size}")

# --- Simulate frontend PNG path ---
buffered = io.BytesIO()
img_to_save = image.convert("RGBA") if image.mode in ("P", "LA") else image
img_to_save.save(buffered, format="PNG")
img_base64_png = base64.b64encode(buffered.getvalue()).decode()
print(f"\nBase64 PNG string length: {len(img_base64_png)}")

# --- Simulate frontend JPEG path (old code) ---
buffered2 = io.BytesIO()
image.convert("RGB").save(buffered2, format="JPEG", quality=95)
img_base64_jpg = base64.b64encode(buffered2.getvalue()).decode()
print(f"Base64 JPEG string length: {len(img_base64_jpg)}")

# Step 2: Decode each with decode_base64_image()
for label, b64 in [("PNG path", img_base64_png), ("JPEG path", img_base64_jpg)]:
    decoded = decode_base64_image(b64)
    if decoded is None:
        print(f"\n[{label}] DECODED IMAGE IS NONE! cv2.imdecode failed.")
        continue
    print(f"\n[{label}] decoded shape: {decoded.shape}, dtype: {decoded.dtype}")
    
    # Step 3: Run inference on the decoded numpy array
    results = model(decoded, conf=0.1, verbose=False)[0]
    dets = [(model.names[int(b.cls[0])], round(float(b.conf[0]),3)) for b in results.boxes]
    print(f"  Detections at conf=0.1: {dets if dets else '(none)'}")
