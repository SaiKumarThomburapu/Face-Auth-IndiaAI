"""
Gradio UI for IndiaAI Face Authentication Challenge
Interactive demo for face enrollment and deduplication with liveness detection
"""

import gradio as gr
import cv2
import numpy as np
from pathlib import Path
import sys
import json
from datetime import datetime

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.enrollment.enroll import FaceEnrollment
from src.deduplication.search import FaceDeduplication
from src.utils.face_detector import FaceDetector
from src.security.liveness import LivenessDetector
from src.config import settings
from loguru import logger

# Initialize components
detector = FaceDetector()
enrollment = FaceEnrollment()
deduplication = FaceDeduplication()
liveness_detector = LivenessDetector()

# Custom CSS
custom_css = """
.container {
    max-width: 1200px;
    margin: auto;
}
.header {
    text-align: center;
    padding: 20px;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
    border-radius: 10px;
    margin-bottom: 20px;
}
.success-box {
    background-color: #d4edda;
    border: 1px solid #c3e6cb;
    color: #155724;
    padding: 15px;
    border-radius: 5px;
    margin: 10px 0;
}
.warning-box {
    background-color: #fff3cd;
    border: 1px solid #ffeeba;
    color: #856404;
    padding: 15px;
    border-radius: 5px;
    margin: 10px 0;
}
.error-box {
    background-color: #f8d7da;
    border: 1px solid #f5c6cb;
    color: #721c24;
    padding: 15px;
    border-radius: 5px;
    margin: 10px 0;
}
"""

def draw_face_box(image, face_info):
    """Draw bounding box and info on face"""
    output = image.copy()
    bbox = face_info['bbox']
    
    # Draw box
    cv2.rectangle(output, (bbox[0], bbox[1]), (bbox[2], bbox[3]), (0, 255, 0), 3)
    
    # Draw score
    score_text = f"Score: {face_info['det_score']:.2f}"
    cv2.putText(output, score_text, (bbox[0], bbox[1]-10),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
    
    # Draw landmarks if available
    if face_info.get('landmarks') is not None:
        for point in face_info['landmarks']:
            cv2.circle(output, tuple(point), 3, (0, 0, 255), -1)
    
    return output

def enroll_face_ui(image, user_id, name, exam_id):
    """
    Enroll a face from the Gradio interface with liveness detection
    """
    try:
        if image is None:
            return None, "❌ Please upload an image", ""
        
        if not user_id or user_id.strip() == "":
            return None, "❌ Please enter a User ID", ""
        
        # Convert RGB to BGR for OpenCV
        image_bgr = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
        
        # Detect face
        face_info = detector.get_largest_face(image_bgr)
        
        if face_info is None:
            return image, "❌ No face detected in image. Please upload a clear face photo.", ""
        
        # Check quality
        is_valid, quality_msg = detector.check_face_quality(face_info)
        if not is_valid:
            annotated = draw_face_box(image, face_info)
            return annotated, f"❌ {quality_msg}", ""
        
        # Liveness check
        liveness_result = liveness_detector.check_liveness(image_bgr, face_info['bbox'])
        liveness_msg = liveness_detector.get_liveness_message(liveness_result)
        
        if not liveness_result['is_live']:
            annotated = draw_face_box(image, face_info)
            warning = f"""
⚠️ **LIVENESS CHECK FAILED**

{liveness_msg}

**Detailed Analysis:**
- **Blur Score:** {liveness_result['checks']['blur']['score']:.1f} (threshold: {liveness_result['checks']['blur']['threshold']})
- **Color Diversity:** {liveness_result['checks']['color_diversity']['score']:.1f} (threshold: {liveness_result['checks']['color_diversity']['threshold']})
- **Moiré Pattern:** {'⚠️ Detected' if liveness_result['checks']['moire_pattern']['detected'] else '✅ Not Detected'}
- **Checks Passed:** {liveness_result['checks_passed']}

**Recommendations:**
- Use a live camera capture, not a photo or screen
- Ensure good lighting conditions
- Hold camera steady for clear image
"""
            return annotated, warning, ""
        
        # Save temporary image
        temp_path = settings.SAMPLE_FACES_DIR / f"{user_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
        cv2.imwrite(str(temp_path), image_bgr)
        
        # Prepare metadata
        metadata = {
            "name": name if name else "Unknown",
            "exam_id": exam_id if exam_id else "N/A",
            "enrollment_timestamp": datetime.now().isoformat(),
            "liveness_confidence": liveness_result['confidence'],
            "liveness_checks": liveness_result['checks_passed']
        }
        
        # Enroll
        success, message, embedding = enrollment.enroll_face(
            image_path=str(temp_path),
            user_id=user_id,
            metadata=metadata
        )
        
        if success:
            # CRITICAL: Rebuild FAISS index after enrollment
            deduplication.enrollment = enrollment
            deduplication.build_index()
            
            logger.info(f"✅ FAISS index rebuilt with {len(deduplication.user_ids)} faces")
            
            # Draw face box
            annotated = draw_face_box(image, face_info)
            
            # Create success message
            result = f"""
✅ **ENROLLMENT SUCCESSFUL!**

**User ID:** {user_id}
**Name:** {metadata['name']}
**Exam ID:** {metadata['exam_id']}
**Detection Score:** {face_info['det_score']:.4f}
**Face Quality:** Excellent
**Liveness Check:** {liveness_msg}
**Liveness Confidence:** {liveness_result['confidence']:.0%}
**Embedding Dimension:** {len(embedding)}
**Total Enrolled:** {len(enrollment.database)} faces

---

**Security Checks:**
- ✅ Face Detection: Passed
- ✅ Quality Check: Passed
- ✅ Liveness Detection: Passed ({liveness_result['checks_passed']})
- ✅ Duplicate Check: Not performed at enrollment

Face has been securely enrolled in the system.
"""
            
            stats = f"""📊 **Database Stats:**
- Total Enrolled: {len(enrollment.database)}
- FAISS Index Size: {len(deduplication.user_ids)}
- Last Enrolled: {user_id}
- Liveness Checks Passed: {liveness_result['checks_passed']}
"""
            
            return annotated, result, stats
        else:
            return image, f"❌ {message}", ""
    
    except Exception as e:
        logger.error(f"Enrollment error: {e}")
        import traceback
        traceback.print_exc()
        return image, f"❌ Error: {str(e)}", ""

def verify_face_ui(image):
    """
    Verify if a face is a duplicate (1:N matching) with liveness detection
    """
    try:
        if image is None:
            return None, "❌ Please upload an image", ""
        
        # Convert RGB to BGR
        image_bgr = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
        
        # Force reload enrollment data and rebuild index
        enrollment.load_database()
        deduplication.enrollment = enrollment
        deduplication.build_index()
        
        if len(enrollment.database) == 0:
            return image, "⚠️ No faces enrolled yet. Please enroll faces first.", ""
        
        logger.info(f"🔍 Searching against {len(deduplication.user_ids)} enrolled faces")
        
        # Detect face
        face_info = detector.get_largest_face(image_bgr)
        
        if face_info is None:
            return image, "❌ No face detected in image. Please upload a clear face photo.", ""
        
        # Check quality
        is_valid, quality_msg = detector.check_face_quality(face_info)
        if not is_valid:
            annotated = draw_face_box(image, face_info)
            return annotated, f"❌ {quality_msg}", ""
        
        # Liveness check
        liveness_result = liveness_detector.check_liveness(image_bgr, face_info['bbox'])
        liveness_msg = liveness_detector.get_liveness_message(liveness_result)
        
        # Get embedding
        embedding = face_info['embedding']
        logger.info(f"📊 Query embedding shape: {embedding.shape}")
        
        # Search for duplicates
        matches = deduplication.search_duplicate(embedding, top_k=5)
        
        logger.info(f"🔍 Found {len(matches)} matches")
        for match in matches:
            logger.info(f"   - {match['user_id']}: similarity={match['similarity']:.4f}, duplicate={match['is_duplicate']}")
        
        # Draw face box
        annotated = draw_face_box(image, face_info)
        
        # Liveness warning if failed
        liveness_warning = ""
        if not liveness_result['is_live']:
            liveness_warning = f"\n\n⚠️ **Liveness Warning:** {liveness_msg}\n(Continuing with verification, but this may be a spoofing attempt)"
        
        if not matches:
            result = f"""
✅ **NO DUPLICATES FOUND**

This face is **UNIQUE** in the database.
Safe to enroll for examination.

**Liveness Check:** {liveness_msg}
{liveness_warning}
"""
            match_details = "No matches found in database."
            return annotated, result, match_details
        
        best_match = matches[0]
        is_duplicate = best_match['is_duplicate']
        
        # DEBUGGING INFO
        debug_info = f"""
---
**Debug Information:**
- Similarity Score: {best_match['similarity']:.4f}
- Threshold: {settings.SIMILARITY_THRESHOLD}
- Is Duplicate: {is_duplicate}
- Total Enrolled: {len(enrollment.database)}
- FAISS Index Size: {len(deduplication.user_ids)}
- Liveness Confidence: {liveness_result['confidence']:.0%}
"""
        
        if is_duplicate:
            # Get enrolled user details
            matched_user = enrollment.database.get(best_match['user_id'], {})
            matched_metadata = matched_user.get('metadata', {})
            
            result = f"""
⚠️ **DUPLICATE DETECTED!**

**Matched User ID:** {best_match['user_id']}
**Similarity Score:** {best_match['similarity']:.4f} ({best_match['confidence_percent']:.1f}%)
**Name:** {matched_metadata.get('name', 'Unknown')}
**Exam ID:** {matched_metadata.get('exam_id', 'N/A')}
**Originally Enrolled:** {matched_user.get('enrolled_at', 'Unknown')}

⚠️ **WARNING:** This person may have already registered for the exam.

**Current Verification:**
- Liveness Check: {liveness_msg}
{liveness_warning}

{debug_info}
"""
            
            # Show all matches
            match_details = "**Top Matches:**\n\n"
            for idx, match in enumerate(matches[:5], 1):
                user_data = enrollment.database.get(match['user_id'], {})
                user_meta = user_data.get('metadata', {})
                match_details += f"{idx}. **{match['user_id']}**\n"
                match_details += f"   - Similarity: {match['similarity']:.4f} ({match['confidence_percent']:.1f}%)\n"
                match_details += f"   - Name: {user_meta.get('name', 'Unknown')}\n"
                match_details += f"   - Duplicate: {'⚠️ YES' if match['is_duplicate'] else '✅ NO'}\n\n"
            
            return annotated, result, match_details
        else:
            result = f"""
✅ **NO DUPLICATES FOUND**

This face is **UNIQUE** in the database.

**Closest Match:** {best_match['user_id']}
**Similarity:** {best_match['similarity']:.4f} ({best_match['confidence_percent']:.1f}%)
**Status:** Below duplicate threshold ({settings.SIMILARITY_THRESHOLD})

Safe to enroll for examination.

**Liveness Check:** {liveness_msg}
{liveness_warning}

{debug_info}
"""
            
            match_details = f"**Closest match:** {best_match['user_id']} ({best_match['confidence_percent']:.1f}% similar)\n\n"
            match_details += "**All Top Matches:**\n"
            for idx, match in enumerate(matches[:5], 1):
                user_data = enrollment.database.get(match['user_id'], {})
                user_meta = user_data.get('metadata', {})
                match_details += f"{idx}. **{match['user_id']}** - {user_meta.get('name', 'Unknown')}\n"
                match_details += f"   Similarity: {match['similarity']:.4f} ({match['confidence_percent']:.1f}%)\n\n"
            
            return annotated, result, match_details
    
    except Exception as e:
        logger.error(f"Verification error: {e}")
        import traceback
        traceback.print_exc()
        return image, f"❌ Error: {str(e)}", traceback.format_exc()

def get_system_stats():
    """Get system statistics"""
    enrollment.load_database()
    deduplication.build_index()
    
    stats = f"""
### 📊 System Statistics

- **Model:** InsightFace buffalo_l (99.86% LFW accuracy)
- **Embedding Dimension:** {settings.EMBEDDING_DIM}
- **Total Enrolled Faces:** {len(enrollment.database)}
- **FAISS Index Size:** {len(deduplication.user_ids)}
- **Similarity Threshold:** {settings.SIMILARITY_THRESHOLD}
- **Detection Threshold:** {settings.FACE_DETECTION_THRESHOLD}
- **Liveness Detection:** ✅ Enabled (Blur, Color, Moiré)
- **Database Path:** `{enrollment.db_file}`
- **Status:** 🟢 Online
"""
    return stats

def list_enrolled_users():
    """List all enrolled users"""
    enrollment.load_database()
    
    if len(enrollment.database) == 0:
        return "No users enrolled yet."
    
    users_list = "### 👥 Enrolled Users\n\n"
    for idx, (user_id, data) in enumerate(enrollment.database.items(), 1):
        metadata = data.get('metadata', {})
        users_list += f"{idx}. **{user_id}**\n"
        users_list += f"   - Name: {metadata.get('name', 'Unknown')}\n"
        users_list += f"   - Exam ID: {metadata.get('exam_id', 'N/A')}\n"
        users_list += f"   - Enrolled: {data.get('enrolled_at', 'Unknown')}\n"
        users_list += f"   - Liveness: {metadata.get('liveness_checks', 'N/A')}\n\n"
    
    return users_list

# Build Gradio Interface
with gr.Blocks(css=custom_css, title="IndiaAI Face Authentication") as demo:
    
    # Header
    gr.HTML("""
    <div class="header">
        <h1>🔐 IndiaAI Face Authentication Challenge</h1>
        <p>Blockchain-Backed Federated Face Authentication System</p>
        <p>Powered by InsightFace buffalo_l (99.86% accuracy) + Liveness Detection</p>
    </div>
    """)
    
    with gr.Tabs():
        
        # Tab 1: Face Enrollment
        with gr.Tab("📝 Face Enrollment"):
            gr.Markdown("### Register a new face in the system with liveness detection")
            
            with gr.Row():
                with gr.Column(scale=1):
                    enroll_image = gr.Image(label="Upload Face Image", type="numpy")
                    enroll_user_id = gr.Textbox(label="User ID", placeholder="e.g., EXAM2025_001")
                    enroll_name = gr.Textbox(label="Full Name (Optional)", placeholder="e.g., John Doe")
                    enroll_exam_id = gr.Textbox(label="Exam Registration ID (Optional)", placeholder="e.g., NDA2025_12345")
                    enroll_btn = gr.Button("✅ Enroll Face", variant="primary")
                
                with gr.Column(scale=1):
                    enroll_output_image = gr.Image(label="Detected Face")
                    enroll_result = gr.Markdown(label="Result")
                    enroll_stats = gr.Markdown(label="Statistics")
            
            enroll_btn.click(
                fn=enroll_face_ui,
                inputs=[enroll_image, enroll_user_id, enroll_name, enroll_exam_id],
                outputs=[enroll_output_image, enroll_result, enroll_stats]
            )
        
        # Tab 2: Face Verification
        with gr.Tab("🔍 Face Verification (Duplicate Detection)"):
            gr.Markdown("### Check if a face already exists in the system (1:N matching) with liveness detection")
            
            with gr.Row():
                with gr.Column(scale=1):
                    verify_image = gr.Image(label="Upload Face Image to Verify", type="numpy")
                    verify_btn = gr.Button("🔎 Check for Duplicates", variant="primary")
                
                with gr.Column(scale=1):
                    verify_output_image = gr.Image(label="Detected Face")
                    verify_result = gr.Markdown(label="Verification Result")
                    verify_matches = gr.Markdown(label="Match Details")
            
            verify_btn.click(
                fn=verify_face_ui,
                inputs=[verify_image],
                outputs=[verify_output_image, verify_result, verify_matches]
            )
        
        # Tab 3: System Dashboard
        with gr.Tab("📊 System Dashboard"):
            gr.Markdown("### System Status and Enrolled Users")
            
            with gr.Row():
                with gr.Column():
                    stats_display = gr.Markdown(value=get_system_stats())
                    refresh_stats_btn = gr.Button("🔄 Refresh Statistics")
                
                with gr.Column():
                    users_display = gr.Markdown(value=list_enrolled_users())
                    refresh_users_btn = gr.Button("🔄 Refresh User List")
            
            refresh_stats_btn.click(fn=get_system_stats, outputs=stats_display)
            refresh_users_btn.click(fn=list_enrolled_users, outputs=users_display)
    
    # Footer
    gr.Markdown("""
    ---
    ### 🎯 About This System
    
    This is a proof-of-concept for the **IndiaAI Face Authentication Challenge** demonstrating:
    - ✅ **High Accuracy:** InsightFace buffalo_l (99.86% LFW accuracy)
    - ✅ **Fast Search:** FAISS-powered 1:N matching in milliseconds
    - ✅ **Duplicate Detection:** Prevents multiple registrations
    - ✅ **Liveness Detection:** Multi-layer anti-spoofing (Blur, Color, Moiré)
    - ✅ **Quality Checks:** Automatic face quality validation
    - ✅ **Scalable:** Designed for millions of faces
    
    **Technology Stack:** InsightFace, FAISS, FastAPI, Gradio
    
    **Security Features:**
    - Face detection confidence scoring
    - Quality assessment (size, blur, pose)
    - Liveness detection (photo/screen attack prevention)
    - 1:N deduplication with cosine similarity
    
    **Database Location:** `data/embeddings/face_database.json`
    """)

if __name__ == "__main__":
    demo.launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=False,  # Set to True for public link
        show_error=True
    )


