"""
Basic Liveness Detection Module
Detects photo/video attacks using simple heuristics
"""

import cv2
import numpy as np
from typing import Tuple, Dict
from loguru import logger

class LivenessDetector:
    """
    Basic liveness detection using:
    1. Blur detection (printed photos are usually blurry)
    2. Color distribution (screens have different color profiles)
    3. Texture analysis (real skin has micro-textures)
    """
    
    def __init__(self):
        self.blur_threshold = 100.0  # Laplacian variance threshold
        self.color_diversity_threshold = 50.0
    
    def detect_blur(self, image: np.ndarray) -> Tuple[float, bool]:
        """
        Detect if image is blurry (common in photo attacks)
        
        Returns:
            (blur_score, is_live)
        """
        try:
            # Convert to grayscale
            if len(image.shape) == 3:
                gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            else:
                gray = image
            
            # Calculate Laplacian variance (focus measure)
            laplacian = cv2.Laplacian(gray, cv2.CV_64F)
            blur_score = laplacian.var()
            
            # Higher variance = sharper = more likely real
            is_live = blur_score > self.blur_threshold
            
            logger.debug(f"Blur detection: score={blur_score:.2f}, live={is_live}")
            return blur_score, is_live
            
        except Exception as e:
            logger.error(f"Blur detection error: {e}")
            return 0.0, False
    
    def detect_color_diversity(self, image: np.ndarray) -> Tuple[float, bool]:
        """
        Analyze color distribution (real faces have diverse colors)
        
        Returns:
            (diversity_score, is_live)
        """
        try:
            # Convert to LAB color space (better for skin tones)
            lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
            
            # Calculate standard deviation across color channels
            l_std = np.std(lab[:, :, 0])
            a_std = np.std(lab[:, :, 1])
            b_std = np.std(lab[:, :, 2])
            
            diversity_score = (l_std + a_std + b_std) / 3.0
            
            # Higher diversity = more likely real
            is_live = diversity_score > self.color_diversity_threshold
            
            logger.debug(f"Color diversity: score={diversity_score:.2f}, live={is_live}")
            return diversity_score, is_live
            
        except Exception as e:
            logger.error(f"Color diversity error: {e}")
            return 0.0, False
    
    def detect_screen_moire(self, image: np.ndarray) -> Tuple[bool, float]:
        """
        Detect moiré patterns (common when photographing screens)
        
        Returns:
            (has_moire, confidence)
        """
        try:
            # Convert to grayscale
            if len(image.shape) == 3:
                gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            else:
                gray = image
            
            # Apply FFT to detect periodic patterns
            f_transform = np.fft.fft2(gray)
            f_shift = np.fft.fftshift(f_transform)
            magnitude = np.abs(f_shift)
            
            # Normalize
            magnitude = (magnitude - magnitude.min()) / (magnitude.max() - magnitude.min() + 1e-8)
            
            # Check for strong periodic components (moiré pattern indicator)
            # Real faces have more random frequency distribution
            center = magnitude.shape[0] // 2
            ring = magnitude[center-20:center+20, center-20:center+20]
            moire_score = np.mean(ring)
            
            has_moire = moire_score > 0.3
            confidence = moire_score
            
            logger.debug(f"Moiré detection: score={moire_score:.2f}, has_moire={has_moire}")
            return has_moire, confidence
            
        except Exception as e:
            logger.error(f"Moiré detection error: {e}")
            return False, 0.0
    
    def check_liveness(self, image: np.ndarray, face_bbox: np.ndarray = None) -> Dict:
        """
        Comprehensive liveness check
        
        Args:
            image: Full image or face crop
            face_bbox: Face bounding box [x1, y1, x2, y2] (optional)
        
        Returns:
            Dictionary with liveness results
        """
        try:
            # If bbox provided, crop to face region
            if face_bbox is not None:
                x1, y1, x2, y2 = face_bbox
                face_crop = image[y1:y2, x1:x2]
            else:
                face_crop = image
            
            # Run all checks
            blur_score, blur_live = self.detect_blur(face_crop)
            color_score, color_live = self.detect_color_diversity(face_crop)
            has_moire, moire_confidence = self.detect_screen_moire(face_crop)
            
            # Combined decision
            checks_passed = 0
            total_checks = 3
            
            if blur_live:
                checks_passed += 1
            if color_live:
                checks_passed += 1
            if not has_moire:
                checks_passed += 1
            
            confidence = checks_passed / total_checks
            is_live = confidence >= 0.67  # At least 2/3 checks must pass
            
            result = {
                'is_live': is_live,
                'confidence': confidence,
                'checks': {
                    'blur': {
                        'score': blur_score,
                        'passed': blur_live,
                        'threshold': self.blur_threshold
                    },
                    'color_diversity': {
                        'score': color_score,
                        'passed': color_live,
                        'threshold': self.color_diversity_threshold
                    },
                    'moire_pattern': {
                        'detected': has_moire,
                        'score': moire_confidence,
                        'passed': not has_moire
                    }
                },
                'checks_passed': f"{checks_passed}/{total_checks}"
            }
            
            logger.info(f"Liveness check: live={is_live}, confidence={confidence:.2%}")
            return result
            
        except Exception as e:
            logger.error(f"Liveness check error: {e}")
            return {
                'is_live': False,
                'confidence': 0.0,
                'error': str(e)
            }
    
    def get_liveness_message(self, result: Dict) -> str:
        """Generate human-readable liveness message"""
        if result.get('error'):
            return f"❌ Liveness check failed: {result['error']}"
        
        if result['is_live']:
            return f"✅ **LIVE FACE DETECTED** (Confidence: {result['confidence']:.0%})"
        else:
            failed_checks = []
            checks = result.get('checks', {})
            
            if not checks.get('blur', {}).get('passed'):
                failed_checks.append("Image too blurry")
            if not checks.get('color_diversity', {}).get('passed'):
                failed_checks.append("Low color diversity")
            if checks.get('moire_pattern', {}).get('detected'):
                failed_checks.append("Screen moiré detected")
            
            reasons = ", ".join(failed_checks) if failed_checks else "Unknown"
            return f"⚠️ **POSSIBLE SPOOF DETECTED** (Confidence: {result['confidence']:.0%})\nReasons: {reasons}"
