"""Export service: ResumeData → ATS-friendly DOCX / PDF."""
from __future__ import annotations

import logging
import subprocess
import tempfile
from pathlib import Path

from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

from app.services.resume_parser import ResumeData

logger = logging.getLogger(__name__)

TEMPLATES = ["clean_ats", "modern_ats", "executive", "technical"]


class ExporterService:
    """Generates ATS-friendly DOCX and PDF exports from ResumeData."""

    def export_docx(self, resume: ResumeData, template: str = "clean_ats") -> bytes:
        """Generate a DOCX file from ResumeData.

        Args:
            resume: Parsed and (optionally) edited resume data.
            template: Template name (clean_ats | modern_ats | executive | technical).

        Returns:
            DOCX file content as bytes.
        """
        doc = Document()

        # Remove default margins for ATS compatibility
        section = doc.sections[0]
        section.top_margin = Pt(36)
        section.bottom_margin = Pt(36)
        section.left_margin = Pt(54)
        section.right_margin = Pt(54)

        # --- Header: Contact Info ---
        name_para = doc.add_paragraph()
        name_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        name_run = name_para.add_run(resume.contact.name or "Your Name")
        name_run.bold = True
        name_run.font.size = Pt(16)

        contact_parts = [
            resume.contact.email,
            resume.contact.phone,
            resume.contact.linkedin,
            resume.contact.location,
        ]
        contact_line = " | ".join(p for p in contact_parts if p)
        if contact_line:
            contact_para = doc.add_paragraph(contact_line)
            contact_para.alignment = WD_ALIGN_PARAGRAPH.CENTER

        # --- Summary ---
        if resume.summary:
            doc.add_heading("Summary", level=2)
            doc.add_paragraph(resume.summary)

        # --- Skills ---
        if resume.skills:
            doc.add_heading("Skills", level=2)
            doc.add_paragraph(", ".join(resume.skills))

        # --- Experience ---
        if resume.experience:
            doc.add_heading("Experience", level=2)
            for exp in resume.experience:
                p = doc.add_paragraph()
                run = p.add_run(f"{exp.title} — {exp.company}")
                run.bold = True
                dates = f"{exp.start_date} – {exp.end_date}"
                p.add_run(f"  |  {dates}")
                for bullet in exp.bullets:
                    doc.add_paragraph(bullet, style="List Bullet")

        # --- Education ---
        if resume.education:
            doc.add_heading("Education", level=2)
            for edu in resume.education:
                p = doc.add_paragraph()
                run = p.add_run(f"{edu.degree} — {edu.school}")
                run.bold = True
                if edu.year:
                    p.add_run(f"  |  {edu.year}")

        # --- Projects ---
        if resume.projects:
            doc.add_heading("Projects", level=2)
            for proj in resume.projects:
                p = doc.add_paragraph()
                p.add_run(proj.name).bold = True
                if proj.tech_stack:
                    p.add_run(f"  ({', '.join(proj.tech_stack)})")
                if proj.description:
                    doc.add_paragraph(proj.description)

        # --- Certifications ---
        if resume.certifications:
            doc.add_heading("Certifications", level=2)
            for cert in resume.certifications:
                doc.add_paragraph(cert, style="List Bullet")

        # Write to bytes
        with tempfile.NamedTemporaryFile(suffix=".docx", delete=False) as tmp:
            doc.save(tmp.name)
            tmp_path = Path(tmp.name)

        content = tmp_path.read_bytes()
        tmp_path.unlink(missing_ok=True)
        return content

    def export_pdf(self, resume: ResumeData, template: str = "clean_ats") -> bytes:
        """Generate a PDF by converting DOCX via LibreOffice headless.

        Args:
            resume: Parsed resume data.
            template: Template name.

        Returns:
            PDF file content as bytes.

        Raises:
            RuntimeError: If LibreOffice is not available.
        """
        docx_bytes = self.export_docx(resume, template)

        with tempfile.TemporaryDirectory() as tmpdir:
            docx_path = Path(tmpdir) / "resume.docx"
            docx_path.write_bytes(docx_bytes)

            result = subprocess.run(
                [
                    "soffice",
                    "--headless",
                    "--convert-to", "pdf",
                    "--outdir", tmpdir,
                    str(docx_path),
                ],
                capture_output=True,
                timeout=30,
            )

            if result.returncode != 0:
                raise RuntimeError(
                    f"LibreOffice conversion failed: {result.stderr.decode()}"
                )

            pdf_path = Path(tmpdir) / "resume.pdf"
            if not pdf_path.exists():
                raise RuntimeError("PDF output not found after conversion.")

            return pdf_path.read_bytes()
