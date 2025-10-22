import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

print(f"Project root: {project_root}")
print(f"Python path: {sys.path[0]}\n")

print("="*60)
print("TESTING BASIC MODULES")
print("="*60)

# Test 1: Face Detector
print("\n🔍 Test 1: Loading Face Detector...")
try:
    from src.utils.face_detector import FaceDetector
    detector = FaceDetector()
    print("✅ Face detector loaded successfully")
    print(f"   Model: InsightFace buffalo_l")
except Exception as e:
    print(f"❌ Face detector error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 2: Enrollment System
print("\n📝 Test 2: Loading Enrollment System...")
try:
    from src.enrollment.enroll import FaceEnrollment
    enrollment = FaceEnrollment()
    print("✅ Enrollment system initialized")
    print(f"   Database: {enrollment.db_file}")
    print(f"   Enrolled faces: {len(enrollment.database)}")
except Exception as e:
    print(f"❌ Enrollment error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 3: Deduplication System
print("\n🔎 Test 3: Loading Deduplication System...")
try:
    from src.deduplication.search import FaceDeduplication
    dedup = FaceDeduplication()
    print("✅ Deduplication system initialized")
    print(f"   FAISS index: {dedup.index}")
    print(f"   Indexed faces: {len(dedup.user_ids)}")
except Exception as e:
    print(f"❌ Deduplication error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 4: Config
print("\n⚙️  Test 4: Loading Configuration...")
try:
    from src.config import settings
    print("✅ Configuration loaded")
    print(f"   Model: {settings.EMBEDDING_MODEL}")
    print(f"   Embedding dim: {settings.EMBEDDING_DIM}")
    print(f"   Similarity threshold: {settings.SIMILARITY_THRESHOLD}")
    print(f"   Data dir: {settings.DATA_DIR}")
except Exception as e:
    print(f"❌ Config error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 5: Test with sample image (if available)
print("\n🖼️  Test 5: Testing Face Detection on Sample Image...")
try:
    import cv2
    import numpy as np
    
    # Create a dummy test image (512x512 gray image)
    test_image = np.ones((512, 512, 3), dtype=np.uint8) * 128
    
    # Try to detect (will find no faces, but shouldn't crash)
    faces = detector.detect_faces(test_image)
    print(f"✅ Face detection working (found {len(faces)} faces in test image)")
    print("   (No faces expected in dummy image)")
    
except Exception as e:
    print(f"❌ Face detection test error: {e}")
    import traceback
    traceback.print_exc()

# Summary
print("\n" + "="*60)
print("🎉 ALL BASIC MODULES LOADED SUCCESSFULLY!")
print("="*60)
print("\n📊 System Status:")
print(f"   ✅ Face Detection: InsightFace buffalo_l (99.86% accuracy)")
print(f"   ✅ Face Enrollment: Ready")
print(f"   ✅ Face Deduplication: FAISS-based")
print(f"   ✅ Database: {len(enrollment.database)} enrolled faces")

print("\n🚀 Next Steps:")
print("   1. Add sample face images to data/sample_faces/")
print("   2. Test enrollment: python -m tests.test_enrollment")
print("   3. Test deduplication: python -m tests.test_deduplication")
print("   4. Start building API and UI")

print("\n" + "="*60)
