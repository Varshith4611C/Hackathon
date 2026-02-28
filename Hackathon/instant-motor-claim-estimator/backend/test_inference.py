"""Test inference at multiple confidence thresholds, print raw results."""
import sys, os, urllib.request, tempfile, numpy as np

import torch
original_load = torch.load
def patched_load(*args, **kwargs):
    kwargs['weights_only'] = False
    return original_load(*args, **kwargs)
torch.load = patched_load

from ultralytics import YOLO
import cv2

model_path = os.path.join(os.path.dirname(__file__), "models", "trained.pt")
model = YOLO(model_path)
print(f"Classes: {model.names}")

# Download a sample damaged car image
test_img_url = "https://upload.wikimedia.org/wikipedia/commons/thumb/4/4e/Car_crash_1.jpg/640px-Car_crash_1.jpg"
tmp_path = os.path.join(tempfile.gettempdir(), "test_car.jpg")
try:
    urllib.request.urlretrieve(test_img_url, tmp_path)
    print(f"Downloaded test image to {tmp_path}")
except Exception as e:
    print(f"Could not download test image: {e}")
    # Create a synthetic "image" to at least test the pipeline
    img = np.zeros((640, 640, 3), dtype=np.uint8)
    # Draw a gray rectangle (simulating a car panel)
    cv2.rectangle(img, (100, 100), (500, 500), (120, 120, 120), -1)
    tmp_path = os.path.join(tempfile.gettempdir(), "test_car_synthetic.jpg")
    cv2.imwrite(tmp_path, img)
    print(f"Created synthetic test image at {tmp_path}")

for conf in [0.01, 0.05, 0.1, 0.2, 0.25, 0.5]:
    results = model(tmp_path, conf=conf, verbose=False)[0]
    n = len(results.boxes)
    details = []
    for box in results.boxes:
        cls = int(box.cls[0])
        c = float(box.conf[0])
        details.append(f"{model.names[cls]}({c:.3f})")
    print(f"conf={conf:.2f}  detections={n}  {', '.join(details) if details else '(none)'}")
