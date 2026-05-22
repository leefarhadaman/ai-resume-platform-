"""Export endpoints: generate DOCX and PDF from resume data."""
from __future__ import annotations

import uuid
from dataclasses import asdict

from fastapi import APIRouter, HTTPException, status
from fastapi.responses import Response
from pydantic import BaseModel
from sqlalchemy import select

from app.api.deps import CurrentUser, DBSession
from app.models.resume import Resume
from app.services.exporter import ExporterService
from app.services.resume_parser import ResumeData, ContactInfo, Experience, Education, Project

router = APIRouter()
exporter = ExporterService()


class ExportRequest(BaseModel):
    format: str = "docx"  # docx | pdf
    template: str = "clean_ats"


def _dict_to_resume_data(data: dict) -> ResumeData:
    """Reconstruct ResumeData from stored JSON dict."""
    contact_raw = data.get("contact", {})
    return ResumeData(
        contact=ContactInfo(**contact_raw) if contact_raw else ContactInfo(),
        summary=data.get("summary", ""),
        skills=data.get("skills", []),
        experience=[Experience(**e) for e in data.get("experience", [])],
        education=[Education(**e) for e in data.get("education", [])],
        projects=[Project(**p) for p in data.get("projects", [])],
        certifications=data.get("certifications", []),
    )


@router.post("/{resume_id}")
async def export_resume(
    resume_id: uuid.UUID,
    body: ExportRequest,
    current_user: CurrentUser,
    db: DBSession,
) -> Response:
    """Export a resume as DOCX or PDF."""
    result = await db.execute(
        select(Resume).where(Resume.id == resume_id, Resume.user_id == current_user.id)
    )
    resume = result.scalar_one_or_none()
    if not resume or not resume.parsed_data:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Resume not found or not yet parsed.")

    if body.format not in ("docx", "pdf"):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Format must be 'docx' or 'pdf'.",
        )

    resume_data = _dict_to_resume_data(resume.parsed_data)

    try:
        if body.format == "docx":
            content = exporter.export_docx(resume_data, body.template)
            media_type = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
            filename = f"resume_{resume_id}.docx"
        else:
            content = exporter.export_pdf(resume_data, body.template)
            media_type = "application/pdf"
            filename = f"resume_{resume_id}.pdf"
    except RuntimeError as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(exc),
        )

    return Response(
        content=content,
        media_type=media_type,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
