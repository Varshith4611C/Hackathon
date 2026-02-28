"""Quick diagnostic: print class names from trained.pt"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))

import torch
original_load = torch.load
def patched_load(*args, **kwargs):
    kwargs['weights_only'] = False
    return original_load(*args, **kwargs)
torch.load = patched_load

from ultralytics import YOLO

model_path = os.path.join(os.path.dirname(__file__), "models", "trained.pt")
print(f"Loading model from: {model_path}")
model = YOLO(model_path)

print("\n=== Model class names ===")
for idx, name in model.names.items():
    print(f"  [{idx}] {name}")

print(f"\nDefault confidence threshold: {model.overrides.get('conf', 'not set (YOLO default 0.25)')}")
