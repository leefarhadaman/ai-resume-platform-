"""Mock implementations for unit tests — no Ollama or external services required."""
from __future__ import annotations

import hashlib
import json
import random


class MockOllamaClient:
    """Deterministic mock for OllamaClient.

    Returns pre-defined responses based on prompt content.
    Embeddings are deterministic (seeded by input text hash).
    """

    def generate(self, prompt: str, task: str = "reason", **kwargs) -> str:
        """Return a canned response based on prompt keywords."""
        prompt_lower = prompt.lower()

        if "extract" in prompt_lower and "resume" in prompt_lower:
            return self._resume_extraction_response()
        elif "extract" in prompt_lower and ("job" in prompt_lower or "description" in prompt_lower):
            return self._jd_extraction_response()
        elif "improve" in prompt_lower or "bullet" in prompt_lower:
            return "Reduced API p95 latency by 40% by implementing Redis caching, improving throughput from 500 to 850 req/s"
        elif "cover letter" in prompt_lower:
            return "Dear Hiring Manager,\n\nI am excited to apply for this position..."
        elif "interview" in prompt_lower:
            return json.dumps([
                {"question": "Describe your experience with REST APIs.", "type": "technical", "tip": "Mention specific frameworks."},
                {"question": "Tell me about a challenging project.", "type": "behavioral", "tip": "Use the STAR method."},
            ])
        elif "github" in prompt_lower:
            return json.dumps({
                "extracted_skills": ["Python", "FastAPI", "Docker"],
                "highlights": ["Active open source contributor"],
                "suggested_resume_additions": ["Add GitHub profile link"],
            })
        else:
            return "Mock LLM response for testing."

    async def generate(self, prompt: str, task: str = "reason", **kwargs) -> str:  # type: ignore[override]
        """Async version — same logic."""
        return self.generate.__wrapped__(self, prompt, task, **kwargs)  # type: ignore

    def embed(self, text: str) -> list[float]:
        """Return deterministic fake embeddings seeded by text hash."""
        seed = int(hashlib.md5(text.encode()).hexdigest()[:8], 16)
        rng = random.Random(seed)
        return [rng.uniform(-1.0, 1.0) for _ in range(768)]

    async def embed(self, text: str) -> list[float]:  # type: ignore[override]
        return self.embed.__wrapped__(self, text)  # type: ignore

    async def verify_models(self) -> None:
        pass

    def _resume_extraction_response(self) -> str:
        return json.dumps({
            "contact": {
                "name": "Jane Developer",
                "email": "jane@test.com",
                "phone": "+1-555-0100",
                "linkedin": "",
                "github": "",
                "location": "San Francisco, CA",
            },
            "summary": "Software engineer with 5 years experience.",
            "skills": ["Python", "FastAPI", "PostgreSQL", "Docker"],
            "experience": [
                {
                    "title": "Backend Engineer",
                    "company": "TechCorp",
                    "start_date": "2021-01",
                    "end_date": "present",
                    "bullets": ["Built REST APIs", "Led team of 4"],
                }
            ],
            "education": [
                {"degree": "B.S. Computer Science", "school": "Test University", "year": 2019, "gpa": "3.7"}
            ],
            "projects": [],
            "certifications": [],
        })

    def _jd_extraction_response(self) -> str:
        return json.dumps({
            "title": "Backend Engineer",
            "company": "Acme Corp",
            "location": "Remote",
            "required_skills": ["Python", "FastAPI", "PostgreSQL"],
            "preferred_skills": ["Docker"],
            "responsibilities": ["Build REST APIs", "Maintain databases"],
            "experience_required": {"min_years": 3, "max_years": 7},
            "education_required": "Bachelor's in CS",
            "ats_keywords": ["python", "fastapi", "postgresql", "api", "backend"],
            "salary_range": {"min": 120000, "max": 160000, "currency": "USD"},
        })
