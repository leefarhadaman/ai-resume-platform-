# 🧠 AI Resume Intelligence & Job Matching Platform

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.11+-green.svg)
![Next.js](https://img.shields.io/badge/next.js-14+-black.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.111+-teal.svg)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15+-blue.svg)
![Ollama](https://img.shields.io/badge/Ollama-Local%20LLM-orange.svg)
![Docker](https://img.shields.io/badge/Docker-Ready-2496ED.svg)

**An open-source, privacy-first AI career assistant that helps you land your dream job.**

---

## Overview

The **AI Resume Intelligence Platform** is a production-ready, self-hosted solution that uses locally running LLMs (via [Ollama](https://ollama.ai)) to intelligently analyze resumes, match them against job descriptions, and generate actionable optimization reports — all without sending your personal data to third-party APIs.

- **Privacy-first**: All AI inference runs locally via Ollama
- **ATS-aware**: Understands Applicant Tracking System patterns and keyword requirements
- **Actionable insights**: Tells you exactly what to fix and how
- **Full resume lifecycle**: Parse → Analyze → Optimize → Export → Track improvements

---

## Quick Start

### Prerequisites

| Tool | Version |
|------|---------|
| Docker | 24+ |
| Docker Compose | 2.20+ |
| Ollama | Latest |
| Node.js | 20+ |
| Python | 3.11+ |

### 1. Pull Ollama Models

```bash
ollama pull llama3
ollama pull nomic-embed-text
ollama pull mistral
```

### 2. Configure Environment

```bash
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env.local
```

### 3. Start with Docker Compose

```bash
docker compose up --build
```

Services:
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **Swagger Docs**: http://localhost:8000/docs

### 4. Run Migrations & Seed Data

```bash
docker compose exec backend alembic upgrade head
python scripts/seed_dev_data.py
```

### 5. Verify

```bash
curl http://localhost:8000/health
# {"status":"healthy","env":"development","version":"1.0.0"}
```

---

## Local Development (Without Docker)

### Backend

```bash
cd backend
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
cp .env.example .env

docker compose up postgres redis chromadb -d
alembic upgrade head
python scripts/seed_dev_data.py

uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Celery Worker (separate terminal)

```bash
cd backend
celery -A app.worker worker --loglevel=info
```

### Frontend

```bash
cd frontend
npm install
cp .env.example .env.local
npm run dev
```

---

## Project Structure

```
ai-resume-platform/
├── .github/
│   ├── workflows/          # CI (ci.yml) + CD (deploy.yml)
│   └── ISSUE_TEMPLATE/
├── backend/
│   ├── app/
│   │   ├── api/v1/endpoints/   # auth, resume, jobs, analysis, optimize, export
│   │   ├── core/               # config, database, security
│   │   ├── models/             # SQLAlchemy ORM models
│   │   ├── services/           # resume_parser, jd_extractor, scorer, optimizer, embedder, exporter
│   │   ├── utils/              # text_processing, ats_keywords, validators
│   │   ├── worker.py           # Celery app + task definitions
│   │   └── main.py             # FastAPI entry point
│   ├── alembic/                # DB migrations
│   ├── tests/                  # unit + integration tests
│   ├── Dockerfile
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── app/                # Next.js App Router pages
│   │   ├── components/         # ui, resume, analysis, shared
│   │   ├── hooks/              # useTaskPoller, useResume, useAnalysis
│   │   └── lib/                # api.ts, store.ts, utils.ts
│   ├── Dockerfile
│   └── package.json
├── tests/
│   ├── e2e/                    # Playwright tests
│   └── fixtures/               # factories.py, mocks.py, sample JDs
├── docs/                       # ARCHITECTURE, API_REFERENCE, DEPLOYMENT, CONTRIBUTING
├── scripts/                    # seed_dev_data.py, benchmark_models.py, migrate_prod.sh
├── nginx/nginx.conf
├── docker-compose.yml
├── docker-compose.prod.yml
└── README.md
```

---

## Scoring Engine

6-dimension ATS Compatibility Score:

| Dimension | Weight | Description |
|-----------|--------|-------------|
| Keyword Coverage | 25% | ATS keyword match rate vs. JD |
| Skill Alignment | 25% | Technical & soft skill overlap |
| Experience Fit | 20% | Years, seniority, domain relevance |
| Project Relevance | 15% | Portfolio alignment with role |
| Education Match | 10% | Degree, field, certifications |
| Formatting Score | 5% | ATS-parseable structure |

---

## Supported Ollama Models

| Model | Size | Best For |
|-------|------|----------|
| `llama3` | 4.7GB | Primary reasoning, generation |
| `mistral` | 4.1GB | Fast extraction, classification |
| `nomic-embed-text` | 274MB | Semantic embeddings |
| `codellama` | 3.8GB | GitHub/code analysis |

---

## Running Tests

```bash
# Backend unit tests
cd backend && pytest tests/unit/ -v

# With coverage
pytest --cov=app --cov-report=html

# Frontend tests
cd frontend && npm run test

# E2E tests (requires full stack)
cd frontend && npm run test:e2e
```

---

## Documentation

| Document | Description |
|----------|-------------|
| [Architecture](docs/ARCHITECTURE.md) | System design, data flow, AI pipeline |
| [API Reference](docs/API_REFERENCE.md) | Full REST API documentation |
| [Deployment](docs/DEPLOYMENT.md) | Cloud deployment, SSL, scaling |
| [Contributing](docs/CONTRIBUTING.md) | How to contribute |
| [Changelog](docs/CHANGELOG.md) | Version history |

---

## License

MIT License — see [LICENSE](LICENSE) for details.

---

**Built with ❤️ for job seekers everywhere**
