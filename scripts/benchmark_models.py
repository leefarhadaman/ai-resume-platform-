#!/usr/bin/env python3
"""
Benchmark Ollama models for resume parsing accuracy and speed.
Run: python scripts/benchmark_models.py

Compares llama3, mistral, and phi3 on extraction quality and latency.
"""
import asyncio
import time
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

import httpx

OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")

SAMPLE_RESUME_TEXT = """
John Smith
john.smith@email.com | +1-555-0123 | linkedin.com/in/johnsmith

SUMMARY
Software engineer with 5 years of experience in Python and cloud infrastructure.

SKILLS
Python, FastAPI, PostgreSQL, Docker, Kubernetes, AWS, Redis, CI/CD

EXPERIENCE
Senior Software Engineer — TechCorp (2021 - Present)
• Built REST APIs serving 10M+ requests/day
• Reduced latency by 40% via caching

Software Engineer — StartupABC (2019 - 2021)
• Developed microservices architecture
• Implemented OAuth2 authentication

EDUCATION
B.S. Computer Science — MIT, 2019
"""

EXTRACTION_PROMPT = f"""Extract structured information from this resume and return valid JSON.

Resume:
{SAMPLE_RESUME_TEXT}

Return JSON with: contact, summary, skills, experience, education."""

MODELS_TO_TEST = ["llama3", "mistral", "phi3"]


async def benchmark_model(model: str) -> dict:
    print(f"\nTesting {model}...")
    start = time.perf_counter()

    try:
        async with httpx.AsyncClient(timeout=120) as client:
            response = await client.post(
                f"{OLLAMA_BASE_URL}/api/generate",
                json={
                    "model": model,
                    "prompt": EXTRACTION_PROMPT,
                    "stream": False,
                    "format": "json",
                },
            )
            response.raise_for_status()
            data = response.json()
            elapsed = time.perf_counter() - start
            output = data.get("response", "")

            # Check quality: does it contain expected fields?
            quality_checks = {
                "has_contact": "contact" in output.lower() or "email" in output.lower(),
                "has_skills": "skills" in output.lower(),
                "has_experience": "experience" in output.lower(),
                "has_education": "education" in output.lower(),
                "is_valid_json": False,
            }
            try:
                import json
                parsed = json.loads(output)
                quality_checks["is_valid_json"] = True
            except Exception:
                pass

            quality_score = sum(quality_checks.values()) / len(quality_checks) * 100

            return {
                "model": model,
                "latency_seconds": round(elapsed, 2),
                "quality_score": round(quality_score, 0),
                "quality_checks": quality_checks,
                "output_length": len(output),
                "status": "success",
            }

    except Exception as exc:
        elapsed = time.perf_counter() - start
        return {
            "model": model,
            "latency_seconds": round(elapsed, 2),
            "quality_score": 0,
            "status": f"error: {exc}",
        }


async def main():
    print("=" * 60)
    print("Ollama Model Benchmark — Resume Extraction")
    print("=" * 60)
    print(f"Ollama URL: {OLLAMA_BASE_URL}")

    # Check available models
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.get(f"{OLLAMA_BASE_URL}/api/tags")
            available = {m["name"].split(":")[0] for m in resp.json().get("models", [])}
            print(f"Available models: {', '.join(available)}")
    except Exception:
        print("Warning: Could not fetch available models from Ollama.")
        available = set()

    results = []
    for model in MODELS_TO_TEST:
        if model not in available:
            print(f"  Skipping {model} — not installed (run: ollama pull {model})")
            continue
        result = await benchmark_model(model)
        results.append(result)

    print("\n" + "=" * 60)
    print("RESULTS SUMMARY")
    print("=" * 60)
    print(f"{'Model':<15} {'Latency (s)':<14} {'Quality %':<12} {'Status'}")
    print("-" * 60)
    for r in sorted(results, key=lambda x: x.get("latency_seconds", 999)):
        print(
            f"{r['model']:<15} {r.get('latency_seconds', 'N/A'):<14} "
            f"{r.get('quality_score', 'N/A'):<12} {r['status']}"
        )

    if results:
        best_quality = max(results, key=lambda x: x.get("quality_score", 0))
        fastest = min(results, key=lambda x: x.get("latency_seconds", 999))
        print(f"\nBest quality:  {best_quality['model']} ({best_quality['quality_score']}%)")
        print(f"Fastest:       {fastest['model']} ({fastest['latency_seconds']}s)")


if __name__ == "__main__":
    asyncio.run(main())
