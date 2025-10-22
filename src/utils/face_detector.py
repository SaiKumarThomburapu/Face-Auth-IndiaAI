import cv2
import numpy as np
from typing import List, Tuple, Optional
import insightface
from insightface.app import FaceAnalysis
from loguru import logger
import os

class FaceDetector:
    def __init__(self, model_name: str = 'buffalo_l'):
        """
        Initialize InsightFace detector
        
        Args:
            model_name: Model name (buffalo_l for best accuracy)
        """
        logger.info(f"🔄 Loading InsightFace model: {model_name}")
        
        # Set download directory
        os.environ['INSIGHTFACE_HOME'] = str(os.path.expanduser('~/.insightface'))
        
        try:
            self.app = FaceAnalysis(
                name=model_name,
                providers=['CPUExecutionProvider']  # CPU for M2 Mac
            )
            self.app.prepare(ctx_id=0, det_size=(640, 640))
            logger.info(f"✅ InsightFace {model_name} loaded successfully")
            logger.info(f"   Loaded {len(self.app.models)} sub-models")
        except Exception as e:
            logger.error(f"❌ Failed to load InsightFace: {e}")
            raise
    
    def detect_faces(self, image: np.ndarray, min_face_size: int = 80) -> List[dict]:
        """
        Detect faces in image and return face info
        
        Args:
            image: BGR image from cv2
            min_face_size: Minimum face size in pixels
            
        Returns:
            List of face dictionaries with bbox, landmarks, embedding
        """
        try:
            # InsightFace expects RGB
            if len(image.shape) == 2:  # Grayscale
                image = cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
            
            # Detect faces
            faces = self.app.get(image)
            
            if len(faces) == 0:
                logger.debug("No faces detected in image")
                return []
            
            # Filter and process faces
            valid_faces = []
            for idx, face in enumerate(faces):
                bbox = face.bbox.astype(int)
                width = bbox[2] - bbox[0]
                height = bbox[3] - bbox[1]
                
                # Check size constraints
                if width >= min_face_size and height >= min_face_size:
                    face_info = {
                        'bbox': bbox,
                        'landmarks': face.kps.astype(int) if hasattr(face, 'kps') else None,
                        'embedding': face.embedding,
                        'det_score': float(face.det_score),
                        'face_area': width * height,
                        'age': int(face.age) if hasattr(face, 'age') else None,
                        'gender': int(face.gender) if hasattr(face, 'gender') else None,
                    }
                    valid_faces.append(face_info)
            
            # Sort by detection score (highest first)
            valid_faces.sort(key=lambda x: x['det_score'], reverse=True)
            
            logger.debug(f"Detected {len(valid_faces)} valid faces (from {len(faces)} total)")
            return valid_faces
            
        except Exception as e:
            logger.error(f"Error detecting faces: {str(e)}")
            return []
    
    def get_largest_face(self, image: np.ndarray) -> Optional[dict]:
        """Get the largest/best face in image"""
        faces = self.detect_faces(image)
        if not faces:
            return None
        
        # Return face with highest detection score (already sorted)
        return faces[0]
    
    def check_face_quality(self, face_info: dict) -> Tuple[bool, str]:
        """
        Check if face quality is good enough for enrollment
        
        Returns:
            (is_valid, message)
        """
        # Check detection score
        if face_info['det_score'] < 0.7:
            return False, f"Low detection confidence ({face_info['det_score']:.2f}). Use clearer image."
        
        # Check face size
        bbox = face_info['bbox']
        width = bbox[2] - bbox[0]
        height = bbox[3] - bbox[1]
        
        if width < 112 or height < 112:
            return False, f"Face too small ({width}x{height}px). Move closer or use higher resolution."
        
        if width > 2000 or height > 2000:
            return False, f"Face too large ({width}x{height}px). Move back or reduce resolution."
        
        # Check aspect ratio
        aspect_ratio = width / height
        if aspect_ratio < 0.6 or aspect_ratio > 1.6:
            return False, f"Face distorted (ratio: {aspect_ratio:.2f}). Use frontal view."
        
        return True, "✅ Face quality excellent"
    
    def draw_faces(self, image: np.ndarray, faces: List[dict]) -> np.ndarray:
        """Draw bounding boxes and landmarks on image"""
        output = image.copy()
        
        for face in faces:
            # Draw bounding box
            bbox = face['bbox']
            cv2.rectangle(output, (bbox[0], bbox[1]), (bbox[2], bbox[3]), (0, 255, 0), 2)
            
            # Draw detection score
            score_text = f"{face['det_score']:.2f}"
            cv2.putText(output, score_text, (bbox[0], bbox[1]-10), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
            
            # Draw landmarks if available
            if face['landmarks'] is not None:
                for point in face['landmarks']:
                    cv2.circle(output, tuple(point), 2, (0, 0, 255), -1)
        
        return output


