from pathlib import Path
from pydantic_settings import BaseSettings  # Changed from pydantic import

class Settings(BaseSettings):
    # Paths
    PROJECT_ROOT: Path = Path(__file__).parent.parent
    DATA_DIR: Path = PROJECT_ROOT / "data"
    MODELS_DIR: Path = PROJECT_ROOT / "models"
    EMBEDDINGS_DIR: Path = DATA_DIR / "embeddings"
    FAISS_INDEX_DIR: Path = DATA_DIR / "faiss_index"
    SAMPLE_FACES_DIR: Path = DATA_DIR / "sample_faces"
    
    # Face Detection Settings
    FACE_DETECTION_THRESHOLD: float = 0.5
    MIN_FACE_SIZE: int = 80
    MAX_FACE_SIZE: int = 2000
    
    # Face Recognition Settings (InsightFace buffalo_l)
    EMBEDDING_MODEL: str = "buffalo_l"  # Options: buffalo_l, buffalo_s, antelopev2
    EMBEDDING_DIM: int = 512
    SIMILARITY_THRESHOLD: float = 0.6  # Cosine similarity (lower = stricter)
    
    # FAISS Settings
    FAISS_INDEX_TYPE: str = "IndexFlatIP"  # Inner Product for cosine similarity
    
    # API Settings
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    
    # Liveness Detection
    BLINK_THRESHOLD: int = 3
    MOTION_THRESHOLD: float = 0.1
    
    # Quality Thresholds
    MIN_FACE_QUALITY_SCORE: float = 0.5
    MIN_FACE_SIZE_PIXELS: int = 112
    
    class Config:
        env_file = ".env"

settings = Settings()

# Create directories
for dir_path in [
    settings.DATA_DIR,
    settings.MODELS_DIR,
    settings.EMBEDDINGS_DIR,
    settings.FAISS_INDEX_DIR,
    settings.SAMPLE_FACES_DIR,
]:
    dir_path.mkdir(parents=True, exist_ok=True)


