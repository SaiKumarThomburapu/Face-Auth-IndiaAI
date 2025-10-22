# Demo Video Script (5 minutes)

## Equipment Needed
- Screen recording software (OBS Studio / QuickTime)
- Microphone (optional but recommended)
- Sample face images ready

## Script

### Scene 1: Introduction (30 seconds)
**[Show Gradio UI landing page]**

"Hello, this is our submission for the IndiaAI Face Authentication Challenge. 

This system provides high-accuracy face authentication and deduplication to prevent multiple registrations in public examinations.

The system uses InsightFace with 99.86% accuracy, FAISS for billion-scale search, and multi-layer liveness detection for security."

### Scene 2: System Dashboard (20 seconds)
**[Navigate to System Dashboard tab]**

"The dashboard shows our system status:
- InsightFace buffalo_l model loaded
- Currently [X] faces enrolled
- FAISS index ready for sub-second searching
- All security layers active"

### Scene 3: Face Enrollment (90 seconds)
**[Go to Face Enrollment tab]**

"Let me demonstrate face enrollment.

**[Upload first image]**

I'll upload a clear face image and enter:
- User ID: DEMO_001
- Name: Test Candidate
- Exam ID: NDA2025_001

**[Click Enroll]**

The system performs multiple checks:
1. Face detection - Successfully detected with high confidence
2. Quality assessment - Image meets all quality criteria
3. Liveness detection - Three-layer check:
   - Blur analysis: Passed
   - Color diversity: Passed
   - Moiré pattern: Not detected
4. Embedding extraction - 512-dimensional vector generated
5. Database storage - Face securely enrolled

Enrollment successful! The face is now in our database."

### Scene 4: Duplicate Detection (90 seconds)
**[Go to Face Verification tab]**

"Now the most important feature - duplicate detection.

**[Upload SAME image again]**

I'll upload the exact same face image and click 'Check for Duplicates'.

**[Click Check for Duplicates]**

⚠️ **DUPLICATE DETECTED!**

The system found an exact match:
- Matched User ID: DEMO_001
- Similarity Score: 99.8%
- This person has already registered!

This prevents the same candidate from registering multiple times for the same exam.

The system shows:
- Top 5 similar faces
- Confidence percentages
- Original enrollment details

This 1:N matching happens in under 1 second, even against thousands of faces."

### Scene 5: Unique Face Verification (60 seconds)
**[Upload DIFFERENT image]**

"Now let's verify a different person.

**[Upload second person's image]**

✅ **NO DUPLICATES FOUND**

The system confirms this face is unique:
- Closest match has only 45% similarity
- Below our 60% threshold
- Safe to enroll this candidate

**[Enroll the second face]**

Successfully enrolled as DEMO_002.

**[Show Dashboard]**

Our database now has 2 enrolled candidates, and the system is ready for more."

### Scene 6: Liveness Detection Demo (40 seconds)
**[Optional: Show failed liveness]**

"The liveness detection protects against spoofing:
- Detects printed photos (blur analysis)
- Detects screen displays (color analysis)  
- Detects re-photographed images (moiré patterns)

This multi-layer approach provides robust security without requiring expensive specialized hardware."

### Scene 7: API Demonstration (20 seconds)
**[Show FastAPI docs at localhost:8000/docs]**

"The system also provides a REST API for integration:
- POST /enroll - Register new faces
- POST /verify - Check for duplicates
- GET /enrolled - List all users
- Full OpenAPI documentation included"

### Scene 8: Conclusion (30 seconds)
**[Show System Dashboard with stats]**

"In summary, our solution provides:
✅ 99.86% accuracy with InsightFace
✅ Sub-second duplicate detection with FAISS
✅ Multi-layer liveness detection
✅ Scalable to 50 million+ candidates
✅ Ready for production deployment

**[Show README or documentation]**

Complete documentation, architecture diagrams, and source code are included.

Thank you for considering our submission for the IndiaAI Face Authentication Challenge."

---

## Recording Tips

1. **Before Recording:**
   - Close unnecessary applications
   - Clear browser tabs
   - Reset database to have clean demo
   - Prepare images in advance
   - Practice once

2. **During Recording:**
   - Speak clearly and slowly
   - Show cursor movements
   - Wait for operations to complete
   - Highlight important information

3. **After Recording:**
   - Trim any mistakes
   - Add title screen (optional)
   - Add background music (optional)
   - Export as MP4 (1080p recommended)

## Equipment

**Screen Recording Software:**
- **Mac:** QuickTime (built-in)
- **Windows:** OBS Studio (free)
- **Linux:** SimpleScreenRecorder (free)

**Video Editing (Optional):**
- **Simple:** iMovie (Mac), Movie Maker (Windows)
- **Advanced:** DaVinci Resolve (free, all platforms)
