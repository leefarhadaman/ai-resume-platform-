# 🧪 Testing Guide

This directory contains all tests for the AI Resume Intelligence Platform.

## Structure

```
tests/
├── unit/                    # Fast isolated tests (no external deps)
├── integration/             # Tests with DB + Redis
├── e2e/                     # Playwright full-flow tests
├── fixtures/
│   ├── resumes/             # Sample PDF/DOCX files (add manually)
│   ├── job_descriptions/    # Sample JD text files
│   ├── factories.py         # Test data factories
│   └── mocks.py             # Mock Ollama client
└── README.md
```

## Running Tests

### Backend unit tests (fast, no services needed)
```bash
cd backend
pytest tests/unit/ -v
```

### Backend with coverage
```bash
pytest --cov=app --cov-report=html --cov-fail-under=80
```

### Integration tests (requires Postgres + Redis)
```bash
docker-compose up postgres redis -d
pytest tests/integration/ -v
```

### Frontend unit tests
```bash
cd frontend
npm run test
```

### E2E tests (requires full stack running)
```bash
docker-compose up -d
cd frontend
npm run test:e2e
```

## Adding Sample Resume Fixtures

Place sample PDF/DOCX files in `tests/fixtures/resumes/`:
- `sample_resume_software_engineer.pdf`
- `sample_resume_data_scientist.pdf`
- `sample_resume_minimal.docx`
- `sample_resume_complex.docx`

These are not committed to the repo. Generate them or use your own.
