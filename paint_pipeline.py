import os
import cv2
import numpy as np
import io
import base64
import requests
import logging
from PIL import Image
from abc import ABC, abstractmethod

# Requires replicate package from requirements.txt
try:
    import replicate
except ImportError:
    replicate = None

logger = logging.getLogger(__name__)

class GenerativeProvider(ABC):
    @abstractmethod
    def run_segmentation(self, image_data: bytes) -> Image.Image:
        """Returns a binary mask of the wall."""
        pass
        
    @abstractmethod
    def run_inpainting_controlnet(
        self, 
        base_image: Image.Image, 
        mask_image: Image.Image, 
        target_color: str,
        prompt: str,
        negative_prompt: str
    ) -> Image.Image:
        """Returns the fully inpainted image with preserved structure."""
        pass

class ReplicateProvider(GenerativeProvider):
    def __init__(self):
        if not replicate:
            raise RuntimeError("Replicate library is not installed.")
        # Replicate client automatically picks up REPLICATE_API_TOKEN from ENV
            
    def _bytes_to_data_uri(self, image_bytes: bytes, mime_type="image/jpeg"):
        b64 = base64.b64encode(image_bytes).decode('utf-8')
        return f"data:{mime_type};base64,{b64}"
        
    def run_segmentation(self, image_data: bytes) -> Image.Image:
        print("Running SAM via Replicate...")
        image_uri = self._bytes_to_data_uri(image_data)
        
        # Note: Replace with the exact Replicate model ID for Segment Anything or U-Net you prefer
        # This is a placeholder standard SAM replicate model instance
        sam_model_id = "pablodawson/segment-anything-automatic:14fbb04535964b3d0c7fad03bb4ed272130f15b956cbedb7b2f20b5b8a2dbaa0"
        
        output = replicate.run(
            sam_model_id,
            input={"image": image_uri}
        )
        
        # Typically returns list of masks, we take the largest or the base one
        mask_url = output[0] if isinstance(output, list) else output
        response = requests.get(mask_url)
        
        # Convert to greyscale mask
        mask_image = Image.open(io.BytesIO(response.content)).convert("L")
        return mask_image

    def run_inpainting_controlnet(
        self, 
        base_image: Image.Image, 
        mask_image: Image.Image, 
        target_color: str,
        prompt: str,
        negative_prompt: str
    ) -> Image.Image:
        print("Running SDXL ControlNet via Replicate...")
        base_bytes = io.BytesIO()
        base_image.save(base_bytes, format="PNG")
        base_uri = self._bytes_to_data_uri(base_bytes.getvalue(), "image/png")
        
        mask_bytes = io.BytesIO()
        mask_image.save(mask_bytes, format="PNG")
        mask_uri = self._bytes_to_data_uri(mask_bytes.getvalue(), "image/png")

        # Note: Replace with specific SDXL inpainting + controlnet API ID.
        # Often structure is controlled through 'image' (canny base) and 'mask' (inpainting area)
        sdxl_controlnet_id = "lucataco/sdxl-controlnet:06d6fae3b75ab68a28cd2900afa6033166910dd09fd9751047043a5bbb4c184b"
        
        output = replicate.run(
            sdxl_controlnet_id,
            input={
                "image": base_uri,
                "mask": mask_uri,
                "prompt": prompt,
                "negative_prompt": negative_prompt,
                "controlnet_conditioning_scale": 0.5,
                "guidance_scale": 8.0,
                "strength": 0.75,
                "num_inference_steps": 30,
            }
        )
        
        result_url = output[0] if isinstance(output, list) else output
        response = requests.get(result_url)
        return Image.open(io.BytesIO(response.content))

def analyze_lighting(bright_bytes: bytes, low_light_bytes: bytes) -> dict:
    """
    OpenCV based lighting analysis comparing bright and low light conditions.
    """
    bright_np = np.frombuffer(bright_bytes, np.uint8)
    low_np = np.frombuffer(low_light_bytes, np.uint8)
    
    img_bright = cv2.imdecode(bright_np, cv2.IMREAD_COLOR)
    img_low = cv2.imdecode(low_np, cv2.IMREAD_COLOR)
    
    if img_bright is None or img_low is None:
        raise ValueError("Provided files are not valid images.")
        
    lab_bright = cv2.cvtColor(img_bright, cv2.COLOR_BGR2LAB)
    lab_low = cv2.cvtColor(img_low, cv2.COLOR_BGR2LAB)
    
    l_bright = lab_bright[:,:,0].astype(np.float32)
    l_low = lab_low[:,:,0].astype(np.float32)
    
    avg_bright = float(np.mean(l_bright))
    avg_low = float(np.mean(l_low))
    
    ratio = avg_bright / (avg_low + 1e-5)
    
    return {
        "bright_luminance": avg_bright,
        "low_luminance": avg_low,
        "ratio": ratio
    }

def process_paint_simulation(bright_b: bytes, low_b: bytes, target_b: bytes, color_hex: str) -> dict:
    """
    End-to-End Pipeline
    1. Preprocess and Light Analysis
    2. SAM Mask Generation
    3. SDXL Generation
    """
    try:
        # 1. Lighting Analysis (OpenCV Local)
        print("Analyzing lighting...")
        light_profile = analyze_lighting(bright_b, low_b)
        print(f"Lighting Profile: {light_profile}")
        
        # Fallback processing of target color logic if we were strictly manual blending
        # but Stable Diffusion handles realism perfectly from prompt.
        
        # 2. Setup Provider
        provider = ReplicateProvider()
        
        # 3. SAM Segmentation (Cloud API)
        mask_image = provider.run_segmentation(target_b)
        
        # 4. SDXL Setup
        target_img = Image.open(io.BytesIO(target_b)).convert("RGB")
        
        prompt_template = (
            "A realistic interior wall freshly painted in {selected_color}, with natural lighting and shadows preserved. "
            "The paint blends seamlessly with the wall texture, maintaining surface imperfections and material details. "
            "Lighting varies across the wall with soft highlights and realistic shadow gradients. No color spill on furniture or objects. "
            "Photorealistic, ultra high quality, natural finish, interior photography, 4k, realistic paint simulation."
        )
        prompt = prompt_template.format(selected_color=color_hex)
        negative_prompt = "flat color, unrealistic, cartoon, oversaturated, color bleeding, low quality, blur, distorted wall, fake texture"
        
        # 5. Inpainting (Cloud API)
        final_image = provider.run_inpainting_controlnet(
            base_image=target_img,
            mask_image=mask_image,
            target_color=color_hex,
            prompt=prompt,
            negative_prompt=negative_prompt
        )
        
        # 6. Encode and Return
        out_buffer = io.BytesIO()
        final_image.save(out_buffer, format="JPEG", quality=95)
        b64_str = base64.b64encode(out_buffer.getvalue()).decode('utf-8')
        
        return {
            "status": "success",
            "image_base64": b64_str,
            "lighting_profile": light_profile
        }
        
    except Exception as e:
        logger.exception("Pipeline Error")
        return {
            "status": "error",
            "message": str(e)
        }
