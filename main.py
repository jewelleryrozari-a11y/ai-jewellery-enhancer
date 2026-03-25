import io
import os
import uuid
import base64
import contextlib
from typing import Optional
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from PIL import Image
import torch
from diffusers import StableDiffusionImg2ImgPipeline
from rembg import remove

app = FastAPI(title="Jewellery Enhancer AI")

# Create directories for static files and generated images
os.makedirs("static", exist_ok=True)
os.makedirs("static/outputs", exist_ok=True)

app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
def read_root():
    return FileResponse("static/index.html")

# Initialize Stable Diffusion pipeline (requires GPU for acceptable speed)
device = "cuda" if torch.cuda.is_available() else "cpu"
model_id_or_path = "runwayml/stable-diffusion-v1-5"

pipe = None
print("Loading model...")
try:
    pipe = StableDiffusionImg2ImgPipeline.from_pretrained(
        model_id_or_path, 
        torch_dtype=torch.float16 if device == "cuda" else torch.float32,
        requires_safety_checker=False,
        safety_checker=None
    )
    pipe = pipe.to(device)
    if device == "cuda":
        pipe.enable_attention_slicing() # Optimize VRAM usage
    print("Model loaded successfully")
except Exception as e:
    print(f"Failed to load Stable Diffusion model: {e}")

def process_jewellery_image(input_image: Image.Image, prompt: str, num_images: int = 4) -> list[str]:
    """
    1. Removes background
    2. Runs img2img to enhance
    3. Saves generated images
    """
    # Step 1: Remove background
    bg_removed = remove(input_image).convert("RGB")
    
    # Optional enhancement prompt, customized for jewelry
    base_prompt = "professional product photography of jewellery, high resolution, 4k, studio lighting, hyper-realistic, intricate details, sharp focus, aesthetic composition, premium"
    if prompt:
        final_prompt = f"{prompt}, {base_prompt}"
    else:
        final_prompt = base_prompt

    negative_prompt = "blurry, low quality, distorted, deformed, text, watermark, bad anatomy, bad lighting, dull"

    output_paths = []
    
    if pipe is None:
        # Fallback if model failed to load
        # Return background removed version duplicated
        for i in range(num_images):
            filename = f"output_{uuid.uuid4().hex}.png"
            filepath = os.path.join("static", "outputs", filename)
            bg_removed.save(filepath)
            output_paths.append(f"/static/outputs/{filename}")
        return output_paths

    # Set parameters to preserve original design (low strength)
    strength = 0.35 
    guidance_scale = 7.5

    with torch.autocast(device) if device == "cuda" else contextlib.nullcontext(): # type: ignore
        results = pipe(
            prompt=[final_prompt] * num_images,
            negative_prompt=[negative_prompt] * num_images,
            image=bg_removed,
            strength=strength,
            guidance_scale=guidance_scale,
            num_inference_steps=30,
        ).images

    for img in results:
        filename = f"output_{uuid.uuid4().hex}.png"
        filepath = os.path.join("static", "outputs", filename)
        img.save(filepath)
        output_paths.append(f"/static/outputs/{filename}")

    return output_paths

@app.post("/api/enhance")
async def enhance_image(
    image: UploadFile = File(...),
    prompt: Optional[str] = Form(None)
):
    try:
        contents = await image.read()
        pil_img = Image.open(io.BytesIO(contents)).convert("RGB")
        
        # Resize image for processing if too large (SD v1.5 expects typical ~512x512)
        base_width = 512
        w_percent = (base_width / float(pil_img.size[0]))
        h_size = int((float(pil_img.size[1]) * float(w_percent)))
        pil_img = pil_img.resize((base_width, h_size), Image.Resampling.LANCZOS)

        output_urls = process_jewellery_image(pil_img, prompt, num_images=4)

        return JSONResponse(content={"success": True, "results": output_urls})
    except Exception as e:
        return JSONResponse(content={"success": False, "error": str(e)}, status_code=500)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
