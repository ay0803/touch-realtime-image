import requests
import sys

BASE_URL = "http://localhost:8000"

def test_root():
    try:
        r = requests.get(f"{BASE_URL}/")
        assert r.status_code == 200
        print("✅ Root endpoint OK")
    except Exception as e:
        print(f"❌ Root endpoint failed: {e}")
        sys.exit(1)

def test_list_images():
    try:
        r = requests.get(f"{BASE_URL}/images")
        assert r.status_code == 200
        data = r.json()
        assert "images" in data
        assert len(data["images"]) > 0
        print(f"✅ List images OK ({len(data['images'])} images found)")
        return data["images"][0]
    except Exception as e:
        print(f"❌ List images failed: {e}")
        sys.exit(1)

def test_get_image(filename):
    try:
        # 1. Original
        r = requests.get(f"{BASE_URL}/images/{filename}")
        assert r.status_code == 200
        assert r.headers["content-type"] in ["image/png", "image/jpeg", "image/webp"]
        print("✅ Get original image OK")

        # 2. Resized WebP
        r = requests.get(f"{BASE_URL}/images/{filename}?w=100&q=50")
        assert r.status_code == 200
        assert r.headers["content-type"] == "image/webp"
        print("✅ Get resized WebP OK")
        
    except Exception as e:
        print(f"❌ Get image failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    print("Starting verification...")
    test_root()
    sample_img = test_list_images()
    if sample_img:
        test_get_image(sample_img)
    print("All tests passed!")
