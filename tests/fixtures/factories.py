"""Test data factories for unit and integration tests."""
from __future__ import annotations

from app.services.resume_parser import (
    ResumeData, ContactInfo, Experience, Education, Project
)
from app.services.jd_extractor import (
    JobDescriptionData, ExperienceRequirement, SalaryRange
)


class ResumeDataFactory:
    """Factory for building ResumeData test instances."""

    @staticmethod
    def build(**kwargs) -> ResumeData:
        defaults = dict(
            contact=ContactInfo(
                name="Jane Developer",
                email="jane@example.com",
                phone="+1-555-0100",
                linkedin="linkedin.com/in/janedeveloper",
                github="github.com/janedeveloper",
                location="San Francisco, CA",
            ),
            summary="Software engineer with 5 years experience building scalable APIs.",
            skills=["Python", "FastAPI", "PostgreSQL", "Docker", "Git"],
            experience=[
                Experience(
                    title="Backend Engineer",
                    company="TechCorp",
                    start_date="2021-01",
                    end_date="present",
                    bullets=[
                        "Built REST APIs serving 10M+ requests/day",
                        "Led team of 4 engineers",
                        "Reduced latency by 40% via Redis caching",
                    ],
                )
            ],
            education=[
                Education(
                    degree="B.S. Computer Science",
                    school="State University",
                    year=2019,
                    gpa="3.7",
                )
            ],
            projects=[
                Project(
                    name="API Gateway",
                    description="High-performance API gateway built with FastAPI",
                    tech_stack=["Python", "FastAPI", "Redis"],
                )
            ],
            certifications=["AWS Solutions Architect"],
            total_years_experience=5.0,
            all_text_tokens=[
                "python", "fastapi", "postgresql", "docker", "api",
                "backend", "microservices", "redis", "git",
            ],
        )
        defaults.update(kwargs)
        return ResumeData(**defaults)

    @staticmethod
    def build_perfect_match_for(role: str) -> ResumeData:
        role_overrides = {
            "backend_developer": dict(
                skills=["Python", "FastAPI", "PostgreSQL", "Docker", "Redis", "Kubernetes"],
                total_years_experience=5.0,
                all_text_tokens=[
                    "python", "fastapi", "postgresql", "docker", "redis",
                    "kubernetes", "microservices", "api", "backend", "ci/cd",
                ],
            ),
            "data_scientist": dict(
                skills=["Python", "TensorFlow", "PyTorch", "SQL", "Pandas", "Scikit-learn"],
                total_years_experience=4.0,
                all_text_tokens=[
                    "python", "tensorflow", "pytorch", "sql", "pandas",
                    "machine learning", "data science", "statistics", "jupyter",
                ],
            ),
            "devops_engineer": dict(
                skills=["Kubernetes", "Docker", "Terraform", "AWS", "CI/CD", "Prometheus"],
                total_years_experience=6.0,
                all_text_tokens=[
                    "kubernetes", "docker", "terraform", "aws", "ci/cd",
                    "prometheus", "grafana", "linux", "bash", "gitops",
                ],
            ),
        }
        return ResumeDataFactory.build(**role_overrides.get(role, {}))

    @staticmethod
    def build_empty() -> ResumeData:
        return ResumeData(
            contact=ContactInfo(),
            skills=[],
            experience=[],
            education=[],
            projects=[],
            certifications=[],
            total_years_experience=0.0,
            all_text_tokens=[],
        )


class JobDescriptionFactory:
    """Factory for building JobDescriptionData test instances."""

    @staticmethod
    def build(**kwargs) -> JobDescriptionData:
        defaults = dict(
            title="Backend Engineer",
            company="Acme Corp",
            location="Remote",
            required_skills=["Python", "FastAPI", "PostgreSQL"],
            preferred_skills=["Docker", "Redis"],
            responsibilities=[
                "Design and implement REST APIs",
                "Maintain database schemas",
                "Participate in code reviews",
            ],
            experience_required=ExperienceRequirement(min_years=3, max_years=7),
            education_required="Bachelor's in CS or equivalent",
            ats_keywords=[
                "python", "fastapi", "postgresql", "api", "backend",
                "microservices", "docker", "agile",
            ],
            salary_range=SalaryRange(min=120_000, max=160_000, currency="USD"),
            inferred_role_type="backend_developer",
        )
        defaults.update(kwargs)
        return JobDescriptionData(**defaults)

    @staticmethod
    def build_for_role(role: str) -> JobDescriptionData:
        role_overrides = {
            "backend_developer": dict(
                title="Senior Backend Engineer",
                required_skills=["Python", "FastAPI", "PostgreSQL", "Docker", "Redis"],
                ats_keywords=[
                    "python", "backend", "api", "microservices",
                    "docker", "postgresql", "redis", "ci/cd",
                ],
                inferred_role_type="backend_developer",
            ),
            "data_scientist": dict(
                title="Data Scientist",
                required_skills=["Python", "TensorFlow", "SQL", "Statistics", "Machine Learning"],
                ats_keywords=[
                    "python", "machine learning", "tensorflow",
                    "data science", "statistics", "sql", "pandas",
                ],
                inferred_role_type="data_scientist",
            ),
            "devops_engineer": dict(
                title="DevOps Engineer",
                required_skills=["Kubernetes", "Docker", "Terraform", "AWS", "CI/CD"],
                ats_keywords=[
                    "kubernetes", "docker", "terraform", "aws",
                    "ci/cd", "linux", "monitoring", "gitops",
                ],
                inferred_role_type="devops_engineer",
            ),
        }
        return JobDescriptionFactory.build(**role_overrides.get(role, {}))
