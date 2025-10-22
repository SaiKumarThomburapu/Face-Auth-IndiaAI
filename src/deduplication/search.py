import numpy as np
import faiss
from typing import List, Tuple, Optional
from loguru import logger

from src.config import settings
from src.enrollment.enroll import FaceEnrollment

class FaceDeduplication:
    def __init__(self):
        self.enrollment = FaceEnrollment()
        self.index = None
        self.user_ids = []
        self.build_index()
    
    def build_index(self):
        """Build FAISS index from enrolled faces using cosine similarity"""
        embeddings, user_ids = self.enrollment.get_all_embeddings()
        
        if len(embeddings) == 0:
            logger.warning("No faces in database to build index")
            self.index = None
            self.user_ids = []
            return
        
        # Normalize embeddings for cosine similarity
        faiss.normalize_L2(embeddings)
        
        # Create FAISS index (Inner Product = Cosine Similarity for normalized vectors)
        dimension = embeddings.shape[1]
        self.index = faiss.IndexFlatIP(dimension)  # Inner Product
        
        # Add embeddings to index
        self.index.add(embeddings)
        self.user_ids = user_ids
        
        logger.info(f"Built FAISS index with {len(user_ids)} faces")
    
    def search_duplicate(
        self, 
        query_embedding: np.ndarray, 
        top_k: int = 5
    ) -> List[dict]:
        """
        Search for duplicate/similar faces
        
        Args:
            query_embedding: Face embedding to search
            top_k: Number of top matches to return
            
        Returns:
            List of matches with scores
        """
        if self.index is None or len(self.user_ids) == 0:
            return []
        
        # Ensure embedding is 2D array and normalized
        if query_embedding.ndim == 1:
            query_embedding = query_embedding.reshape(1, -1)
        
        query_embedding = query_embedding.astype(np.float32)
        faiss.normalize_L2(query_embedding)
        
        # Search in FAISS index
        similarities, indices = self.index.search(
            query_embedding, 
            min(top_k, len(self.user_ids))
        )
        
        # Process results
        matches = []
        for similarity, idx in zip(similarities[0], indices[0]):
            if idx != -1:  # Valid index
                similarity_score = float(similarity)  # Already 0-1 range for cosine
                
                matches.append({
                    'user_id': self.user_ids[idx],
                    'similarity': similarity_score,
                    'is_duplicate': similarity_score > settings.SIMILARITY_THRESHOLD,
                    'confidence_percent': round(similarity_score * 100, 2)
                })
        
        return matches
    
    def check_duplicate(self, query_embedding: np.ndarray) -> Tuple[bool, Optional[dict]]:
        """
        Check if face is a duplicate
        
        Returns:
            (is_duplicate, best_match_info)
        """
        matches = self.search_duplicate(query_embedding, top_k=1)
        
        if not matches:
            return False, None
        
        best_match = matches[0]
        is_duplicate = best_match['is_duplicate']
        
        return is_duplicate, best_match if is_duplicate else None

