# hashing.py
import imagehash
from PIL import Image
import io
import base64

def get_perceptual_hash(image_base64: str, hash_size: int = 8) -> str:
    """Get perceptual hash of image for duplicate detection"""
    
    # Remove header if present
    if ',' in image_base64:
        image_base64 = image_base64.split(',')[1]
    
    # Decode base64 to image
    image_bytes = base64.b64decode(image_base64)
    image = Image.open(io.BytesIO(image_bytes))
    
    # Convert to RGB if necessary
    if image.mode != 'RGB':
        image = image.convert('RGB')
    
    # Calculate perceptual hash
    phash = imagehash.phash(image, hash_size=hash_size)
    
    return str(phash)

def get_md5_hash(image_base64: str) -> str:
    """Get MD5 hash of image for exact duplicate detection"""
    import hashlib
    
    if ',' in image_base64:
        image_base64 = image_base64.split(',')[1]
    
    image_bytes = base64.b64decode(image_base64)
    return hashlib.md5(image_bytes).hexdigest()