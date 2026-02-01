from huggingface_hub import InferenceClient
from typing import List, Optional, Tuple
import io
from PIL import Image
import tempfile
import os

class ImageScanner:
    def __init__(self, api_token: Optional[str] = None):
        self.api_token = api_token
        self.client = InferenceClient(token=api_token) if api_token and api_token != "your_token_here" else None
    
    def scan_image(self, image_bytes: bytes) -> Tuple[List[str], Optional[str]]:
        if not self.client:
            return [], "❌ HuggingFace API token not configured. Please add your token to .streamlit/secrets.toml"
        
        temp_path = None
        try:
            with tempfile.NamedTemporaryFile(delete=False, suffix=".jpg") as tmp:
                tmp.write(image_bytes)
                temp_path = tmp.name
            
            result = self.client.object_detection(temp_path, model="facebook/detr-resnet-101")
            
            if result:
                detected_items = list(set([item['label'] for item in result]))
                ingredients = self._extract_ingredients(' '.join(detected_items))
                return ingredients, f"✅ Detected {len(result)} items: {', '.join(detected_items[:5])}"
            return [], "⚠️ No ingredients detected in image"
        except Exception as e:
            error_msg = str(e)
            if "503" in error_msg:
                return [], "⏳ Model is loading. Please wait 20 seconds and try again."
            elif "401" in error_msg or "unauthorized" in error_msg.lower():
                return [], "❌ Invalid API token. Check your HuggingFace token in .streamlit/secrets.toml"
            elif "404" in error_msg or "410" in error_msg:
                return [], "❌ Model not available. Try manual entry instead."
            return [], f"❌ Error scanning image: {error_msg}"
        finally:
            if temp_path and os.path.exists(temp_path):
                os.unlink(temp_path)
    
    def _extract_ingredients(self, caption: str) -> List[str]:
        common_ingredients = [
            "apple", "banana", "orange", "tomato", "potato", "onion", "carrot",
            "milk", "eggs", "cheese", "bread", "chicken", "beef", "fish",
            "rice", "pasta", "lettuce", "cucumber", "pepper", "garlic"
        ]
        
        caption_lower = caption.lower()
        found = [ing for ing in common_ingredients if ing in caption_lower]
        return found if found else [caption]
