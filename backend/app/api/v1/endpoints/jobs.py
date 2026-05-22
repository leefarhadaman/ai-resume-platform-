"""Job description endpoints: extract from URL or text, retrieve."""
from __future__ import annotations

import uuid

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import select

from app.api.deps import CurrentUser, DBSession
from app.models.job import JobDescription
from app.utils.validators import validate_url, sanitize_llm_input
from app.worker import extract_jd_task

router = APIRouter()


class JDExtractRequest(BaseModel):
    source_type: str  # "url" | "text"
    url: str | None = None
    text: str | None = None


@router.post("/extract", status_code=status.HTTP_202_ACCEPTED)
async def extract_job_description(
    body: JDExtractRequest,
    current_user: CurrentUser,
    db: DBSession,
) -> dict:
    """Extract structured data from a job description URL or text."""
    if body.source_type == "url":
        if not body.url or not validate_url(body.url):
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="A valid URL is required for source_type='url'.",
            )
        source = body.url
    elif body.source_type == "text":
        if not body.text or len(body.text.strip()) < 50:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Job description text must be at least 50 characters.",
            )
        source = sanitize_llm_input(body.text)
    else:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="source_type must be 'url' or 'text'.",
        )

    job = JobDescription(
        user_id=current_user.id,
        source_url=body.url,
        raw_text=body.text,
        status="pending",
    )
    db.add(job)
    await db.flush()

    task = extract_jd_task.delay(str(job.id), body.source_type, source)

    return {
        "job_id": str(job.id),
        "task_id": task.id,
        "status": "processing",
    }


@router.get("/{job_id}")
async def get_job_description(
    job_id: uuid.UUID,
    current_user: CurrentUser,
    db: DBSession,
) -> dict:
    """Get extracted job description data."""
    result = await db.execute(
        select(JobDescription).where(
            JobDescription.id == job_id,
            JobDescription.user_id == current_user.id,
        )
    )
    job = result.scalar_one_or_none()
    if not job:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found.")

    return {
        "id": str(job.id),
        "status": job.status,
        "title": job.title,
        "company": job.company,
        "created_at": job.created_at.isoformat(),
        "data": job.parsed_data,
    }


@router.get("/")
async def list_jobs(
    current_user: CurrentUser,
    db: DBSession,
) -> list[dict]:
    """List all job descriptions for the current user."""
    result = await db.execute(
        select(JobDescription)
        .where(JobDescription.user_id == current_user.id)
        .order_by(JobDescription.created_at.desc())
    )
    jobs = result.scalars().all()
    return [
        {
            "id": str(j.id),
            "title": j.title,
            "company": j.company,
            "status": j.status,
            "created_at": j.created_at.isoformat(),
        }
        for j in jobs
    ]
