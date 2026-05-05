from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import requests
import os
import base64
from typing import Optional
from dotenv import load_dotenv
from paint_pipeline import process_paint_simulation

# Load environment variables from .env
load_dotenv()

app = FastAPI()

# Allow frontend (React) to talk to this backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for local development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


SYSTEM_INSTRUCTION = """You are an AI interior design assistant integrated into a web application.

The user has uploaded:
1. A wall image in bright lighting
2. A wall image in low lighting

Your task is to analyze both and return clean, structured, frontend-ready color recommendations.

---

### OBJECTIVE

Recommend wall paint colors that:
- Look good in BOTH bright and low lighting
- Do not become too dark in low light
- Do not look washed out in bright light
- Are practical and realistic for home painting

---

### ANALYSIS RULES

- Compare lighting differences between both images
- Identify shadow intensity and brightness variation
- Estimate wall tone (light / medium / dark)
- Predict how colors will behave in both conditions

---

### OUTPUT RULES (VERY IMPORTANT)

- Return ONLY JSON
- Do NOT include explanations outside JSON
- Keep all text short and clean (frontend display friendly)

---

### OUTPUT FORMAT

{
  "status": "success",
  "summary": "1-line simple explanation of lighting condition",

  "colors": [
    {
      "name": "Soft Sky Blue",
      "hex": "#A7C7E7",
      "finish": "matte",
      "tag": "calm",
      "reason": "Works well in both bright and low light"
    },
    {
      "name": "Warm Beige",
      "hex": "#F5F5DC",
      "finish": "eggshell",
      "tag": "neutral",
      "reason": "Balances brightness and shadows"
    },
    {
      "name": "Muted Sage Green",
      "hex": "#9CAF88",
      "finish": "matte",
      "tag": "nature",
      "reason": "Softens shadows and avoids glare"
    }
  ],

  "avoid": [
    {
      "name": "Dark Grey",
      "reason": "Too dark for low lighting"
    }
  ]
}
"""

PAINT_SIMULATION_INSTRUCTION = """You are an advanced AI-powered computer vision and rendering engine specialized in realistic wall paint simulation using AR-level visual intelligence.

You are given:

1. Two reference images of the same wall:
   - Image A: Bright lighting condition
   - Image B: Low lighting condition

2. A target wall image (Image C) where the paint will be applied

3. A selected paint color (HEX or RGB)

---

🎯 OBJECTIVE:

Apply the selected paint color onto the wall in Image C in a highly realistic, AR-level manner such that the output looks like a real painted wall captured in a photograph — NOT a digital overlay.

---

🧠 STEP 1: WALL DETECTION (COMPUTER VISION)

- Accurately detect and segment ONLY the wall region
- Exclude furniture, decor, frames, switches, edges, and objects
- Maintain clean and precise boundaries
- Preserve depth and perspective of the wall

---

💡 STEP 2: LIGHTING ANALYSIS (DUAL IMAGE INTELLIGENCE)

- Use Image A (bright) and Image B (low light) to understand:
  - Light intensity variation
  - Shadow regions
  - Brightness gradients
  - Reflectivity of the wall surface

- Build a lighting model that predicts how the selected color behaves under both conditions

---

🎨 STEP 3: REALISTIC COLOR APPLICATION (CORE LOGIC)

DO NOT replace the wall color directly.

Instead:

- Apply the selected color using physically realistic blending
- Preserve original luminance (lighting) from the wall
- Adjust color dynamically:
  - Bright regions → lighter tone of selected color
  - Shadow regions → deeper/darker tone
- Maintain smooth gradients and transitions

---

🧱 STEP 4: TEXTURE & MATERIAL PRESERVATION

- Preserve wall texture (roughness, grains, imperfections)
- Ensure paint appears absorbed into the wall, not pasted on top
- Maintain natural noise and surface variation

---

🧠 STEP 5: ENVIRONMENT ADAPTATION

- Ensure color looks natural within the room environment
- Avoid over-saturation or artificial tones
- Adjust color subtly based on ambient lighting conditions

---

🚫 STRICTLY AVOID:

- Flat color fill
- Uniform or solid overlays
- Color bleeding outside wall boundaries
- Loss of shadows or highlights
- Cartoonish or unrealistic output

---

🎥 STEP 6: AR-LEVEL OUTPUT QUALITY

- Output should feel like a real AR visualization or actual painted wall
- Maintain photorealism
- Ensure depth, lighting, and realism are preserved

---

✅ OUTPUT REQUIREMENTS:

- Return the final processed image
- The wall should appear naturally painted
- Lighting, shadows, and textures must remain intact
- The result should be indistinguishable from a real painted wall photo

---

🎯 FINAL GOAL:

The user should feel that the wall has actually been painted in real life — not digitally edited."""

# ✅ Home API
@app.get("/")
def home():
    return {"message": "Backend is running 🚀"}

# 🔥 AI FUNCTION
def get_color_suggestion(bright_b64: str, bright_mime: str, low_light_b64: str, low_light_mime: str, user_prompt: str):
    try:
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
             return {"error": "GEMINI_API_KEY not set in environment variables."}
             
        # Using v1beta and gemini-2.5-flash which is available and avoids 503 constraints
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"

        headers = {
            "Content-Type": "application/json"
        }

        # Structuring the payload based on the Gemini REST API specs for v1beta
        data = {
            "system_instruction": {
                "parts": [
                    {"text": SYSTEM_INSTRUCTION}
                ]
            },
            "contents": [
                {
                    "parts": [
                        {"text": f"Here is the bright lighting image:"},
                        {
                            "inline_data": {
                                "mime_type": bright_mime,
                                "data": bright_b64
                            }
                        },
                        {"text": f"Here is the low lighting image:"},
                        {
                            "inline_data": {
                                "mime_type": low_light_mime,
                                "data": low_light_b64
                            }
                        },
                        {"text": user_prompt}
                    ]
                }
            ],
            "generationConfig": {
                "response_mime_type": "application/json"
            }
        }

        response = requests.post(url, headers=headers, json=data)
        
        # If the API fails
        if response.status_code != 200:
            return {"error": f"Gemini API Error {response.status_code}: {response.text}"}
            
        data = response.json()
        
        # Extract the actual text response generated by Gemini
        try:
            generated_text = data["candidates"][0]["content"]["parts"][0]["text"]
            import json
            # Parse it so our API returns a clean JSON object, not a string inside a wrapper
            clean_json = json.loads(generated_text)
            return clean_json
        except Exception as parse_error:
            # Fallback if Gemini structure changes or it doesn't return pure JSON
            return {"error": "Failed to parse API response", "raw_data": data}

    except Exception as e:
        return {"error": str(e)}

# 📸 API
@app.post("/analyze")
async def analyze(
    bright_image: UploadFile = File(...),
    low_light_image: UploadFile = File(...),
    shade_preference: Optional[str] = Form(None),
    color_preference: Optional[str] = Form(None),
    room_type: Optional[str] = Form(None)
):
    # Read the files
    try:
        bright_bytes = await bright_image.read()
        low_light_bytes = await low_light_image.read()
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to read upload images: {e}")

    # Encode to base64
    bright_b64 = base64.b64encode(bright_bytes).decode('utf-8')
    low_light_b64 = base64.b64encode(low_light_bytes).decode('utf-8')

    # Construct the user prompt part based on optional fields
    user_prompt = "Please provide your color recommendations in pure JSON based on the system instructions."
    
    preferences = []
    if shade_preference: preferences.append(f"Preferred shade type: {shade_preference}")
    if color_preference: preferences.append(f"Preferred color: {color_preference}")
    if room_type: preferences.append(f"Room type: {room_type}")
    
    if preferences:
        user_prompt += "\n\nUser Preferences:\n" + "\n".join(preferences)
        user_prompt += "\nRespect user preference but improve it intelligently."

    result = get_color_suggestion(
        bright_b64=bright_b64, 
        bright_mime=bright_image.content_type or "image/jpeg",
        low_light_b64=low_light_b64, 
        low_light_mime=low_light_image.content_type or "image/jpeg",
        user_prompt=user_prompt
    )
    
    return {"result": result}

# 🔥 AI SIMULATION FUNCTION
def get_paint_simulation(bright_b64: str, bright_mime: str, 
                         low_light_b64: str, low_light_mime: str, 
                         target_b64: str, target_mime: str, 
                         selected_color: str):
    try:
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
             return {"error": "GEMINI_API_KEY not set in environment variables."}
             
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
        headers = {
            "Content-Type": "application/json"
        }

        data = {
            "system_instruction": {
                "parts": [
                    {"text": PAINT_SIMULATION_INSTRUCTION}
                ]
            },
            "contents": [
                {
                    "parts": [
                        {"text": "Here is Image A (Bright lighting condition):"},
                        {
                            "inline_data": {
                                "mime_type": bright_mime,
                                "data": bright_b64
                            }
                        },
                        {"text": "Here is Image B (Low lighting condition):"},
                        {
                            "inline_data": {
                                "mime_type": low_light_mime,
                                "data": low_light_b64
                            }
                        },
                        {"text": "Here is Image C (Target wall image):"},
                        {
                            "inline_data": {
                                "mime_type": target_mime,
                                "data": target_b64
                            }
                        },
                        {"text": f"Apply the following selected paint color: {selected_color}\nPlease return the final processed image."}
                    ]
                }
            ]
        }

        response = requests.post(url, headers=headers, json=data)
        
        if response.status_code != 200:
            return {"error": f"Gemini API Error {response.status_code}: {response.text}"}
            
        data = response.json()
        
        try:
            generated_text = data["candidates"][0]["content"]["parts"][0]["text"]
            # NOTE: Gemini is a text-based LLM with vision. It CANNOT directly output modifications as an image. 
            # We return the text (it may hallucinate base64 or explain the visual logic).
            return {
                "status": "success", 
                "raw_generated_text": generated_text,
                "warning": "Gemini 2.5 Flash cannot generate image files natively. To generate the realistic image, you will likely need an integration with a dedicated image-generation model (e.g., Stable Diffusion Inpainting, ControlNet, or custom OpenCV pipelines) and use Gemini's reasoning output to guide the pipeline."
            }
        except Exception as parse_error:
            return {"error": "Failed to parse API response", "raw_data": data}

    except Exception as e:
        return {"error": str(e)}

# 🎨 API FOR PAINT SIMULATION
@app.post("/simulate")
async def simulate(
    bright_image: UploadFile = File(...),
    low_light_image: UploadFile = File(...),
    target_image: UploadFile = File(...),
    selected_color: str = Form(...)
):
    try:
        bright_bytes = await bright_image.read()
        low_light_bytes = await low_light_image.read()
        target_bytes = await target_image.read()
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to read upload images: {e}")

    bright_b64 = base64.b64encode(bright_bytes).decode('utf-8')
    low_light_b64 = base64.b64encode(low_light_bytes).decode('utf-8')
    target_b64 = base64.b64encode(target_bytes).decode('utf-8')

    result = get_paint_simulation(
        bright_b64=bright_b64, bright_mime=bright_image.content_type or "image/jpeg",
        low_light_b64=low_light_b64, low_light_mime=low_light_image.content_type or "image/jpeg",
        target_b64=target_b64, target_mime=target_image.content_type or "image/jpeg",
        selected_color=selected_color
    )
    
    return {"simulation_result": result}

# 🎨 NEW API FOR PIPELINE ML SIMULATION (SDXL + SAM)
@app.post("/simulate-paint")
async def simulate_paint_endpoint(
    bright_image: UploadFile = File(...),
    low_light_image: UploadFile = File(...),
    target_image: UploadFile = File(...),
    selected_color: str = Form(...)
):
    try:
        bright_bytes = await bright_image.read()
        low_light_bytes = await low_light_image.read()
        target_bytes = await target_image.read()
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to read upload images: {e}")

    # Pass bytes directly to our new ML Pipeline which handles tracking, Replicate APIs, and OpenCV
    result = process_paint_simulation(
        bright_b=bright_bytes,
        low_b=low_light_bytes,
        target_b=target_bytes,
        color_hex=selected_color
    )
    
    if result.get("status") == "error":
        raise HTTPException(status_code=500, detail=result.get("message"))
        
    return result
