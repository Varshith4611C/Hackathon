"""Hit the live backend /assess-claim with a real damaged car image and print the response."""
import requests, base64, io, json
from PIL import Image

API = "http://localhost:8000/api/v1"

# Check health first
try:
    h = requests.get(f"{API}/health", timeout=5)
    print(f"Health check: {h.status_code} {h.json()}")
except Exception as e:
    print(f"Backend not reachable: {e}")
    exit(1)

# Load real test image
image = Image.open(r'../YOLO11m-Car-Damage-Detector/public/1.png')
buffered = io.BytesIO()
image.convert("RGB").save(buffered, format="JPEG", quality=95)
img_base64 = base64.b64encode(buffered.getvalue()).decode()

payload = {
    "image_base64": img_base64,
    "policy_number": "POL123456",
    "user_id": "user123",
    "car_model": "Honda City",
    "car_segment": "mid_size"
}

try:
    resp = requests.post(f"{API}/assess-claim", json=payload, timeout=30)
    print(f"\nStatus: {resp.status_code}")
    if resp.status_code == 200:
        data = resp.json()
        print(f"Damages detected: {len(data['damages'])}")
        for d in data['damages']:
            print(f"  - {d['damage_type']} ({d['severity']}, conf={d['confidence']:.3f})")
        print(f"Final cost: {data['cost_estimate']['final_cost']}")
    else:
        print(f"Error: {resp.text}")
except Exception as e:
    print(f"Request failed: {e}")
