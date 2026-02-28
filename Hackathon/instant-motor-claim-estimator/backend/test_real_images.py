import torch, glob, os
orig = torch.load
def p(*a, **k):
    k['weights_only'] = False
    return orig(*a, **k)
torch.load = p

from ultralytics import YOLO
model = YOLO('models/trained.pt')

imgs = glob.glob(r'../YOLO11m-Car-Damage-Detector/public/*.png')[:3]
if not imgs:
    print("No test images found in YOLO11m-Car-Damage-Detector/public/")
else:
    for img in imgs:
        print(f"\n--- {os.path.basename(img)} ---")
        for conf in [0.01, 0.05, 0.10, 0.20, 0.25]:
            r = model(img, conf=conf, verbose=False)[0]
            dets = [(model.names[int(b.cls[0])], round(float(b.conf[0]), 3)) for b in r.boxes]
            print(f"  conf={conf:.2f}  detections={len(dets)}  {dets}")
