"""AI optimization service: bullet enhancer, keyword injector, cover letter, interview prep."""
from __future__ import annotations

import logging

from app.services.ollama_client import OllamaClient

logger = logging.getLogger(__name__)


class OptimizerService:
    """Provides AI-powered resume optimization features."""

    def __init__(self) -> None:
        self.ollama = OllamaClient()

    async def enhance_bullet(
        self,
        bullet: str,
        job_context: str = "",
    ) -> dict:
        """Rewrite a weak bullet point using the STAR/XYZ framework.

        Args:
            bullet: Original bullet point text.
            job_context: Optional job description context for tailoring.

        Returns:
            Dict with 'original', 'enhanced', and 'explanation' keys.
        """
        prompt = f"""Improve this resume bullet point using the XYZ framework (Accomplished X, as measured by Y, by doing Z).
Add specific metrics, quantify impact, and use strong action verbs.

Original bullet: {bullet}
{f"Target role context: {job_context}" if job_context else ""}

Return only the improved bullet point, nothing else."""

        enhanced = await self.ollama.generate(prompt, task="reason")
        enhanced = enhanced.strip().strip('"').strip("'")

        explanation_prompt = f"""Briefly explain (1-2 sentences) what improvements were made:
Original: {bullet}
Enhanced: {enhanced}"""
        explanation = await self.ollama.generate(explanation_prompt, task="extract")

        return {
            "original": bullet,
            "enhanced": enhanced,
            "explanation": explanation.strip(),
        }

    async def inject_keywords(
        self,
        resume_text: str,
        keywords: list[str],
    ) -> str:
        """Naturally inject ATS keywords into resume content.

        Args:
            resume_text: Section of resume text to enhance.
            keywords: List of keywords to incorporate.

        Returns:
            Updated resume text with keywords naturally woven in.
        """
        prompt = f"""Naturally incorporate these ATS keywords into the resume text without making it sound forced or keyword-stuffed.
Maintain the original meaning and professional tone.

Keywords to add: {', '.join(keywords)}

Resume text:
{resume_text}

Return only the updated resume text."""

        return (await self.ollama.generate(prompt, task="reason")).strip()

    async def generate_cover_letter(
        self,
        resume_summary: str,
        job_title: str,
        company: str,
        job_responsibilities: list[str],
        tone: str = "professional",
    ) -> dict:
        """Generate a tailored cover letter.

        Args:
            resume_summary: Candidate's professional summary.
            job_title: Target job title.
            company: Target company name.
            job_responsibilities: Key responsibilities from the JD.
            tone: Writing tone (professional | enthusiastic | concise).

        Returns:
            Dict with 'cover_letter' and 'word_count'.
        """
        responsibilities_text = "\n".join(f"- {r}" for r in job_responsibilities[:5])
        prompt = f"""Write a {tone} cover letter for this job application.

Candidate background: {resume_summary}

Target role: {job_title} at {company}
Key responsibilities:
{responsibilities_text}

Write a compelling 3-paragraph cover letter (opening, body, closing).
Do not use placeholder text. Be specific and genuine."""

        letter = (await self.ollama.generate(prompt, task="reason")).strip()
        word_count = len(letter.split())

        return {"cover_letter": letter, "word_count": word_count}

    async def generate_interview_questions(
        self,
        job_title: str,
        required_skills: list[str],
        responsibilities: list[str],
        question_types: list[str],
        count: int = 10,
    ) -> list[dict]:
        """Generate likely interview questions based on the job description.

        Args:
            job_title: The job title.
            required_skills: Required technical skills.
            responsibilities: Key job responsibilities.
            question_types: Types to generate (technical, behavioral, situational).
            count: Number of questions to generate.

        Returns:
            List of dicts with 'question', 'type', and 'tip' keys.
        """
        skills_text = ", ".join(required_skills[:8])
        resp_text = "\n".join(f"- {r}" for r in responsibilities[:5])
        types_text = ", ".join(question_types)

        prompt = f"""Generate {count} interview questions for a {job_title} role.
Include these types: {types_text}.

Required skills: {skills_text}
Key responsibilities:
{resp_text}

Return a JSON array:
[{{"question": "...", "type": "technical|behavioral|situational", "tip": "brief answer tip"}}]"""

        import json
        try:
            raw = await self.ollama.generate(prompt, task="reason", json_mode=True)
            return json.loads(raw)
        except Exception as exc:
            logger.error("Interview question generation failed: %s", exc)
            return []

    async def analyze_github(
        self,
        username: str,
        repos_summary: str,
    ) -> dict:
        """Analyze GitHub profile for relevant technical signals.

        Args:
            username: GitHub username.
            repos_summary: Summary of public repositories.

        Returns:
            Dict with extracted skills, highlights, and suggestions.
        """
        prompt = f"""Analyze this GitHub profile summary and extract technical skills and highlights.

GitHub username: {username}
Repository summary:
{repos_summary}

Return JSON:
{{
  "extracted_skills": [],
  "highlights": [],
  "suggested_resume_additions": []
}}"""

        import json
        try:
            raw = await self.ollama.generate(prompt, task="reason", json_mode=True)
            return json.loads(raw)
        except Exception as exc:
            logger.error("GitHub analysis failed: %s", exc)
            return {"extracted_skills": [], "highlights": [], "suggested_resume_additions": []}
