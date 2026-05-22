"""Optimization endpoints: bullet enhancer, keyword injector, cover letter, interview prep."""
from __future__ import annotations

import uuid

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import select

from app.api.deps import CurrentUser, DBSession
from app.models.resume import Resume
from app.models.job import JobDescription
from app.services.optimizer import OptimizerService
from app.utils.validators import sanitize_llm_input

router = APIRouter()
optimizer = OptimizerService()


class EnhanceBulletRequest(BaseModel):
    resume_id: uuid.UUID
    experience_index: int
    bullet_index: int
    target_job_id: uuid.UUID | None = None


class InjectKeywordsRequest(BaseModel):
    resume_id: uuid.UUID
    job_id: uuid.UUID
    keywords: list[str]


class CoverLetterRequest(BaseModel):
    resume_id: uuid.UUID
    job_id: uuid.UUID
    tone: str = "professional"


class InterviewQuestionsRequest(BaseModel):
    job_id: uuid.UUID
    question_types: list[str] = ["technical", "behavioral", "situational"]
    count: int = 10


class GitHubAnalyzeRequest(BaseModel):
    github_username: str
    resume_id: uuid.UUID


@router.post("/enhance-bullets")
async def enhance_bullet(
    body: EnhanceBulletRequest,
    current_user: CurrentUser,
    db: DBSession,
) -> dict:
    """AI-rewrite a weak bullet point using the STAR/XYZ framework."""
    result = await db.execute(
        select(Resume).where(Resume.id == body.resume_id, Resume.user_id == current_user.id)
    )
    resume = result.scalar_one_or_none()
    if not resume or not resume.parsed_data:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Resume not found.")

    experience = resume.parsed_data.get("experience", [])
    if body.experience_index >= len(experience):
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Invalid experience index.")

    bullets = experience[body.experience_index].get("bullets", [])
    if body.bullet_index >= len(bullets):
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Invalid bullet index.")

    bullet = sanitize_llm_input(bullets[body.bullet_index])
    return await optimizer.enhance_bullet(bullet)


@router.post("/inject-keywords")
async def inject_keywords(
    body: InjectKeywordsRequest,
    current_user: CurrentUser,
    db: DBSession,
) -> dict:
    """Naturally inject missing ATS keywords into resume content."""
    result = await db.execute(
        select(Resume).where(Resume.id == body.resume_id, Resume.user_id == current_user.id)
    )
    resume = result.scalar_one_or_none()
    if not resume or not resume.parsed_data:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Resume not found.")

    summary = resume.parsed_data.get("summary", "")
    updated = await optimizer.inject_keywords(summary, body.keywords)
    return {"updated_summary": updated}


@router.post("/generate-cover-letter")
async def generate_cover_letter(
    body: CoverLetterRequest,
    current_user: CurrentUser,
    db: DBSession,
) -> dict:
    """Generate a tailored cover letter."""
    resume_result = await db.execute(
        select(Resume).where(Resume.id == body.resume_id, Resume.user_id == current_user.id)
    )
    resume = resume_result.scalar_one_or_none()
    if not resume or not resume.parsed_data:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Resume not found.")

    job_result = await db.execute(
        select(JobDescription).where(
            JobDescription.id == body.job_id, JobDescription.user_id == current_user.id
        )
    )
    job = job_result.scalar_one_or_none()
    if not job or not job.parsed_data:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found.")

    return await optimizer.generate_cover_letter(
        resume_summary=resume.parsed_data.get("summary", ""),
        job_title=job.parsed_data.get("title", ""),
        company=job.parsed_data.get("company", ""),
        job_responsibilities=job.parsed_data.get("responsibilities", []),
        tone=body.tone,
    )


@router.post("/interview-questions")
async def interview_questions(
    body: InterviewQuestionsRequest,
    current_user: CurrentUser,
    db: DBSession,
) -> list[dict]:
    """Generate likely interview questions based on the job description."""
    job_result = await db.execute(
        select(JobDescription).where(
            JobDescription.id == body.job_id, JobDescription.user_id == current_user.id
        )
    )
    job = job_result.scalar_one_or_none()
    if not job or not job.parsed_data:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found.")

    return await optimizer.generate_interview_questions(
        job_title=job.parsed_data.get("title", ""),
        required_skills=job.parsed_data.get("required_skills", []),
        responsibilities=job.parsed_data.get("responsibilities", []),
        question_types=body.question_types,
        count=body.count,
    )


@router.post("/analyze-github")
async def analyze_github(
    body: GitHubAnalyzeRequest,
    current_user: CurrentUser,
    db: DBSession,
) -> dict:
    """Analyze a public GitHub profile for relevant technical signals."""
    import httpx

    try:
        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.get(
                f"https://api.github.com/users/{body.github_username}/repos",
                params={"sort": "updated", "per_page": 10},
                headers={"Accept": "application/vnd.github.v3+json"},
            )
            resp.raise_for_status()
            repos = resp.json()
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Could not fetch GitHub profile.",
        )

    repos_summary = "\n".join(
        f"- {r['name']}: {r.get('description', 'No description')} "
        f"[{r.get('language', 'Unknown')}] ⭐{r.get('stargazers_count', 0)}"
        for r in repos
    )

    return await optimizer.analyze_github(body.github_username, repos_summary)
