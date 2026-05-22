"""Resume parsing service: PDF/DOCX → structured ResumeData."""
from __future__ import annotations

import json
import logging
import re
from dataclasses import dataclass, field
from pathlib import Path

import pdfplumber
import PyPDF2
from docx import Document

from app.services.ollama_client import OllamaClient

logger = logging.getLogger(__name__)


@dataclass
class ContactInfo:
    name: str = ""
    email: str = ""
    phone: str = ""
    linkedin: str = ""
    github: str = ""
    location: str = ""


@dataclass
class Experience:
    title: str = ""
    company: str = ""
    start_date: str = ""
    end_date: str = ""
    bullets: list[str] = field(default_factory=list)


@dataclass
class Education:
    degree: str = ""
    school: str = ""
    year: int | None = None
    gpa: str = ""


@dataclass
class Project:
    name: str = ""
    description: str = ""
    tech_stack: list[str] = field(default_factory=list)


@dataclass
class ResumeData:
    contact: ContactInfo = field(default_factory=ContactInfo)
    summary: str = ""
    skills: list[str] = field(default_factory=list)
    experience: list[Experience] = field(default_factory=list)
    education: list[Education] = field(default_factory=list)
    projects: list[Project] = field(default_factory=list)
    certifications: list[str] = field(default_factory=list)
    total_years_experience: float = 0.0
    all_text_tokens: list[str] = field(default_factory=list)


class ResumeParser:
    """Parses PDF and DOCX resumes into structured ResumeData."""

    SECTION_PATTERNS = {
        "experience": r"(?i)(work\s+)?experience|employment|career",
        "education": r"(?i)education|academic|qualification",
        "skills": r"(?i)skills?|technical\s+skills?|competencies",
        "projects": r"(?i)projects?|portfolio",
        "certifications": r"(?i)certifications?|licenses?|credentials",
        "summary": r"(?i)summary|objective|profile|about",
    }

    def __init__(self) -> None:
        self.ollama = OllamaClient()

    def extract_text(self, file_path: str | Path) -> str:
        """Extract raw text from a PDF or DOCX file.

        Args:
            file_path: Path to the resume file.

        Returns:
            Extracted plain text.

        Raises:
            ValueError: For encrypted PDFs or unsupported formats.
        """
        path = Path(file_path)
        suffix = path.suffix.lower()

        if suffix == ".pdf":
            return self._extract_pdf(path)
        elif suffix in (".docx", ".doc"):
            return self._extract_docx(path)
        else:
            raise ValueError(f"Unsupported file format: {suffix}")

    def _extract_pdf(self, path: Path) -> str:
        # Try PyPDF2 first
        try:
            with open(path, "rb") as f:
                reader = PyPDF2.PdfReader(f)
                if reader.is_encrypted:
                    raise ValueError("Encrypted PDF not supported. Please provide an unlocked PDF.")
                text = "\n".join(
                    page.extract_text() or "" for page in reader.pages
                )
            if text.strip():
                return text
        except ValueError:
            raise
        except Exception as exc:
            logger.debug("PyPDF2 failed, trying pdfplumber: %s", exc)

        # Fallback to pdfplumber
        try:
            with pdfplumber.open(path) as pdf:
                text = "\n".join(
                    page.extract_text() or "" for page in pdf.pages
                )
            return text
        except Exception as exc:
            logger.error("pdfplumber also failed: %s", exc)
            return ""

    def _extract_docx(self, path: Path) -> str:
        doc = Document(str(path))
        return "\n".join(para.text for para in doc.paragraphs)

    def detect_sections(self, file_path: str | Path) -> dict[str, str]:
        """Detect resume sections using regex heuristics.

        Returns:
            Dict mapping section name → section text.
        """
        text = self.extract_text(file_path)
        lines = text.split("\n")
        sections: dict[str, list[str]] = {}
        current_section = "header"
        sections[current_section] = []

        for line in lines:
            matched = False
            for section_name, pattern in self.SECTION_PATTERNS.items():
                if re.match(pattern, line.strip()):
                    current_section = section_name
                    sections.setdefault(current_section, [])
                    matched = True
                    break
            if not matched:
                sections.setdefault(current_section, []).append(line)

        return {k: "\n".join(v) for k, v in sections.items()}

    async def parse(self, file_path: str | Path) -> ResumeData:
        """Parse a resume file into structured ResumeData using LLM extraction.

        Args:
            file_path: Path to the resume file.

        Returns:
            Populated ResumeData instance.
        """
        text = self.extract_text(file_path)
        if not text.strip():
            logger.warning("No text extracted from %s", file_path)
            return ResumeData()

        prompt = f"""Extract structured information from this resume text and return valid JSON.

Resume text:
{text[:4000]}

Return JSON with this exact structure:
{{
  "contact": {{"name": "", "email": "", "phone": "", "linkedin": "", "github": "", "location": ""}},
  "summary": "",
  "skills": [],
  "experience": [{{"title": "", "company": "", "start_date": "", "end_date": "", "bullets": []}}],
  "education": [{{"degree": "", "school": "", "year": null, "gpa": ""}}],
  "projects": [{{"name": "", "description": "", "tech_stack": []}}],
  "certifications": []
}}"""

        try:
            raw = await self.ollama.generate(prompt, task="extract", json_mode=True)
            data = json.loads(raw)
        except Exception as exc:
            logger.error("LLM extraction failed: %s", exc)
            data = {}

        return self._build_resume_data(data, text)

    def _build_resume_data(self, data: dict, raw_text: str) -> ResumeData:
        contact_raw = data.get("contact", {})
        contact = ContactInfo(
            name=contact_raw.get("name", ""),
            email=contact_raw.get("email", ""),
            phone=contact_raw.get("phone", ""),
            linkedin=contact_raw.get("linkedin", ""),
            github=contact_raw.get("github", ""),
            location=contact_raw.get("location", ""),
        )

        experience = [
            Experience(
                title=e.get("title", ""),
                company=e.get("company", ""),
                start_date=e.get("start_date", ""),
                end_date=e.get("end_date", ""),
                bullets=e.get("bullets", []),
            )
            for e in data.get("experience", [])
        ]

        education = [
            Education(
                degree=e.get("degree", ""),
                school=e.get("school", ""),
                year=e.get("year"),
                gpa=e.get("gpa", ""),
            )
            for e in data.get("education", [])
        ]

        projects = [
            Project(
                name=p.get("name", ""),
                description=p.get("description", ""),
                tech_stack=p.get("tech_stack", []),
            )
            for p in data.get("projects", [])
        ]

        skills = list(set(data.get("skills", [])))
        tokens = [t.lower() for t in raw_text.split() if len(t) > 2]

        return ResumeData(
            contact=contact,
            summary=data.get("summary", ""),
            skills=skills,
            experience=experience,
            education=education,
            projects=projects,
            certifications=data.get("certifications", []),
            total_years_experience=self._calculate_experience_years(experience),
            all_text_tokens=list(set(tokens)),
        )

    def _calculate_experience_years(self, experience: list[Experience]) -> float:
        """Estimate total years of experience from experience list."""
        return float(len(experience))  # Simplified; real impl parses dates
