import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

import cv2
import numpy as np
from src.enrollment.enroll import FaceEnrollment
from src.utils.face_detector import FaceDetector

def test_enrollment_with_sample():
    """Test enrollment with a real image"""
    print("Testing Face Enrollment...")
    
    enrollment = FaceEnrollment()
    
    # Check if sample faces exist
    sample_dir = project_root / "data" / "sample_faces"
    sample_images = list(sample_dir.glob("*.jpg")) + list(sample_dir.glob("*.png"))
    
    if not sample_images:
        print("⚠️  No sample images found in data/sample_faces/")
        print("   Please add some face images to test enrollment")
        return
    
    print(f"Found {len(sample_images)} sample images")
    
    # Test enrollment with first image
    test_image = sample_images[0]
    user_id = f"test_user_{test_image.stem}"
    
    success, message, embedding = enrollment.enroll_face(
        image_path=str(test_image),
        user_id=user_id,
        metadata={"source": "test"}
    )
    
    if success:
        print(f"✅ {message}")
        print(f"   User ID: {user_id}")
        print(f"   Embedding shape: {embedding.shape}")
    else:
        print(f"❌ {message}")

if __name__ == "__main__":
    test_enrollment_with_sample()
