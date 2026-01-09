import os
import colorsys
import random
from PIL import Image, ImageDraw, ImageFont

# Config
OUTPUT_DIR = "src/assets/images"
IMG_COUNT = 100
IMG_WIDTH = 500
IMG_HEIGHT = 500

def generate_png_images():
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)
        print(f"Created directory: {OUTPUT_DIR}")

    print(f"Generating {IMG_COUNT} PNG images (Bouncing Ball Animation) in {OUTPUT_DIR}...")

    # Animation State
    x = IMG_WIDTH // 2
    y = IMG_HEIGHT // 2
    vx = 15
    vy = 10
    radius = 50

    for i in range(IMG_COUNT):
        # Physics Step
        x += vx
        y += vy

        # Bounce
        if x - radius < 0 or x + radius > IMG_WIDTH:
            vx *= -1
            x = max(radius, min(IMG_WIDTH - radius, x))
        if y - radius < 0 or y + radius > IMG_HEIGHT:
            vy *= -1
            y = max(radius, min(IMG_HEIGHT - radius, y))

        # Color generation (Shift hue)
        hue = i / IMG_COUNT
        rgb = colorsys.hsv_to_rgb(hue, 0.7, 0.9)
        r, g, b = int(rgb[0] * 255), int(rgb[1] * 255), int(rgb[2] * 255)
        
        # Create Image
        img = Image.new('RGB', (IMG_WIDTH, IMG_HEIGHT), color=(30, 30, 30)) # Dark Grey BG
        d = ImageDraw.Draw(img)
        
        # Draw Border
        d.rectangle([0, 0, IMG_WIDTH-1, IMG_HEIGHT-1], outline="white", width=10)
        
        # Draw Moving Circle
        d.ellipse([x-radius, y-radius, x+radius, y+radius], fill=(r, g, b))
        
        # Draw Frame Number
        try:
            # Draw simple text if possible (optional)
            pass
        except:
            pass

        filename = f"image_{i+1:03d}.png"
        path = os.path.join(OUTPUT_DIR, filename)
        img.save(path)
        if i % 10 == 0:
            print(f"Generated frame {i+1}/{IMG_COUNT}")

if __name__ == "__main__":
    generate_png_images()
