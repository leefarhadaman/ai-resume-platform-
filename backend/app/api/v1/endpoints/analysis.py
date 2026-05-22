"""Analysis endpoints: run scoring, retrieve results."""
from __future__ import annotations

import uuid

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import select

from app.api.deps import CurrentUser, DBSession
from app.models.analysis import Analysis
from app.models.resume import Resume
from app.models.job import JobDescription
from app.worker import run_analysis_task

router = APIRouter()


class RunAnalysisRequest(BaseModel):
    resume_id: uuid.UUID
    job_id: uuid.UUID


@router.post("/run", status_code=status.HTTP_202_ACCEPTED)
async def run_analysis(
    body: RunAnalysisRequest,
    current_user: CurrentUser,
    db: DBSession,
) -> dict:
    """Start a full resume-vs-job compatibility analysis."""
    # Verify resume ownership
    resume_result = await db.execute(
        select(Resume).where(
            Resume.id == body.resume_id,
            Resume.user_id == current_user.id,
        )
    )
    if not resume_result.scalar_one_or_none():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Resume not found.")

    # Verify job ownership
    job_result = await db.execute(
        select(JobDescription).where(
            JobDescription.id == body.job_id,
            JobDescription.user_id == current_user.id,
        )
    )
    if not job_result.scalar_one_or_none():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found.")

    analysis = Analysis(
        resume_id=body.resume_id,
        job_id=body.job_id,
        status="pending",
    )
    db.add(analysis)
    await db.flush()

    task = run_analysis_task.delay(
        str(analysis.id),
        str(body.resume_id),
        str(body.job_id),
    )

    return {
        "analysis_id": str(analysis.id),
        "task_id": task.id,
        "status": "processing",
    }


@router.get("/{analysis_id}")
async def get_analysis(
    analysis_id: uuid.UUID,
    current_user: CurrentUser,
    db: DBSession,
) -> dict:
    """Get full analysis results."""
    result = await db.execute(
        select(Analysis).where(Analysis.id == analysis_id)
    )
    analysis = result.scalar_one_or_none()
    if not analysis:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Analysis not found.")

    # Verify ownership via resume
    resume_result = await db.execute(
        select(Resume).where(
            Resume.id == analysis.resume_id,
            Resume.user_id == current_user.id,
        )
    )
    if not resume_result.scalar_one_or_none():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Analysis not found.")

    return {
        "id": str(analysis.id),
        "resume_id": str(analysis.resume_id),
        "job_id": str(analysis.job_id),
        "status": analysis.status,
        "created_at": analysis.created_at.isoformat(),
        "score": analysis.score_data,
        "recommendations": analysis.recommendations,
    }
