# image_utils.py
import cv2
import numpy as np
import base64
from PIL import Image
import io

def decode_base64_image(base64_string: str) -> np.ndarray:
    """Convert base64 string to OpenCV image"""
    # Remove header if present
    if ',' in base64_string:
        base64_string = base64_string.split(',')[1]
    
    # Decode base64
    image_bytes = base64.b64decode(base64_string)
    np_array = np.frombuffer(image_bytes, np.uint8)
    image = cv2.imdecode(np_array, cv2.IMREAD_COLOR)
    
    return image

def encode_image_to_base64(image: np.ndarray) -> str:
    """Convert OpenCV image to base64 string"""
    _, buffer = cv2.imencode('.jpg', image)
    base64_string = base64.b64encode(buffer).decode('utf-8')
    return f"data:image/jpeg;base64,{base64_string}"

def calculate_damage_area(image_shape: tuple, bbox: list) -> float:
    """Calculate damage area as percentage of total image"""
    height, width = image_shape[:2]
    total_area = height * width
    
    x1, y1, x2, y2 = bbox
    damage_area = (x2 - x1) * (y2 - y1)
    
    damage_percentage = (damage_area / total_area) * 100
    return round(damage_percentage, 2)

def resize_image(image: np.ndarray, max_size: int = 640) -> np.ndarray:
    """Resize image while maintaining aspect ratio"""
    height, width = image.shape[:2]
    
    if max(height, width) > max_size:
        scale = max_size / max(height, width)
        new_width = int(width * scale)
        new_height = int(height * scale)
        image = cv2.resize(image, (new_width, new_height))
    
    return image