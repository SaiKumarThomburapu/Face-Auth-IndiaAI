# Technical Architecture

## System Overview

TrustChain-Face is built on a **microservices architecture** with clear separation of concerns, enabling independent scaling, testing, and deployment of each component.

## Architecture Layers

┌─────────────────────────────────────────────────────────────┐
│ PRESENTATION LAYER │
│ ┌──────────────┐ ┌──────────────┐ ┌──────────────┐ │
│ │ Web UI │ │ Mobile App │ │ Admin Panel │ │
│ │ (Gradio) │ │ (Flutter) │ │ (React) │ │
│ └──────┬───────┘ └──────┬───────┘ └──────┬───────┘ │
└─────────┼──────────────────┼──────────────────┼─────────────┘
│ │
│ └──────────────────
─
────────────────┘ │ ┌────────────
───────────────▼───────────────────────────────┐ │
API GATEWAY LAYER │ │ Fast
PI (REST) + WebSocket (Real-time) │ │
│ │ ┌─────────
──────────────────────────────────────────┐ │ │ │ Authenti
ation & Authorization (JWT) │ │ │ │ Rate Lim
ting (per user/IP) │ │ │ │ Request
alidation (Pydantic) │ │ │ │ Response
Caching (Redis) │ │ │ │ Logging
Monitoring (Prometheus) │ │ │ └─────────
──────────────────────────────────────────┘ │ └────────────
─
─────────────┬─────────────────────────────
─┘ │ ┌
───────────────────┼────────────────────┐
│ │ │ ▼
▼ ▼ ┌───────────────┐
┌──────────────────┐ ┌────────────────┐ │ Face │
│ Enrollment │ │ Deduplication │ │ Detection │
│ Service │ │ Service │ │ Service │
│ │ │ │ │ │
Add faces │ │ - FAISS index │ │ - InsightFace │ │
Update meta │ │ - 1:N search │ │ - Quality │ │
Delete faces │ │ - Clustering │ │ - Landmarks │
- Export data │ │ - Analytics │ └
──────┬───────┘ └────────┬─────────┘ └───
─
──┬───────┘ │ │
│ └───────────────────┼─────────────────────┘
│ ┌──────────────────────────▼─────────
────────────────────┐ │ SECURITY & QUALITY L
YER │ │
│ │ ┌──────────────┐ ┌─────────
────┐ ┌──────────────┐ │ │ │ Liveness │ │ Quality
│ │ Anti- │ │ │ │ Detection │ │ Assessment
│ │ Spoofing │ │ │ │ │ │ │
│ │ │ │ │ - Blur │ │ - Size check │
│ - Morphing │ │ │ │ - Color │ │ - Brightness
│ │ - Texture │ │ │ │ - Moiré │ │ - Contrast

│ - Depth │ │ │ └──────────────┘ └──────────────┘
└──────────────┘ │ └─────────────────────────┬─────────────
──────────────────┘ │ ┌─────────────
───────────▼────────────────────────────────┐ │
DATA LAYER │ │
│ │ ┌────
─────────┐ ┌──────────────┐ ┌──────────────┐ │ │ │ Fa
e DB │ │ FAISS Index │ │ Blockchain │ │ │ │ (JSON
SQL) │ │ (Memory) │ │ (Fabric) │ │ │ │
│ │ │ │ │ │ │ │ - Embedding
│ │ - Normalized │ │ - Audit logs │ │ │ │ - Metada


