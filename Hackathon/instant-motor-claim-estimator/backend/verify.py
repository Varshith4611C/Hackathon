import requests, base64, io, os
from PIL import Image

API = 'http://localhost:8000/api/v1'
img_path = os.path.join(os.getcwd(), 'YOLO11m-Car-Damage-Detector', 'public', '1.png')
image = Image.open(img_path)
buffered = io.BytesIO()
image.convert('RGB').save(buffered, format='JPEG', quality=95)
img_base64 = base64.b64encode(buffered.getvalue()).decode()
payload = {'image_base64': img_base64, 'policy_number': 'POL123456', 'user_id': 'user123', 'car_model': 'Honda City', 'car_segment': 'mid_size'}
resp = requests.post(f'{API}/assess-claim', json=payload, timeout=30)
data = resp.json()
print(f'Status: {resp.status_code}')
print(f'Damages: {len(data["damages"])}')
print(f'Cost: {data["cost_estimate"]["final_cost"]}')
for d in data['damages']:
    print(f'  - {d["damage_type"]} ({d["severity"]}, conf={round(d["confidence"],2)})')
