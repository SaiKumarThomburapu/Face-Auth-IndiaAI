from fastapi import FastAPI, File, UploadFile, HTTPException, Form
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
import cv2
import numpy as np
from pathlib import Path
import sys
import uuid
from datetime import datetime

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.enrollment.enroll import FaceEnrollment
from src.deduplication.search import FaceDeduplication
from src.utils.face_detector import FaceDetector
from src.config import settings
from loguru import logger

# Initialize FastAPI
app = FastAPI(
    title="IndiaAI Face Authentication API",
    description="Face authentication and deduplication system for exam integrity",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize components
detector = FaceDetector()
enrollment = FaceEnrollment()
deduplication = FaceDeduplication()

# Response models
class EnrollResponse(BaseModel):
    success: bool
    message: str
    user_id: Optional[str] = None
    face_quality: Optional[str] = None
    det_score: Optional[float] = None

class VerifyResponse(BaseModel):
    success: bool
    is_duplicate: bool
    message: str
    matches: Optional[List[dict]] = None
    best_match: Optional[dict] = None

class StatusResponse(BaseModel):
    status: str
    model: str
    total_enrolled: int
    embedding_dim: int
    similarity_threshold: float

# Routes
@app.get("/", response_model=StatusResponse)
async def root():
    """API health check and status"""
    return StatusResponse(
        status="online",
        model=settings.EMBEDDING_MODEL,
        total_enrolled=len(enrollment.database),
        embedding_dim=settings.EMBEDDING_DIM,
        similarity_threshold=settings.SIMILARITY_THRESHOLD
    )

@app.post("/enroll", response_model=EnrollResponse)
async def enroll_face(
    file: UploadFile = File(...),
    user_id: str = Form(...),
    name: Optional[str] = Form(None),
    exam_id: Optional[str] = Form(None),
    metadata: Optional[str] = Form(None)
):
    """
    Enroll a new face into the system
    
    Args:
        file: Face image file (jpg/png)
        user_id: Unique identifier for the person
        name: Person's name (optional)
        exam_id: Exam registration ID (optional)
        metadata: Additional JSON metadata (optional)
    """
    try:
        # Read uploaded file
        contents = await file.read()
        nparr = np.frombuffer(contents, np.uint8)
        image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if image is None:
            raise HTTPException(status_code=400, detail="Invalid image file")
        
        # Save temporary file
        temp_path = settings.SAMPLE_FACES_DIR / f"temp_{uuid.uuid4()}.jpg"
        cv2.imwrite(str(temp_path), image)
        
        # Build metadata
        meta = {
            "name": name,
            "exam_id": exam_id,
            "enrolled_at": datetime.now().isoformat(),
            "image_filename": file.filename
        }
        if metadata:
            import json
            meta.update(json.loads(metadata))
        
        # Enroll face
        success, message, embedding = enrollment.enroll_face(
            image_path=str(temp_path),
            user_id=user_id,
            metadata=meta
        )
        
        if success:
            # Rebuild FAISS index
            deduplication.build_index()
            
            # Get face info for response
            face_info = detector.get_largest_face(image)
            
            return EnrollResponse(
                success=True,
                message=message,
                user_id=user_id,
                face_quality="Excellent",
                det_score=face_info['det_score'] if face_info else None
            )
        else:
            # Clean up temp file
            temp_path.unlink(missing_ok=True)
            return EnrollResponse(
                success=False,
                message=message
            )
    
    except Exception as e:
        logger.error(f"Enrollment error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/verify", response_model=VerifyResponse)
async def verify_face(file: UploadFile = File(...)):
    """
    Verify if a face is a duplicate in the system (1:N matching)
    
    Args:
        file: Face image file to verify
    """
    try:
        # Read uploaded file
        contents = await file.read()
        nparr = np.frombuffer(contents, np.uint8)
        image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if image is None:
            raise HTTPException(status_code=400, detail="Invalid image file")
        
        # Detect face
        face_info = detector.get_largest_face(image)
        
        if face_info is None:
            return VerifyResponse(
                success=False,
                is_duplicate=False,
                message="No face detected in image"
            )
        
        # Check quality
        is_valid, quality_msg = detector.check_face_quality(face_info)
        if not is_valid:
            return VerifyResponse(
                success=False,
                is_duplicate=False,
                message=quality_msg
            )
        
        # Search for duplicates
        embedding = face_info['embedding']
        matches = deduplication.search_duplicate(embedding, top_k=5)
        
        if not matches:
            return VerifyResponse(
                success=True,
                is_duplicate=False,
                message="No matches found - face is unique",
                matches=[]
            )
        
        best_match = matches[0]
        is_duplicate = best_match['is_duplicate']
        
        if is_duplicate:
            return VerifyResponse(
                success=True,
                is_duplicate=True,
                message=f"⚠️ DUPLICATE DETECTED! Match with {best_match['user_id']}",
                matches=matches,
                best_match=best_match
            )
        else:
            return VerifyResponse(
                success=True,
                is_duplicate=False,
                message="✅ No duplicates found - face is unique",
                matches=matches,
                best_match=best_match
            )
    
    except Exception as e:
        logger.error(f"Verification error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/enrolled/{user_id}")
async def get_enrolled_user(user_id: str):
    """Get details of an enrolled user"""
    if user_id not in enrollment.database:
        raise HTTPException(status_code=404, detail="User not found")
    
    user_data = enrollment.database[user_id].copy()
    # Don't send embedding in response (too large)
    user_data.pop('embedding', None)
    return user_data

@app.get("/enrolled")
async def list_enrolled_users():
    """List all enrolled users"""
    users = []
    for user_id, data in enrollment.database.items():
        user_info = {
            "user_id": user_id,
            "enrolled_at": data.get('enrolled_at'),
            "metadata": data.get('metadata', {})
        }
        users.append(user_info)
    return {"total": len(users), "users": users}

@app.delete("/enrolled/{user_id}")
async def delete_enrolled_user(user_id: str):
    """Delete an enrolled user"""
    if user_id not in enrollment.database:
        raise HTTPException(status_code=404, detail="User not found")
    
    del enrollment.database[user_id]
    enrollment.save_database()
    deduplication.build_index()
    
    return {"success": True, "message": f"User {user_id} deleted"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=settings.API_HOST, port=settings.API_PORT)
