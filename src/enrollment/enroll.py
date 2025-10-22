import cv2
import numpy as np
from pathlib import Path
from typing import Optional, Tuple
from datetime import datetime
import json
from loguru import logger

from src.utils.face_detector import FaceDetector
from src.config import settings

class FaceEnrollment:
    def __init__(self):
        self.detector = FaceDetector()
        self.db_file = settings.EMBEDDINGS_DIR / "face_database.json"
        self.load_database()
    
    def load_database(self):
        """Load existing face database"""
        if self.db_file.exists():
            with open(self.db_file, 'r') as f:
                self.database = json.load(f)
            logger.info(f"Loaded {len(self.database)} faces from database")
        else:
            self.database = {}
            logger.info("Created new face database")
    
    def save_database(self):
        """Save face database to disk"""
        with open(self.db_file, 'w') as f:
            json.dump(self.database, f, indent=2)
        logger.info(f"Saved {len(self.database)} faces to database")
    
    def enroll_face(
        self, 
        image_path: str, 
        user_id: str,
        metadata: Optional[dict] = None
    ) -> Tuple[bool, str, Optional[np.ndarray]]:
        """
        Enroll a face into the system
        
        Args:
            image_path: Path to face image
            user_id: Unique identifier for person
            metadata: Additional info (name, age, exam_id, etc.)
            
        Returns:
            (success, message, embedding)
        """
        try:
            # Read image
            image = cv2.imread(str(image_path))
            if image is None:
                return False, "Could not read image file", None
            
            # Detect face
            face_info = self.detector.get_largest_face(image)
            if face_info is None:
                return False, "No face detected in image", None
            
            # Check quality
            is_valid, quality_msg = self.detector.check_face_quality(face_info)
            if not is_valid:
                return False, quality_msg, None
            
            # Get embedding
            embedding = face_info['embedding']
            
            # Check if user already exists
            if user_id in self.database:
                return False, f"User {user_id} already enrolled", None
            
            # Save to database
            self.database[user_id] = {
                'embedding': embedding.tolist(),
                'enrolled_at': datetime.now().isoformat(),
                'image_path': str(image_path),
                'bbox': face_info['bbox'].tolist(),
                'det_score': face_info['det_score'],
                'metadata': metadata or {}
            }
            
            self.save_database()
            
            logger.info(f"Successfully enrolled user: {user_id}")
            return True, f"Successfully enrolled {user_id}", embedding
            
        except Exception as e:
            logger.error(f"Error enrolling face: {str(e)}")
            return False, f"Error: {str(e)}", None
    
    def get_all_embeddings(self) -> Tuple[np.ndarray, list]:
        """
        Get all embeddings and user IDs
        
        Returns:
            (embeddings_array, user_ids_list)
        """
        if not self.database:
            return np.array([]), []
        
        embeddings = []
        user_ids = []
        
        for user_id, data in self.database.items():
            embeddings.append(data['embedding'])
            user_ids.append(user_id)
        
        return np.array(embeddings, dtype=np.float32), user_ids
