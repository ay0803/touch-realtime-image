"""
Backend API for "Touch Realtime Image"

Responsibilities:
1.  Serve images from `src/assets/images` directory.
2.  Provide on-the-fly resizing/optimization (if requested).
3.  Manage caching of processed images.

@author 2nd Developer (Implementation), 3rd Developer (Docs)
"""
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
import os
from .image_utils import process_image
# from .gen_ai import GenAIPipeline # Delayed import or global var?
# Let's use a global variable to hold the heavy model
gen_ai_pipe = None

app = FastAPI()

# Config
DEFAULT_IMAGES_DIR = "src/assets/images"
GENERATED_IMAGES_DIR = "src/assets/generated"
CACHE_DIR = "backend/cache"

# Ensure output dirs exist
for d in [DEFAULT_IMAGES_DIR, GENERATED_IMAGES_DIR, CACHE_DIR]:
    if not os.path.exists(d):
        os.makedirs(d)

# CORS - Allow all for now, refine later
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup_event():
    global gen_ai_pipe
    print("Startup: Initializing AI Model... (This may take time)")
    # Conditional import to avoid crashing if dependencies aren't ready yet during dev
    try:
        from .gen_ai import GenAIPipeline
        gen_ai_pipe = GenAIPipeline()
    except ImportError as e:
        print(f"Warning: AI dependencies not found. GenAI features disabled. {e}")

@app.post("/generate")
async def generate_images(
    file: UploadFile = File(...),
    prompt: str = Form(...),
    count: int = Form(30)
):
    """
    Generates a flipbook from a sketch.
    Returns JSON with list of generated filenames.
    """
    global gen_ai_pipe
    if not gen_ai_pipe:
        raise HTTPException(status_code=503, detail="AI Model not loaded")

    # Clear previous generated images?
    # For now, let's just overwrite logic or clear dir.
    # To keep it "Flipbook", we probably want to clean the directory first to avoid old frames mixing.
    for f in os.listdir(GENERATED_IMAGES_DIR):
        os.remove(os.path.join(GENERATED_IMAGES_DIR, f))

    # Save uploaded sketch temporarily
    sketch_path = f"backend/temp_sketch.png"
    with open(sketch_path, "wb") as buffer:
        buffer.write(await file.read())

    # Generate
    try:
        from PIL import Image
        sketch_img = Image.open(sketch_path).convert("RGB")
        
        frames = gen_ai_pipe.generate_flipbook(sketch_img, prompt, count)
        
        # Save frames to GENERATED_IMAGES_DIR
        generated_files = []
        for i, frame in enumerate(frames):
            # Strict naming: image_001.png
            filename = f"image_{i+1:03d}.png"
            path = os.path.join(GENERATED_IMAGES_DIR, filename)
            frame.save(path)
            generated_files.append(filename)
            
        return {"message": "Generation Complete", "images": generated_files, "source": "generated"}
        
    except Exception as e:
        print(f"Generation Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/")
async def root():
    return {"message": "Touch Realtime Image Backend API"}

@app.get("/images")
async def list_images(source: str = Query("default", regex="^(default|generated)$")):
    """Returns a list of available image filenames from the specified source."""
    target_dir = DEFAULT_IMAGES_DIR if source == "default" else GENERATED_IMAGES_DIR
    
    if not os.path.exists(target_dir):
         return {"images": []}
    
    files = sorted([f for f in os.listdir(target_dir) if f.lower().endswith(('.png', '.jpg', '.jpeg', '.webp'))])
    return {"images": files}

@app.get("/images/{filename}")
async def get_image(
    filename: str, 
    source: str = Query("default", regex="^(default|generated)$"),
    w: int = Query(None, description="Width"), 
    h: int = Query(None, description="Height"),
    q: int = Query(80, description="Quality (1-100)")
):
    """
    Serves an image, optionally resized and converted to WebP.
    """
    target_dir = DEFAULT_IMAGES_DIR if source == "default" else GENERATED_IMAGES_DIR
    original_path = os.path.join(target_dir, filename)
    
    # Security check: prevent directory traversal
    if ".." in filename or not os.path.abspath(original_path).startswith(os.path.abspath(target_dir)):
        raise HTTPException(status_code=403, detail="Invalid filename")

    if not os.path.exists(original_path):
        raise HTTPException(status_code=404, detail="Image not found")

    # If no resizing requested, return original
    if w is None and h is None:
        return FileResponse(original_path)

    # Generate cache filename
    # Format: {source}_{name}_{w}x{h}_q{q}.webp (Include source in cache key to avoid collisions if names match)
    name_only, _ = os.path.splitext(filename)
    cache_filename = f"{source}_{name_only}_{w or 'orig'}x{h or 'orig'}_q{q}.webp"
    cache_path = os.path.join(CACHE_DIR, cache_filename)

    # Serve from cache if exists
    if os.path.exists(cache_path):
        return FileResponse(cache_path)

    # Process and save to cache
    try:
        process_image(original_path, cache_path, w, h, q)
        return FileResponse(cache_path)
    except Exception as e:
        print(f"Error processing image: {e}")
        raise HTTPException(status_code=500, detail="Image processing failed")
