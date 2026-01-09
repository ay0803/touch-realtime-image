from PIL import Image

def process_image(input_path: str, output_path: str, width: int = None, height: int = None, quality: int = 80):
    """
    Resizes image and saves as WebP.
    """
    with Image.open(input_path) as img:
        # Convert to RGB if necessary (e.g. for PNG with alpha to JPEG, though WebP supports alpha)
        if img.mode == 'RGBA':
            # WebP handles RGBA, so we can keep it.
            pass
        elif img.mode != 'RGB':
            img = img.convert('RGB')

        # Resize with Padding (Contain mode)
        if width and height:
            target_w, target_h = width, height
            
            # Calculate aspect ratios
            img_ratio = img.width / img.height
            target_ratio = target_w / target_h

            if img_ratio > target_ratio:
                # Image is wider than target: fit to width
                new_w = target_w
                new_h = int(target_w / img_ratio)
            else:
                # Image is taller than target: fit to height
                new_h = target_h
                new_w = int(target_h * img_ratio)

            # High quality resize
            img = img.resize((new_w, new_h), Image.Resampling.LANCZOS)

            # Create new canvas with transparency
            new_img = Image.new("RGBA", (target_w, target_h), (0, 0, 0, 0))
            
            # Paste centered
            left = (target_w - new_w) // 2
            top = (target_h - new_h) // 2
            new_img.paste(img, (left, top))
            
            img = new_img

        # Save as WebP
        img.save(output_path, "WEBP", quality=quality)
