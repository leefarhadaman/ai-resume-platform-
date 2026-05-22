# 🏗️ Architecture Guide

## Overview

This document describes the system architecture, data flows, AI pipelines, and key design decisions of the AI Resume Intelligence Platform.

---

## System Components

### 1. Frontend (Next.js 14)

Uses the **App Router** pattern with React Server Components for fast initial loads and client-side interactivity where needed.

**Key pages:**
- `/` — Landing page
- `/dashboard` — Resume list, recent analyses
- `/resume/new` — Upload & create resume
- `/resume/[id]` — Resume editor with live preview
- `/analyze` — Job matching & score dashboard
- `/analyze/[id]` — Analysis results with charts

**State management:**
- Zustand for global app state (user, active resume, analysis results)
- React Query for server state caching and background refetching
- Local `useState` for component-level UI state

---

### 2. Backend (FastAPI)

Organized into **domain services**, each responsible for a single concern:

```
app/
├── api/v1/endpoints/     # HTTP route handlers (thin controllers)
├── services/             # Business logic (thick services)
├── models/               # SQLAlchemy ORM models
└── core/                 # Config, DB, security utils
```

**Design principles:**
- Route handlers are thin — validate input, delegate to services
- Services contain all business logic and are independently testable
- Async-first: all I/O uses `async/await`
- Dependency injection via FastAPI's `Depends()`

---

### 3. AI Orchestration Layer

#### Ollama Client (`services/ollama_client.py`)

Wraps the Ollama HTTP API with:
- Retry logic with exponential backoff (tenacity)
- Model availability checking on startup
- Structured JSON output mode for extraction tasks
- Task-based model routing (fast vs. smart)

#### Multi-Model Router

| Task | Model | Reason |
|------|-------|--------|
| Resume section extraction | `mistral` (fast) | Structured extraction |
| JD requirement parsing | `mistral` (fast) | Classification task |
| Scoring explanation | `llama3` (smart) | Nuanced reasoning |
| Bullet point rewriting | `llama3` (smart) | Creative generation |
| Code/GitHub analysis | `codellama` | Domain-specific |

#### Embedding Pipeline (`services/embedder.py`)

Uses `nomic-embed-text` via Ollama to:
1. Embed resume sections → stored in ChromaDB
2. Embed JD requirements → stored in ChromaDB
3. Compute cosine similarity for semantic skill matching
4. Enable RAG: retrieve relevant resume context for generation tasks

---

### 4. Resume Parser Service

```
PDF/DOCX
    ↓
Text Extraction (PyPDF2 / pdfplumber / python-docx)
    ↓
Section Segmentation (regex + LLM hybrid)
    ↓
Structured Extraction (Ollama JSON mode)
    ↓
ResumeData { contact, summary, skills, experience, education, projects, certifications }
    ↓
Vector Embedding → ChromaDB
    ↓
Store metadata → PostgreSQL
```

---

### 5. Job Description Extractor

```
URL / Text
    ↓
[If URL] → HTTP fetch → BeautifulSoup4 parsing → noise removal
    ↓
LLM extraction (JSON mode) → JobDescriptionData
    ↓
Vector Embedding → ChromaDB
    ↓
Store → PostgreSQL
```

---

### 6. Scoring Engine

6-dimension weighted composite score:

| Dimension | Weight | Method |
|-----------|--------|--------|
| Keyword Coverage | 25% | Jaccard similarity on ATS keywords |
| Skill Alignment | 25% | Exact match + semantic similarity |
| Experience Fit | 20% | Years vs. required range |
| Project Relevance | 15% | Tech stack overlap with JD skills |
| Education Match | 10% | Degree keyword matching |
| Formatting Score | 5% | Required section presence check |

Role-specific weight overrides applied for data_scientist, devops_engineer, etc.

---

### 7. Database Schema

```sql
users            (id, email, password_hash, is_active, created_at, updated_at)
resumes          (id, user_id, name, status, raw_file_path, parsed_data, created_at, updated_at)
resume_versions  (id, resume_id, version_num, parsed_data, score_at_version, created_at)
job_descriptions (id, user_id, title, company, source_url, raw_text, parsed_data, status, created_at)
analyses         (id, resume_id, job_id, score_data, recommendations, status, created_at)
```

---

### 8. Async Task Queue (Celery + Redis)

| Task | Trigger | Est. Duration |
|------|---------|--------------|
| `parse_resume` | File upload | 5–30s |
| `extract_jd` | URL/text submission | 10–60s |
| `run_analysis` | User initiates match | 30–120s |

Tasks tracked in Redis; frontend polls `/api/v1/tasks/{task_id}` for completion.

---

## Data Flow: Full Analysis

```
1. User uploads resume PDF
   → POST /api/v1/resume/upload
   → Celery: parse_resume_task → ResumeData → PostgreSQL + ChromaDB

2. User submits job description
   → POST /api/v1/jobs/extract
   → Celery: extract_jd_task → JobDescriptionData → PostgreSQL + ChromaDB

3. User triggers match
   → POST /api/v1/analysis/run
   → Celery: run_analysis_task
      ├── Load ResumeData + JobDescriptionData from DB
      ├── calculate_ats_score() → ATSScoreResult
      ├── Build recommendations
      └── Store Analysis in PostgreSQL

4. Frontend polls → GET /api/v1/analysis/{id}
5. Display score dashboard + recommendations
```

---

## Security

- JWT auth: 30-min access tokens + 7-day refresh tokens
- File upload: MIME type + size validation
- Input sanitization: prompt injection prevention on all LLM inputs
- Rate limiting: per-user and per-IP via slowapi
- Data isolation: all queries filtered by `user_id`
- Passwords: bcrypt hashed
- CORS: configured for allowed origins only

---

## Scalability

1. **Horizontal scaling**: stateless backend → multiple instances behind Nginx
2. **Task queue scaling**: multiple Celery worker containers
3. **DB pooling**: PgBouncer for PostgreSQL connection management
4. **Caching**: Redis for JD parsing results (same URL → cache hit)
5. **CDN**: static assets via S3 + CloudFront

---

## RAG Pipeline (v2.0 Roadmap)

1. Chunk resume sections into semantic units
2. Store chunks in ChromaDB with metadata
3. At analysis time, retrieve top-K relevant chunks per JD requirement
4. Feed retrieved chunks + JD requirement into LLM for targeted gap analysis
5. Enables analysis of long resumes exceeding LLM context windows
