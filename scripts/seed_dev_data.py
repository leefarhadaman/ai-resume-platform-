#!/usr/bin/env python3
"""
Seed development database with sample users, resumes, and job descriptions.
Run: python scripts/seed_dev_data.py
"""
import asyncio
import sys
import os

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import AsyncSessionLocal, engine, Base
from app.core.security import hash_password
from app.models.user import User
from app.models.resume import Resume
from app.models.job import JobDescription


SAMPLE_USERS = [
    {"email": "demo@example.com", "password": "DemoPass123!"},
    {"email": "e2e@example.com", "password": "TestPass123!"},
]

SAMPLE_RESUME_DATA = {
    "contact": {
        "name": "Alex Chen",
        "email": "alex@example.com",
        "phone": "+1-555-0199",
        "linkedin": "linkedin.com/in/alexchen",
        "github": "github.com/alexchen",
        "location": "San Francisco, CA",
    },
    "summary": (
        "Senior Backend Engineer with 6 years of experience building scalable "
        "distributed systems. Passionate about clean architecture and developer tooling."
    ),
    "skills": [
        "Python", "FastAPI", "PostgreSQL", "Redis", "Docker",
        "Kubernetes", "AWS", "CI/CD", "REST APIs", "Microservices",
    ],
    "experience": [
        {
            "title": "Senior Backend Engineer",
            "company": "TechCorp Inc.",
            "start_date": "2021-03",
            "end_date": "present",
            "bullets": [
                "Led migration of monolithic application to microservices, reducing deployment time by 60%",
                "Designed and implemented REST APIs serving 15M+ requests/day with 99.9% uptime",
                "Mentored 3 junior engineers and conducted weekly code reviews",
                "Reduced database query latency by 45% through indexing and query optimization",
            ],
        },
        {
            "title": "Backend Engineer",
            "company": "StartupXYZ",
            "start_date": "2019-06",
            "end_date": "2021-02",
            "bullets": [
                "Built real-time notification system using WebSockets and Redis pub/sub",
                "Implemented OAuth2 authentication with JWT tokens",
                "Wrote comprehensive test suite achieving 85% code coverage",
            ],
        },
    ],
    "education": [
        {
            "degree": "B.S. Computer Science",
            "school": "University of California, Berkeley",
            "year": 2019,
            "gpa": "3.8",
        }
    ],
    "projects": [
        {
            "name": "OpenAPI Gateway",
            "description": "Open-source API gateway with rate limiting, auth, and analytics",
            "tech_stack": ["Python", "FastAPI", "Redis", "PostgreSQL"],
        }
    ],
    "certifications": ["AWS Solutions Architect Associate"],
    "total_years_experience": 6.0,
    "all_text_tokens": [
        "python", "fastapi", "postgresql", "redis", "docker", "kubernetes",
        "aws", "microservices", "api", "backend", "ci/cd", "rest",
    ],
}

SAMPLE_JD_DATA = {
    "title": "Senior Backend Engineer",
    "company": "Acme Corp",
    "location": "Remote",
    "required_skills": ["Python", "FastAPI", "PostgreSQL", "Docker", "Redis"],
    "preferred_skills": ["Kubernetes", "AWS", "Celery"],
    "responsibilities": [
        "Design and implement scalable REST APIs",
        "Maintain and optimize PostgreSQL databases",
        "Build CI/CD pipelines",
        "Participate in architecture reviews",
    ],
    "experience_required": {"min_years": 4, "max_years": 8},
    "education_required": "Bachelor's in CS or equivalent",
    "ats_keywords": [
        "python", "fastapi", "postgresql", "docker", "redis",
        "microservices", "api", "backend", "ci/cd", "agile",
    ],
    "salary_range": {"min": 140000, "max": 180000, "currency": "USD"},
    "inferred_role_type": "backend_developer",
}


async def seed():
    print("Creating tables...")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with AsyncSessionLocal() as db:
        # Create users
        for user_data in SAMPLE_USERS:
            from sqlalchemy import select
            existing = await db.execute(
                select(User).where(User.email == user_data["email"])
            )
            if existing.scalar_one_or_none():
                print(f"  User {user_data['email']} already exists, skipping.")
                continue

            user = User(
                email=user_data["email"],
                password_hash=hash_password(user_data["password"]),
            )
            db.add(user)
            await db.flush()
            print(f"  Created user: {user.email}")

            # Create sample resume for first user
            if user_data["email"] == "demo@example.com":
                resume = Resume(
                    user_id=user.id,
                    name="Alex Chen — Senior Backend Engineer",
                    status="parsed",
                    parsed_data=SAMPLE_RESUME_DATA,
                )
                db.add(resume)
                await db.flush()
                print(f"  Created resume: {resume.name}")

                # Create sample job description
                job = JobDescription(
                    user_id=user.id,
                    title="Senior Backend Engineer",
                    company="Acme Corp",
                    status="extracted",
                    parsed_data=SAMPLE_JD_DATA,
                )
                db.add(job)
                await db.flush()
                print(f"  Created job: {job.title} @ {job.company}")

        await db.commit()

    print("\nSeed complete!")
    print("  demo@example.com / DemoPass123!")
    print("  e2e@example.com  / TestPass123!")


if __name__ == "__main__":
    asyncio.run(seed())
