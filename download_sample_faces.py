"""Download sample face images for testing"""
import urllib.request
from pathlib import Path
import ssl

# Bypass SSL verification for downloads
ssl._create_default_https_context = ssl._create_unverified_context

# Create sample faces directory
sample_dir = Path("data/sample_faces")
sample_dir.mkdir(parents=True, exist_ok=True)

# Sample face URLs (public domain)
sample_urls = [
    ("https://raw.githubusercontent.com/ageitgey/face_recognition/master/examples/obama.jpg", "person1_obama.jpg"),
    ("https://raw.githubusercontent.com/ageitgey/face_recognition/master/examples/biden.jpg", "person2_biden.jpg"),
    ("https://raw.githubusercontent.com/opencv/opencv/master/samples/data/lena.jpg", "person3_lena.jpg"),
]

print("📥 Downloading sample face images...\n")

for url, filename in sample_urls:
    filepath = sample_dir / filename
    if not filepath.exists():
        try:
            print(f"Downloading {filename}...")
            urllib.request.urlretrieve(url, filepath)
            print(f"✅ Saved to {filepath}\n")
        except Exception as e:
            print(f"❌ Error downloading {url}: {e}\n")
    else:
        print(f"⏭️  {filename} already exists\n")

print(f"✅ Sample images ready in {sample_dir}")
print("You can also add your own face images (jpg/png) to this directory!")
