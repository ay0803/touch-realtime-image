import torch
from diffusers import StableDiffusionControlNetPipeline, ControlNetModel, UniPCMultistepScheduler
from PIL import Image
from diffusers.utils import load_image
import cv2
import numpy as np
import random

class GenAIPipeline:
    def __init__(self):
        print("Initializing GenAIPipeline...")
        self.device = "mps" if torch.backends.mps.is_available() else "cpu"
        # self.device = "cpu" # Sandbox restriction: Force CPU if MPS is unstable, but user has Mac.
        # Let's try MPS first.
        print(f"Using device: {self.device}")

        # Models
        # Using a small SD1.5 based model or standard SD1.5 for speed/compatibility
        sd_model_id = "runwayml/stable-diffusion-v1-5"
        controlnet_model_id = "lllyasviel/sd-controlnet-canny"

        print("Loading ControlNet...")
        self.controlnet = ControlNetModel.from_pretrained(
            controlnet_model_id, 
            torch_dtype=torch.float16 if self.device == "mps" else torch.float32,
            use_safetensors=True
        )

        print("Loading Stable Diffusion Pipeline...")
        self.pipe = StableDiffusionControlNetPipeline.from_pretrained(
            sd_model_id,
            controlnet=self.controlnet,
            torch_dtype=torch.float16 if self.device == "mps" else torch.float32,
            use_safetensors=True,
            safety_checker=None # Disable for speed/local use
        )

        # Scheduler optimization
        self.pipe.scheduler = UniPCMultistepScheduler.from_config(self.pipe.scheduler.config)
        
        # Enable Model Offloading if low memory (Optional)
        # self.pipe.enable_model_cpu_offload() 
        self.pipe.to(self.device)
        
        # Warmup?
        print("GenAIPipeline Ready.")

    def preprocess_sketch(self, pil_image):
        """
        Convert sketch to Canny edge map if needed, or just invert/prepare.
        For ControlNet Canny, we need an edge map. 
        If input is already a black/white sketch, we might just use it or refine it.
        Let's assume input is a white background sketch.
        """
        image = np.array(pil_image)
        
        # Simple Canny
        low_threshold = 100
        high_threshold = 200
        
        # Convert to grayscale if needed
        if len(image.shape) == 3:
            image = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
            
        image = cv2.Canny(image, low_threshold, high_threshold)
        image = image[:, :, None]
        image = np.concatenate([image, image, image], axis=2)
        return Image.fromarray(image)

    def generate_flipbook(self, sketch_image: Image.Image, prompt: str, count: int = 30):
        """
        Generates 'count' images based on the sketch and prompt.
        Varies the seed to create the "Flipbook" shimmering effect.
        """
        canny_image = self.preprocess_sketch(sketch_image)
        
        generated_images = []
        positive_prompt = f"{prompt}, best quality, extremely detailed"
        negative_prompt = "monochrome, lowres, bad anatomy, worst quality, low quality"

        # Batch generation could be faster, but let's do loop for control/progress
        # Or generate in small batches.
        
        print(f"Generating {count} frames...")
        
        # Generator with random seeds
        # To make it "shimmer" but stay consistent, we use same control image and prompt, just different noise.
        
        for i in range(count):
            seed = random.randint(0, 2**32 - 1)
            generator = torch.Generator(device="cpu").manual_seed(seed) # Generator usually CPU for reproducibility
            
            output = self.pipe(
                positive_prompt,
                negative_prompt=negative_prompt,
                image=canny_image,
                num_inference_steps=20,
                generator=generator,
                controlnet_conditioning_scale=1.0,
                height=500, # Strict size
                width=500,
                output_type="pil"
            ).images[0]
            
            generated_images.append(output)
            print(f"Generated frame {i+1}/{count}")

        return generated_images
