"""Resume endpoints: upload, read, update, delete, versions."""
from __future__ import annotations

import uuid
from pathlib import Path

from fastapi import APIRouter, HTTPException, UploadFile, File, Form, status
from pydantic import BaseModel
from sqlalchemy import select

from app.api.deps import CurrentUser, DBSession
from app.core.config import settings
from app.models.resume import Resume, ResumeVersion
from app.utils.validators import validate_file_extension, validate_file_size
from app.worker import parse_resume_task

router = APIRouter()


class ResumeUpdateRequest(BaseModel):
    data: dict


@router.post("/upload", status_code=status.HTTP_202_ACCEPTED)
async def upload_resume(
    current_user: CurrentUser,
    db: DBSession,
    file: UploadFile = File(...),
    name: str | None = Form(None),
) -> dict:
    """Upload a PDF or DOCX resume and trigger async parsing."""
    if not validate_file_extension(file.filename or ""):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Only PDF and DOCX files are supported.",
        )

    content = await file.read()
    if not validate_file_size(len(content)):
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File exceeds {settings.MAX_UPLOAD_SIZE_MB}MB limit.",
        )

    # Save file to disk
    upload_dir = Path(settings.UPLOAD_DIR)
    upload_dir.mkdir(parents=True, exist_ok=True)
    file_id = uuid.uuid4()
    suffix = Path(file.filename or "resume.pdf").suffix.lower()
    file_path = upload_dir / f"{file_id}{suffix}"
    file_path.write_bytes(content)

    # Create DB record
    resume = Resume(
        user_id=current_user.id,
        name=name or file.filename or "Untitled Resume",
        status="pending",
        raw_file_path=str(file_path),
    )
    db.add(resume)
    await db.flush()

    # Dispatch Celery task
    task = parse_resume_task.delay(str(resume.id), str(file_path))

    return {
        "resume_id": str(resume.id),
        "task_id": task.id,
        "status": "processing",
        "message": "Resume uploaded. Parsing in progress.",
    }


@router.get("/{resume_id}")
async def get_resume(
    resume_id: uuid.UUID,
    current_user: CurrentUser,
    db: DBSession,
) -> dict:
    """Get parsed resume data by ID."""
    result = await db.execute(
        select(Resume).where(Resume.id == resume_id, Resume.user_id == current_user.id)
    )
    resume = result.scalar_one_or_none()
    if not resume:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Resume not found.")

    return {
        "id": str(resume.id),
        "name": resume.name,
        "status": resume.status,
        "created_at": resume.created_at.isoformat(),
        "data": resume.parsed_data,
    }


@router.put("/{resume_id}")
async def update_resume(
    resume_id: uuid.UUID,
    body: ResumeUpdateRequest,
    current_user: CurrentUser,
    db: DBSession,
) -> dict:
    """Update resume data from the editor."""
    result = await db.execute(
        select(Resume).where(Resume.id == resume_id, Resume.user_id == current_user.id)
    )
    resume = result.scalar_one_or_none()
    if not resume:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Resume not found.")

    # Save version snapshot
    version_result = await db.execute(
        select(ResumeVersion)
        .where(ResumeVersion.resume_id == resume_id)
        .order_by(ResumeVersion.version_num.desc())
        .limit(1)
    )
    last_version = version_result.scalar_one_or_none()
    next_version_num = (last_version.version_num + 1) if last_version else 1

    version = ResumeVersion(
        resume_id=resume_id,
        version_num=next_version_num,
        parsed_data=resume.parsed_data,
    )
    db.add(version)

    resume.parsed_data = body.data
    await db.flush()

    return {"id": str(resume.id), "status": "updated"}


@router.delete("/{resume_id}", status_code=status.HTTP_200_OK)
async def delete_resume(
    resume_id: uuid.UUID,
    current_user: CurrentUser,
    db: DBSession,
) -> dict:
    """Delete a resume and all associated data."""
    result = await db.execute(
        select(Resume).where(Resume.id == resume_id, Resume.user_id == current_user.id)
    )
    resume = result.scalar_one_or_none()
    if not resume:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Resume not found.")

    await db.delete(resume)
    return {"deleted": str(resume_id)}


@router.get("/{resume_id}/versions")
async def get_resume_versions(
    resume_id: uuid.UUID,
    current_user: CurrentUser,
    db: DBSession,
) -> list[dict]:
    """Get all saved versions of a resume."""
    # Verify ownership
    result = await db.execute(
        select(Resume).where(Resume.id == resume_id, Resume.user_id == current_user.id)
    )
    if not result.scalar_one_or_none():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Resume not found.")

    versions_result = await db.execute(
        select(ResumeVersion)
        .where(ResumeVersion.resume_id == resume_id)
        .order_by(ResumeVersion.version_num.desc())
    )
    versions = versions_result.scalars().all()

    return [
        {
            "id": str(v.id),
            "version_num": v.version_num,
            "score_at_version": v.score_at_version,
            "created_at": v.created_at.isoformat(),
        }
        for v in versions
    ]
