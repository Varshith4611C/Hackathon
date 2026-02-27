import base64
import requests
import json
from datetime import datetime
import os

API_URL = "http://localhost:8000/api/v1/assess-claim"

def test_image(image_path, policy_number, user_id, car_segment):
    if not os.path.exists(image_path):
        print(f"Image not found: {image_path}")
        return
        
    with open(image_path, "rb") as f:
        img_base64 = base64.b64encode(f.read()).decode("utf-8")
        
    payload = {
        "image_base64": img_base64,
        "policy_number": policy_number,
        "user_id": user_id,
        "timestamp": datetime.now().isoformat(),
        "car_model": "Test Car",
        "car_segment": car_segment
    }
    
    print(f"Testing {os.path.basename(image_path)}...")
    try:
        response = requests.post(API_URL, json=payload)
        if response.status_code == 200:
            result = response.json()
            print(f"Approval Status    : {result.get('approval_status')}")
            print(f"Fraud Risk Score   : {result.get('fraud_assessment', {}).get('risk_score')}/100")
            print(f"Estimated Cost     : INR {result.get('cost_estimate', {}).get('final_cost'):.2f}")
            print(f"Processing Time    : {result.get('processing_time_ms')}ms")
            
            damages = result.get('damages', [])
            if damages:
                print("Damages Detected   :")
                for d in damages:
                    print(f"  - {d.get('damage_type').title()} ({d.get('severity')}): {d.get('confidence')*100:.1f}% confidence, Area: {d.get('damage_area_percentage'):.1f}%")
            else:
                print("Damages Detected   : None")
        else:
            print(f"API Error ({response.status_code}): {response.text}")
    except Exception as e:
        print(f"Request failed: {e}")
    print("-" * 50)

if __name__ == "__main__":
    img1 = r"C:\Users\varsh\.gemini\antigravity\brain\bdc0952a-eae6-41b8-9b6d-bb4a0493bad0\damaged_front_bumper_1772179709138.png"
    img2 = r"C:\Users\varsh\.gemini\antigravity\brain\bdc0952a-eae6-41b8-9b6d-bb4a0493bad0\scratched_car_door_1772179726164.png"
    
    test_image(img1, "POL111", "user1", "mid_size")
    test_image(img2, "POL222", "user2", "luxury")
