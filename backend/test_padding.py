import os
from PIL import Image
from image_utils import process_image

def test_padding():
    # 1. Create a non-square test image (e.g. 100x200 rectangle)
    test_src = "backend/test_rect.png"
    img = Image.new("RGB", (100, 200), (255, 0, 0)) # Red rectangle
    img.save(test_src)
    print(f"Created test image: {test_src} (100x200)")

    # 2. Process it to 500x500
    test_out = "backend/test_padded.webp"
    target_size = 500
    
    print(f"Processing to {target_size}x{target_size}...")
    process_image(test_src, test_out, width=target_size, height=target_size)

    # 3. Verify output
    with Image.open(test_out) as out:
        print(f"Output size: {out.size}")
        if out.size == (target_size, target_size):
            print("✅ Size is correct.")
        else:
            print(f"❌ Size mismatch: expected {target_size}, got {out.size}")

        # Check center pixel (should be red)
        center_pixel = out.getpixel((target_size//2, target_size//2))
        print(f"Center pixel: {center_pixel} (Should be Red)")
        
        # Check corner pixel (should be transparent)
        corner_pixel = out.getpixel((0, 0))
        print(f"Corner pixel: {corner_pixel} (Should be Transparent)")

    # Cleanup
    os.remove(test_src)
    os.remove(test_out)

if __name__ == "__main__":
    test_padding()
