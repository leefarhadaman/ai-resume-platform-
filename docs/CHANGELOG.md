# Changelog

All notable changes to this project will be documented here.
Format based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).

---

## [Unreleased]

### Added
- Initial project scaffolding and full architecture
- Backend: FastAPI app with async SQLAlchemy, Alembic migrations
- Backend: Resume parser service (PDF + DOCX via PyPDF2 + pdfplumber + python-docx)
- Backend: Job description extractor (URL scraping + text, via BeautifulSoup4)
- Backend: 6-dimension ATS scoring engine with role-specific weight profiles
- Backend: AI optimization service (bullet enhancer, keyword injector, cover letter, interview prep)
- Backend: DOCX/PDF export via python-docx + LibreOffice headless
- Backend: Embedding service via Ollama + ChromaDB
- Backend: Celery + Redis async task queue for long-running AI operations
- Backend: JWT authentication (register, login, refresh)
- Backend: Rate limiting, input sanitization, prompt injection prevention
- Frontend: Next.js 14 App Router with TypeScript + Tailwind CSS
- Frontend: Landing page, auth pages (login/register)
- Frontend: Dashboard with resume list
- Frontend: Resume upload with drag-and-drop (react-dropzone)
- Frontend: Resume editor (react-hook-form + field arrays)
- Frontend: Analyze page (JD text/URL input + resume selector)
- Frontend: Analysis results page with Recharts radar + bar charts
- Frontend: Typed API client with auto JWT refresh
- Frontend: Zustand global store + React Query for server state
- Infrastructure: Docker Compose (dev + prod)
- Infrastructure: Nginx reverse proxy with SSL, rate limiting, security headers
- Infrastructure: GitHub Actions CI pipeline (lint, type-check, test, docker build)
- Infrastructure: GitHub Actions CD pipeline (build, push, SSH deploy)
- Scripts: seed_dev_data.py, benchmark_models.py, migrate_prod.sh
- Tests: Unit tests for scorer and text processing utilities
- Tests: E2E Playwright tests for auth, upload, analysis, and editor flows
- Tests: Test factories and mock Ollama client
- Docs: Architecture, API Reference, Deployment, Contributing guides

---

## [1.0.0] — Upcoming

Full v1.0 release with all core platform features production-ready.

---

*Add entries under [Unreleased] as you build. When releasing, move [Unreleased] to a version section.*
