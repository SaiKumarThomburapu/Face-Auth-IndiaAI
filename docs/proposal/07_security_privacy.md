# Security & Privacy

## Multi-Layer Security Architecture

### Layer 1: Network Security
- TLS 1.3 encryption (all API traffic)
- Rate limiting: 10 req/min per IP
- DDoS protection: Cloudflare/AWS Shield

### Layer 2: Authentication
- JWT tokens (15-min expiry)
- API key validation
- Role-based access control (RBAC)

### Layer 3: Input Validation
- Image format: JPEG/PNG only (max 10 MB)
- Pydantic schema validation
- SQL injection prevention

### Layer 4: Anti-Spoofing
- 3-layer liveness detection (70-85% accuracy baseline)
- Quality gates (size, blur, confidence >0.9)
- Morphing detection (Phase 2)

### Layer 5: Data Protection
- Embeddings encrypted at rest (AES-256)
- No raw images in production database
- Automatic PII redaction

### Layer 6: Audit Trail
- Blockchain logging (Hyperledger Fabric)
- Immutable transaction records
- Tamper-proof verification history

## Privacy Compliance

### Data Protection Act 2023 Compliance
✅ Data minimization (only embeddings stored)
✅ Purpose limitation (exam use only)
✅ Storage limitation (auto-delete after 5 years)
✅ Right to erasure (user deletion API)
✅ Data portability (export API)

### Federated Architecture Benefits
- State data sovereignty maintained
- No centralized biometric storage
- Cross-state matching without data transfer
- Complies with state IT policies

### Security Certifications (Target)
- ISO 27001 (Information Security)
- ISO 27701 (Privacy Management)
- CERT-In empanelment
- STQC certification

## Threat Mitigation

| Threat | Mitigation | Status |
|--------|-----------|--------|
| Photo spoofing | Blur detection | ✅ Active |
| Screen replay | Moiré detection | ✅ Active |
| Morphing | Frequency analysis | 🔄 Phase 2 |
| Deepfakes | Temporal coherence | 🔄 Phase 2 |
| Database breach | Encryption + hashing | ✅ Active |
| Insider threats | RBAC + audit logs | ✅ Active |

**Risk Assessment:** Medium-low (with all layers active)
