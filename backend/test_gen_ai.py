import os
import sys
# Ensure backend is in path
sys.path.append(os.getcwd())

# Mock dependencies if they don't exist yet (for writing script before install finishes)
try:
    from backend.gen_ai import GenAIPipeline
    from PIL import Image
    import numpy as np
except ImportError:
    print("Dependencies not yet installed.")
    sys.exit(1)

def test_gen_ai():
    print("Testing GenAIPipeline...")
    
    # Initialize
    try:
        pipeline = GenAIPipeline()
    except Exception as e:
        print(f"Failed to initialize pipeline: {e}")
        return

    # Create dummy sketch (white background, black circle)
    print("Creating dummy sketch...")
    sketch = Image.new("RGB", (500, 500), (255, 255, 255))
    import cv2
    img_arr = np.array(sketch)
    cv2.circle(img_arr, (250, 250), 100, (0, 0, 0), 5) # Black circle
    sketch = Image.fromarray(img_arr)
    sketch.save("backend/test_sketch_input.png")
    
    # Generate
    print("Generating 2 frames...")
    try:
        images = pipeline.generate_flipbook(sketch, "red ball", count=2)
    except Exception as e:
        print(f"Generation failed: {e}")
        return

    # Verify
    if len(images) != 2:
        print(f"❌ Expected 2 images, got {len(images)}")
    else:
        print("✅ Received 2 images.")
        for i, img in enumerate(images):
            out_path = f"backend/test_gen_output_{i}.png"
            img.save(out_path)
            print(f"Saved {out_path} ({img.size})")

if __name__ == "__main__":
    test_gen_ai()
