# 📡 API Reference

Base URL: `http://localhost:8000/api/v1`

Interactive docs: `http://localhost:8000/docs` (Swagger UI, dev mode only)

All endpoints except `/auth/*` require:
```
Authorization: Bearer <access_token>
```

---

## Auth

### POST /auth/register
```json
{ "email": "user@example.com", "password": "SecurePass123!" }
```
Response `201`: `{ "id", "email", "access_token", "refresh_token" }`

### POST /auth/login
```json
{ "email": "user@example.com", "password": "SecurePass123!" }
```
Response `200`: `{ "access_token", "refresh_token", "token_type" }`

### POST /auth/refresh
```json
{ "refresh_token": "..." }
```
Response `200`: `{ "access_token", "refresh_token", "token_type" }`

---

## Resume

### POST /resume/upload
`multipart/form-data` — `file` (PDF/DOCX, max 10MB), `name` (optional)

Response `202`: `{ "resume_id", "task_id", "status": "processing" }`

### GET /resume/{resume_id}
Response `200`: `{ "id", "name", "status", "created_at", "data": ResumeData }`

### PUT /resume/{resume_id}
```json
{ "data": { /* full ResumeData */ } }
```

### DELETE /resume/{resume_id}
Response `204`

### GET /resume/{resume_id}/versions
Response `200`: `[{ "id", "version_num", "score_at_version", "created_at" }]`

---

## Jobs

### POST /jobs/extract
```json
{ "source_type": "url", "url": "https://linkedin.com/jobs/..." }
// or
{ "source_type": "text", "text": "We are looking for..." }
```
Response `202`: `{ "job_id", "task_id", "status": "processing" }`

### GET /jobs/{job_id}
Response `200`: `{ "id", "title", "company", "status", "data": JobDescriptionData }`

### GET /jobs/
Response `200`: `[{ "id", "title", "company", "status", "created_at" }]`

---

## Analysis

### POST /analysis/run
```json
{ "resume_id": "uuid", "job_id": "uuid" }
```
Response `202`: `{ "analysis_id", "task_id", "status": "processing" }`

### GET /analysis/{analysis_id}
Response `200`:
```json
{
  "id": "uuid",
  "resume_id": "uuid",
  "job_id": "uuid",
  "status": "completed",
  "score": {
    "overall": 72,
    "grade": "C",
    "ats_verdict": "...",
    "dimensions": {
      "keyword_coverage": { "score": 68, "weight": 0.25, "matched_keywords": [], "missing_keywords": [] },
      "skill_alignment":  { "score": 75, "weight": 0.25, "matched_skills": [], "missing_skills": [] },
      "experience_fit":   { "score": 85, "weight": 0.20, "details": "..." },
      "project_relevance":{ "score": 60, "weight": 0.15, "details": "..." },
      "education_match":  { "score": 80, "weight": 0.10, "details": "..." },
      "formatting_score": { "score": 90, "weight": 0.05, "issues": [] }
    }
  },
  "recommendations": [
    { "priority": "high", "category": "missing_skill", "title": "...", "description": "...", "action": "..." }
  ]
}
```

---

## Optimize

### POST /optimize/enhance-bullets
```json
{ "resume_id": "uuid", "experience_index": 0, "bullet_index": 2, "target_job_id": "uuid" }
```
Response `200`: `{ "original", "enhanced", "explanation" }`

### POST /optimize/inject-keywords
```json
{ "resume_id": "uuid", "job_id": "uuid", "keywords": ["microservices", "agile"] }
```

### POST /optimize/generate-cover-letter
```json
{ "resume_id": "uuid", "job_id": "uuid", "tone": "professional" }
```
Response `200`: `{ "cover_letter", "word_count" }`

### POST /optimize/interview-questions
```json
{ "job_id": "uuid", "question_types": ["technical", "behavioral"], "count": 10 }
```
Response `200`: `[{ "question", "type", "tip" }]`

### POST /optimize/analyze-github
```json
{ "github_username": "johndoe", "resume_id": "uuid" }
```
Response `200`: `{ "extracted_skills", "highlights", "suggested_resume_additions" }`

---

## Export

### POST /export/{resume_id}
```json
{ "format": "docx", "template": "clean_ats" }
```
Response `200`: File download (DOCX or PDF)

Templates: `clean_ats` | `modern_ats` | `executive` | `technical`

---

## Error Format

```json
{
  "detail": "Human-readable error message"
}
```

HTTP status codes: `400` `401` `403` `404` `413` `422` `429` `500` `503`
