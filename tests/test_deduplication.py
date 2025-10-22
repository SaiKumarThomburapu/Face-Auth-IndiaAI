import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

import cv2
import numpy as np
from src.deduplication.search import FaceDeduplication
from src.utils.face_detector import FaceDetector

def test_deduplication():
    """Test face deduplication"""
    print("Testing Face Deduplication...")
    
    dedup = FaceDeduplication()
    
    if len(dedup.user_ids) == 0:
        print("⚠️  No faces enrolled yet")
        print("   Run test_enrollment.py first")
        return
    
    print(f"✅ FAISS index built with {len(dedup.user_ids)} faces")
    
    # Test search with first enrolled face
    first_user = dedup.user_ids[0]
    first_embedding = dedup.enrollment.database[first_user]['embedding']
    
    matches = dedup.search_duplicate(
        query_embedding=np.array(first_embedding, dtype=np.float32),
        top_k=5
    )
    
    print(f"\n🔍 Search results for {first_user}:")
    for match in matches:
        print(f"   User: {match['user_id']}")
        print(f"   Similarity: {match['similarity']:.4f}")
        print(f"   Duplicate: {match['is_duplicate']}")
        print()

if __name__ == "__main__":
    test_deduplication()
