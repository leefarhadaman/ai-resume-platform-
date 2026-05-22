"""Job Description extractor: URL or raw text → structured JobDescription."""
from __future__ import annotations

import json
import logging
import re
from dataclasses import dataclass, field

import httpx
from bs4 import BeautifulSoup

from app.services.ollama_client import OllamaClient

logger = logging.getLogger(__name__)


@dataclass
class ExperienceRequirement:
    min_years: int | None = None
    max_years: int | None = None


@dataclass
class SalaryRange:
    min: int | None = None
    max: int | None = None
    currency: str = "USD"


@dataclass
class JobDescriptionData:
    title: str = ""
    company: str = ""
    location: str = ""
    required_skills: list[str] = field(default_factory=list)
    preferred_skills: list[str] = field(default_factory=list)
    responsibilities: list[str] = field(default_factory=list)
    experience_required: ExperienceRequirement = field(default_factory=ExperienceRequirement)
    education_required: str = ""
    ats_keywords: list[str] = field(default_factory=list)
    salary_range: SalaryRange | None = None
    inferred_role_type: str = "general"


class JDExtractor:
    """Extracts structured data from job descriptions (text or URL)."""

    ROLE_PATTERNS = {
        "backend_developer": r"(?i)backend|back-end|server.side|api\s+engineer",
        "frontend_developer": r"(?i)frontend|front-end|react|vue|angular\s+developer",
        "fullstack_developer": r"(?i)full.?stack",
        "data_scientist": r"(?i)data\s+scientist|machine\s+learning|ml\s+engineer",
        "devops_engineer": r"(?i)devops|site\s+reliability|sre|platform\s+engineer",
        "product_manager": r"(?i)product\s+manager|pm\b",
    }

    def __init__(self) -> None:
        self.ollama = OllamaClient()

    async def extract_from_url(self, url: str) -> str:
        """Fetch and clean job description text from a URL.

        Args:
            url: Job posting URL (LinkedIn, Greenhouse, Lever, Workday, etc.)

        Returns:
            Cleaned plain text of the job description.
        """
        headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            )
        }
        async with httpx.AsyncClient(timeout=30, follow_redirects=True) as client:
            response = await client.get(url, headers=headers)
            response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")

        # Remove noise elements
        for tag in soup(["script", "style", "nav", "header", "footer", "aside"]):
            tag.decompose()

        text = soup.get_text(separator="\n", strip=True)
        # Collapse excessive blank lines
        text = re.sub(r"\n{3,}", "\n\n", text)
        return text[:8000]

    async def extract_from_text(self, text: str) -> JobDescriptionData:
        """Extract structured data from raw JD text using LLM.

        Args:
            text: Raw job description text.

        Returns:
            Populated JobDescriptionData instance.
        """
        prompt = f"""Extract structured information from this job description and return valid JSON.

Job description:
{text[:4000]}

Return JSON with this exact structure:
{{
  "title": "",
  "company": "",
  "location": "",
  "required_skills": [],
  "preferred_skills": [],
  "responsibilities": [],
  "experience_required": {{"min_years": null, "max_years": null}},
  "education_required": "",
  "ats_keywords": [],
  "salary_range": {{"min": null, "max": null, "currency": "USD"}}
}}"""

        try:
            raw = await self.ollama.generate(prompt, task="extract", json_mode=True)
            data = json.loads(raw)
        except Exception as exc:
            logger.error("LLM JD extraction failed: %s", exc)
            data = {}

        return self._build_jd_data(data, text)

    async def extract(self, source_type: str, source: str) -> JobDescriptionData:
        """Main entry point — handles both URL and text sources.

        Args:
            source_type: "url" or "text"
            source: The URL string or raw text.

        Returns:
            Populated JobDescriptionData.
        """
        if source_type == "url":
            text = await self.extract_from_url(source)
        else:
            text = source
        return await self.extract_from_text(text)

    def _build_jd_data(self, data: dict, raw_text: str) -> JobDescriptionData:
        exp_raw = data.get("experience_required", {}) or {}
        salary_raw = data.get("salary_range") or {}

        return JobDescriptionData(
            title=data.get("title", ""),
            company=data.get("company", ""),
            location=data.get("location", ""),
            required_skills=data.get("required_skills", []),
            preferred_skills=data.get("preferred_skills", []),
            responsibilities=data.get("responsibilities", []),
            experience_required=ExperienceRequirement(
                min_years=exp_raw.get("min_years"),
                max_years=exp_raw.get("max_years"),
            ),
            education_required=data.get("education_required", ""),
            ats_keywords=data.get("ats_keywords", []),
            salary_range=SalaryRange(
                min=salary_raw.get("min"),
                max=salary_raw.get("max"),
                currency=salary_raw.get("currency", "USD"),
            ) if salary_raw else None,
            inferred_role_type=self._infer_role_type(raw_text, data.get("title", "")),
        )

    def _infer_role_type(self, text: str, title: str) -> str:
        combined = f"{title} {text[:500]}"
        for role, pattern in self.ROLE_PATTERNS.items():
            if re.search(pattern, combined):
                return role
        return "general"
