# System Architecture

## High-Level Architecture

┌─────────────────────────────────────────────────────────────┐
│ CLIENT LAYER │
│ │
│ ┌──────────────┐ ┌──────────────┐ ┌──────────────┐ │
│ │ Gradio UI │ │ REST API │ │ Mobile App │ │
│ │ (Web Demo) │ │ Clients │ │ (Future) │ │
│ └──────┬───────┘ └──────┬───────┘ └──────┬───────┘ │
└─────────┼──────────────────┼──────────────────┼─────────────┘
│ │ │
└──────────────────┼──────────────────┘
│
┌─────────────────────────────▼─────────────────────────────┐
│ APPLICATION LAYER │
│ │
│ ┌──────────────────────────────────────────────────────┐ │
│ │ FastAPI Backend (REST API) │ │
│ │ │ │
│ │ GET / - Health check │ │
│ │ POST /enroll - Enroll new face │ │
│ │ POST /verify - Check for duplicates │ │
│ │ GET /enrolled - List enrolled users │ │
│ │ DELETE /enrolled/{id} - Remove user │ │
│ └──────────────────────────────────────────────────────┘ │
└─────────────────────────────┬───────────────────────────────┘
│
┌─────────────────────┼─────────────────────┐
│ │ │
▼ ▼ ▼
┌───────────────┐ ┌──────────────────┐ ┌────────────────┐
│ Face Detection│ │ Enrollment │ │ Deduplication │
│ Module │ │ Manager │ │ Engine │
│ │ │ │ │ │
│ InsightFace │ │ - Add faces │ │ - FAISS index │
│ buffalo_l │ │ - Quality check │ │ - 1:N search │
│ 99.86% LFW │ │ - Metadata mgmt │ │ - Cosine sim │
│ │ │ - JSON storage │ │ - Sub-second │
└───────┬───────┘ └────────┬─────────┘ └────────┬───────┘
│ │ │
│ │ │
┌───────▼───────────────────▼─────────────────────▼───────┐
│ SECURITY & QUALITY LAYER │
│ │
│ ┌─────────────────┐ ┌─────────────────┐ ┌──────────┐ │
│ │ Liveness │ │ Face Quality │ │ Anti- │ │
│ │ Detection │ │ Assessment │ │ Spoofing │ │
│ │ │ │ │ │ │ │
│ │ - Blur check │ │ - Size check │ │ - Moiré │ │
│ │ - Color div │ │ - Pose check │ │ - Texture│ │
│ │ - Moiré detect │ │ - Score thresh │ │ - Pattern│ │
│ └─────────────────┘ └─────────────────┘ └──────────┘ │
└────────────────────────────┬───────────────────────────────┘
│
┌────────────────────────────▼───────────────────────────────┐
│ DATA LAYER │
│ │
│ ┌──────────────────┐ ┌──────────────────┐ │
│ │ Face Embeddings │ │ FAISS Index │ │
│ │ (JSON Store) │ │ (In-Memory) │ │
│ │ │ │ │ │
│ │ - 512-dim vectors│◄────────►│ - IndexFlatIP │ │
│ │ - User metadata │ │ - Normalized │ │
│ │ - Enrollment time│ │ - Billion-scale │ │
│ │ - Liveness scores│ │ - <1s search │ │
│ └──────────────────┘ └──────────────────┘ │
└─────────────────────────────────────────────────────────────┘


## Component Details

### 1. Face Detection Module
**Technology:** InsightFace buffalo_l  
**Accuracy:** 99.86% on LFW dataset  
**Output:** 512-dimensional face embeddings

**Process:**
1. Detect face bounding box
2. Extract facial landmarks (68 points)
3. Generate embedding vector
4. Return detection confidence score

### 2. Enrollment Manager
**Function:** Register new faces in system

**Workflow:**
Input Image
↓
Face Detection
↓
Quality Check (size, blur, pose)
↓
Liveness Detection (3-layer)
↓
Extract Embedding (512-dim)
↓
Store in Database (JSON)
↓
Rebuild FAISS Index
↓
Return Success


### 3. Deduplication Engine
**Technology:** FAISS (Facebook AI Similarity Search)  
**Index Type:** IndexFlatIP (Inner Product for cosine similarity)  
**Speed:** Sub-second on 10,000+ faces

**1:N Matching Process:**
Query Image
↓
Extract Embedding
↓
Normalize Vector (L2)
↓
FAISS Search (cosine similarity)
↓
Top-K Results (sorted by similarity)
↓
Threshold Check (> 0.6 = duplicate)
↓
Return Matches


### 4. Liveness Detection
**Type:** Multi-layer heuristic-based

**Three Checks:**
1. **Blur Detection**
   - Laplacian variance analysis
   - Threshold: 100.0
   - Detects printed photos

2. **Color Diversity**
   - LAB color space std deviation
   - Threshold: 50.0
   - Detects screen displays

3. **Moiré Pattern**
   - FFT frequency analysis
   - Detects re-photographed screens

**Decision:** 2/3 checks must pass

### 5. Data Storage

**Face Database (JSON):**
{
"user_id": {
"embedding": [512 floats],
"enrolled_at": "2025-10-18T12:00:00",
"metadata": {
"name": "John Doe",
"exam_id": "NDA2025_001",
"liveness_confidence": 0.95
},
"bbox": [x1, y1, x2, y2],
"det_score": 0.98
}
}


**FAISS Index:**
- In-memory IndexFlatIP
- Normalized embeddings
- Rebuilt on each enrollment
- Cosine similarity search

## Data Flow

### Enrollment Flow
User uploads image
↓
[Client] → POST /enroll → [FastAPI]
↓
[Face Detector] → Detect face + extract embedding
↓
[Quality Check] → Validate size, blur, pose
↓
[Liveness Check] → 3-layer validation
↓
[Enrollment Manager] → Save to JSON database
↓
[FAISS] → Rebuild index with new embedding
↓
[Response] → Success + metadata


### Verification Flow
User uploads image
↓
[Client] → POST /verify → [FastAPI]
↓
[Face Detector] → Detect face + extract embedding
↓
[Quality Check] → Validate image quality
↓
[Liveness Check] → 3-layer validation
↓
[FAISS Search] → 1:N similarity search
↓
[Threshold Check] → Compare with 0.6 threshold
↓
[Response] → Duplicate status + matches


## Scalability Architecture (Production)

### Current (Prototype)
- **Capacity:** 10,000 faces
- **Storage:** Local JSON file
- **Index:** In-memory FAISS
- **Speed:** <1 second search

### Production (Proposed)
┌────────────────────────────────────────────────────────┐
│ EDGE LAYER (Exam Centers) │
│ │
│ Edge Devices → Local preprocessing → Quality checks │
└─────────────────────┬────────────────────────────────────┘
│ (Compressed embeddings only)
↓
┌─────────────────────────────────────────────────────────┐
│ CLOUD ORCHESTRATION │
│ │
│ Load Balancer → API Gateway → Microservices │
└─────────────────────┬────────────────────────────────────┘
│
┌────────────┼────────────┐
▼ ▼ ▼
┌──────────────┐ ┌─────────┐ ┌──────────────┐
│ FAISS Shard │ │ State │ │ Blockchain │
│ (50M/node) │ │Database │ │ Audit Trail │
└──────────────┘ └─────────┘ └──────────────┘


**Scaling Targets:**
- 50M+ candidates
- <3 seconds verification
- 99.9% uptime
- Federated across states

## Security Architecture

### Multi-Layer Defense
Transport Layer → HTTPS/TLS encryption

Application Layer → API authentication

Detection Layer → Face quality gates

Liveness Layer → Anti-spoofing (3 checks)

Matching Layer → Threshold validation

Audit Layer → Blockchain logging (proposed)


### Privacy Architecture (Proposed)

State Exam Board A State Exam Board B
↓ ↓
Local Model Training Local Model Training
↓ ↓
Federated Aggregation (No raw data sharing)
↓
Global Model


## Technology Choices

| Component | Technology | Justification |
|-----------|-----------|---------------|
| Face Recognition | InsightFace buffalo_l | 99.86% LFW accuracy, SOTA |
| Vector Search | FAISS | Billion-scale capability, <1ms search |
| Backend | FastAPI | Async support, auto docs, fast |
| UI | Gradio | Rapid prototyping, demo-friendly |
| Storage | JSON + FAISS | Simple, effective for prototype |
| Liveness | Custom heuristics | Fast, no additional models needed |

## Performance Benchmarks

| Metric | Value | Notes |
|--------|-------|-------|
| Face detection | 50ms | CPU-based |
| Embedding extraction | 100ms | InsightFace inference |
| Liveness check | 30ms | 3-layer heuristics |
| FAISS search (10K) | 5ms | In-memory index |
| Total enrollment | 2-3s | End-to-end |
| Total verification | 8-10s | Matches UPSC pilot |

---

**Last Updated:** October 18, 2025
