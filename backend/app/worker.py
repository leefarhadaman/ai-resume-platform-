"""Celery application and task definitions.

NOTE: Celery tasks use synchronous psycopg2 (not asyncpg) to avoid
the 'another operation in progress' error that occurs when asyncpg
connections are reused across different asyncio event loops.
"""
import asyncio
import logging
import uuid

from celery import Celery

from app.core.config import settings

logger = logging.getLogger(__name__)

celery_app = Celery(
    "resume_platform",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
)

celery_app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    task_track_started=True,
    task_soft_time_limit=180,
    task_time_limit=300,
    worker_prefetch_multiplier=1,
)


def _get_sync_db():
    """Return a synchronous psycopg2 connection for use in Celery tasks."""
    import psycopg2
    import psycopg2.extras

    # Convert asyncpg URL to psycopg2 URL
    db_url = settings.DATABASE_URL
    conn = psycopg2.connect(db_url, cursor_factory=psycopg2.extras.RealDictCursor)
    conn.autocommit = False
    return conn


def _sync_query(conn, sql: str, params: tuple = ()):
    """Execute a SELECT and return all rows as dicts."""
    with conn.cursor() as cur:
        cur.execute(sql, params)
        return cur.fetchall()


def _sync_execute(conn, sql: str, params: tuple = ()):
    """Execute an INSERT/UPDATE and commit."""
    with conn.cursor() as cur:
        cur.execute(sql, params)
    conn.commit()


@celery_app.task(bind=True, name="tasks.parse_resume")
def parse_resume_task(self, resume_id: str, file_path: str):
    """Parse an uploaded resume file and store structured data in DB."""
    conn = _get_sync_db()
    try:
        # Mark as parsing
        _sync_execute(
            conn,
            "UPDATE resumes SET status = %s WHERE id = %s",
            ("parsing", resume_id),
        )

        # Run async parser in a fresh event loop
        async def _parse():
            from app.services.resume_parser import ResumeParser
            parser = ResumeParser()
            return await parser.parse(file_path)

        try:
            resume_data = asyncio.run(_parse())
            import json
            parsed = json.dumps({
                "contact": {
                    "name": resume_data.contact.name,
                    "email": resume_data.contact.email,
                    "phone": resume_data.contact.phone,
                    "linkedin": resume_data.contact.linkedin,
                    "github": resume_data.contact.github,
                    "location": resume_data.contact.location,
                },
                "summary": resume_data.summary,
                "skills": resume_data.skills,
                "experience": [
                    {"title": e.title, "company": e.company,
                     "start_date": e.start_date, "end_date": e.end_date,
                     "bullets": e.bullets}
                    for e in resume_data.experience
                ],
                "education": [
                    {"degree": e.degree, "school": e.school,
                     "year": e.year, "gpa": e.gpa}
                    for e in resume_data.education
                ],
                "projects": [
                    {"name": p.name, "description": p.description,
                     "tech_stack": p.tech_stack}
                    for p in resume_data.projects
                ],
                "certifications": resume_data.certifications,
                "total_years_experience": resume_data.total_years_experience,
            })
            _sync_execute(
                conn,
                "UPDATE resumes SET status = %s, parsed_data = %s WHERE id = %s",
                ("parsed", parsed, resume_id),
            )
        except Exception as exc:
            logger.error("Resume parsing failed for %s: %s", resume_id, exc)
            _sync_execute(
                conn,
                "UPDATE resumes SET status = %s WHERE id = %s",
                ("failed", resume_id),
            )
    finally:
        conn.close()

    return {"resume_id": resume_id}


@celery_app.task(bind=True, name="tasks.extract_jd")
def extract_jd_task(self, job_id: str, source_type: str, source: str):
    """Extract structured data from a job description."""
    conn = _get_sync_db()
    try:
        _sync_execute(
            conn,
            "UPDATE job_descriptions SET status = %s WHERE id = %s",
            ("extracting", job_id),
        )

        async def _extract():
            from app.services.jd_extractor import JDExtractor
            extractor = JDExtractor()
            return await extractor.extract(source_type, source)

        try:
            jd_data = asyncio.run(_extract())
            import json
            parsed = json.dumps({
                "title": jd_data.title,
                "company": jd_data.company,
                "location": jd_data.location,
                "required_skills": jd_data.required_skills,
                "preferred_skills": jd_data.preferred_skills,
                "responsibilities": jd_data.responsibilities,
                "experience_required": {
                    "min_years": jd_data.experience_required.min_years,
                    "max_years": jd_data.experience_required.max_years,
                },
                "education_required": jd_data.education_required,
                "ats_keywords": jd_data.ats_keywords,
                "salary_range": {
                    "min": jd_data.salary_range.min,
                    "max": jd_data.salary_range.max,
                    "currency": jd_data.salary_range.currency,
                } if jd_data.salary_range else None,
                "inferred_role_type": jd_data.inferred_role_type,
            })
            _sync_execute(
                conn,
                "UPDATE job_descriptions SET status = %s, parsed_data = %s, title = %s, company = %s WHERE id = %s",
                ("extracted", parsed, jd_data.title, jd_data.company, job_id),
            )
        except Exception as exc:
            logger.error("JD extraction failed for %s: %s", job_id, exc)
            _sync_execute(
                conn,
                "UPDATE job_descriptions SET status = %s WHERE id = %s",
                ("failed", job_id),
            )
    finally:
        conn.close()

    return {"job_id": job_id}


@celery_app.task(bind=True, name="tasks.run_analysis")
def run_analysis_task(self, analysis_id: str, resume_id: str, job_id: str):
    """Run full ATS compatibility analysis."""
    conn = _get_sync_db()
    try:
        _sync_execute(
            conn,
            "UPDATE analyses SET status = %s WHERE id = %s",
            ("running", analysis_id),
        )

        try:
            # Fetch resume and job data synchronously
            resume_rows = _sync_query(
                conn,
                "SELECT parsed_data FROM resumes WHERE id = %s",
                (resume_id,),
            )
            job_rows = _sync_query(
                conn,
                "SELECT parsed_data FROM job_descriptions WHERE id = %s",
                (job_id,),
            )

            if not resume_rows or not job_rows:
                raise ValueError("Resume or job not found")

            import json
            rd = resume_rows[0]["parsed_data"] or {}
            jd = job_rows[0]["parsed_data"] or {}

            # Build domain objects
            from app.services.resume_parser import ResumeData, ContactInfo, Experience, Education, Project
            from app.services.jd_extractor import JobDescriptionData, ExperienceRequirement
            from app.services.scorer import calculate_ats_score

            resume_data = ResumeData(
                skills=rd.get("skills", []),
                experience=[Experience(**e) for e in rd.get("experience", [])],
                education=[Education(**e) for e in rd.get("education", [])],
                projects=[Project(**p) for p in rd.get("projects", [])],
                total_years_experience=rd.get("total_years_experience", 0),
                all_text_tokens=rd.get("all_text_tokens", []),
            )

            exp_req = jd.get("experience_required", {}) or {}
            job_data = JobDescriptionData(
                title=jd.get("title", ""),
                company=jd.get("company", ""),
                required_skills=jd.get("required_skills", []),
                preferred_skills=jd.get("preferred_skills", []),
                responsibilities=jd.get("responsibilities", []),
                experience_required=ExperienceRequirement(
                    min_years=exp_req.get("min_years"),
                    max_years=exp_req.get("max_years"),
                ),
                ats_keywords=jd.get("ats_keywords", []),
                inferred_role_type=jd.get("inferred_role_type", "general"),
            )

            score_result = calculate_ats_score(resume_data, job_data)

            score_data = json.dumps({
                "overall": score_result.overall,
                "grade": score_result.grade,
                "ats_verdict": score_result.ats_verdict,
                "dimensions": {
                    k: {
                        "score": v.score, "weight": v.weight,
                        "matched_keywords": v.matched_keywords,
                        "missing_keywords": v.missing_keywords,
                        "matched_skills": v.matched_skills,
                        "missing_skills": v.missing_skills,
                        "details": v.details, "issues": v.issues,
                    }
                    for k, v in score_result.dimensions.items()
                },
            })
            recommendations = json.dumps([
                {"priority": r.priority, "category": r.category,
                 "title": r.title, "description": r.description, "action": r.action}
                for r in score_result.recommendations
            ])

            _sync_execute(
                conn,
                "UPDATE analyses SET status = %s, score_data = %s, recommendations = %s WHERE id = %s",
                ("completed", score_data, recommendations, analysis_id),
            )
        except Exception as exc:
            logger.error("Analysis failed for %s: %s", analysis_id, exc)
            _sync_execute(
                conn,
                "UPDATE analyses SET status = %s WHERE id = %s",
                ("failed", analysis_id),
            )
    finally:
        conn.close()

    return {"analysis_id": analysis_id}
