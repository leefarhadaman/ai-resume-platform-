"""ATS Compatibility Scoring Engine — 6-dimension weighted scoring."""
from __future__ import annotations

import math
from dataclasses import dataclass, field

from app.services.resume_parser import ResumeData
from app.services.jd_extractor import JobDescriptionData


@dataclass
class ScoringWeights:
    keyword_coverage: float = 0.25
    skill_alignment: float = 0.25
    experience_fit: float = 0.20
    project_relevance: float = 0.15
    education_match: float = 0.10
    formatting_score: float = 0.05


@dataclass
class DimensionScore:
    score: float
    weight: float
    matched_keywords: list[str] = field(default_factory=list)
    missing_keywords: list[str] = field(default_factory=list)
    matched_skills: list[str] = field(default_factory=list)
    missing_skills: list[str] = field(default_factory=list)
    details: str = ""
    issues: list[str] = field(default_factory=list)


@dataclass
class Recommendation:
    priority: str  # high | medium | low
    category: str
    title: str
    description: str
    action: str


@dataclass
class ATSScoreResult:
    overall: float
    grade: str
    dimensions: dict[str, DimensionScore]
    recommendations: list[Recommendation]
    ats_verdict: str


# Role-specific weight overrides
ROLE_WEIGHTS: dict[str, ScoringWeights] = {
    "data_scientist": ScoringWeights(
        keyword_coverage=0.20,
        skill_alignment=0.30,
        experience_fit=0.20,
        project_relevance=0.15,
        education_match=0.10,
        formatting_score=0.05,
    ),
    "devops_engineer": ScoringWeights(
        keyword_coverage=0.25,
        skill_alignment=0.30,
        experience_fit=0.25,
        project_relevance=0.10,
        education_match=0.05,
        formatting_score=0.05,
    ),
}


def get_role_weights(role_type: str) -> ScoringWeights:
    return ROLE_WEIGHTS.get(role_type, ScoringWeights())


def _score_to_grade(score: float) -> str:
    if score >= 90:
        return "A"
    elif score >= 80:
        return "B"
    elif score >= 70:
        return "C"
    elif score >= 60:
        return "D"
    return "F"


def _keyword_coverage(resume: ResumeData, job: JobDescriptionData) -> DimensionScore:
    resume_tokens = set(t.lower() for t in resume.all_text_tokens)
    job_keywords = set(k.lower() for k in job.ats_keywords)

    if not job_keywords:
        return DimensionScore(score=50.0, weight=0.25, details="No ATS keywords found in JD.")

    matched = resume_tokens & job_keywords
    missing = job_keywords - resume_tokens
    score = (len(matched) / len(job_keywords)) * 100

    return DimensionScore(
        score=round(score, 1),
        weight=0.25,
        matched_keywords=list(matched),
        missing_keywords=list(missing),
    )


def _skill_alignment(resume: ResumeData, job: JobDescriptionData) -> DimensionScore:
    resume_skills = set(s.lower() for s in resume.skills)
    required = set(s.lower() for s in job.required_skills)

    if not required:
        return DimensionScore(score=50.0, weight=0.25, details="No required skills listed.")

    matched = resume_skills & required
    missing = required - resume_skills
    score = (len(matched) / len(required)) * 100

    return DimensionScore(
        score=round(score, 1),
        weight=0.25,
        matched_skills=[s for s in resume.skills if s.lower() in matched],
        missing_skills=[s for s in job.required_skills if s.lower() in missing],
    )


def _experience_fit(resume: ResumeData, job: JobDescriptionData) -> DimensionScore:
    req = job.experience_required
    years = resume.total_years_experience

    if req.min_years is None:
        return DimensionScore(score=75.0, weight=0.20, details="No experience requirement specified.")

    min_y = req.min_years or 0
    max_y = req.max_years or (min_y + 10)

    if min_y <= years <= max_y:
        score = 100.0
        details = f"{years:.1f} years is within the required {min_y}–{max_y} year range."
    elif years < min_y:
        deficit = min_y - years
        score = max(0.0, 100.0 - (deficit / min_y) * 60)
        details = f"{years:.1f} years is {deficit:.1f} years below the minimum requirement."
    else:
        # Overqualified — mild penalty
        score = 75.0
        details = f"{years:.1f} years exceeds the maximum of {max_y} years (overqualified)."

    return DimensionScore(score=round(score, 1), weight=0.20, details=details)


def _project_relevance(resume: ResumeData, job: JobDescriptionData) -> DimensionScore:
    if not resume.projects:
        return DimensionScore(score=0.0, weight=0.15, details="No projects listed on resume.")

    job_skills_lower = set(s.lower() for s in job.required_skills + job.preferred_skills)
    best_score = 0.0

    for project in resume.projects:
        project_tokens = set(t.lower() for t in project.tech_stack)
        if job_skills_lower:
            overlap = len(project_tokens & job_skills_lower) / len(job_skills_lower)
            best_score = max(best_score, overlap)

    return DimensionScore(
        score=round(best_score * 100, 1),
        weight=0.15,
        details=f"Best project relevance: {best_score * 100:.0f}%",
    )


def _education_match(resume: ResumeData, job: JobDescriptionData) -> DimensionScore:
    if not job.education_required:
        return DimensionScore(score=80.0, weight=0.10, details="No education requirement specified.")

    if not resume.education:
        return DimensionScore(score=20.0, weight=0.10, details="No education listed on resume.")

    req_lower = job.education_required.lower()
    for edu in resume.education:
        degree_lower = edu.degree.lower()
        if any(kw in degree_lower for kw in ["bachelor", "master", "phd", "b.s", "m.s", "b.e"]):
            return DimensionScore(score=90.0, weight=0.10, details="Degree requirement met.")

    return DimensionScore(score=50.0, weight=0.10, details="Education match uncertain.")


def _formatting_score(resume: ResumeData) -> DimensionScore:
    issues = []
    score = 100.0

    if not resume.contact.email:
        issues.append("Missing email address")
        score -= 20
    if not resume.skills:
        issues.append("No skills section detected")
        score -= 15
    if not resume.experience:
        issues.append("No experience section detected")
        score -= 25
    if not resume.education:
        issues.append("No education section detected")
        score -= 10

    return DimensionScore(
        score=max(0.0, round(score, 1)),
        weight=0.05,
        issues=issues,
    )


def _build_recommendations(
    dimensions: dict[str, DimensionScore],
    job: JobDescriptionData,
) -> list[Recommendation]:
    recs: list[Recommendation] = []

    skill_dim = dimensions["skill_alignment"]
    if skill_dim.missing_skills:
        priority = "high" if len(skill_dim.missing_skills) > 2 else "medium"
        recs.append(Recommendation(
            priority=priority,
            category="missing_skill",
            title=f"Add {len(skill_dim.missing_skills)} missing required skill(s)",
            description=f"Missing: {', '.join(skill_dim.missing_skills[:5])}",
            action="Add these skills to your skills section and highlight them in relevant experience bullets.",
        ))

    kw_dim = dimensions["keyword_coverage"]
    if kw_dim.score < 60 and kw_dim.missing_keywords:
        recs.append(Recommendation(
            priority="high",
            category="keyword_gap",
            title="Improve ATS keyword coverage",
            description=f"Your resume is missing {len(kw_dim.missing_keywords)} ATS keywords.",
            action=f"Naturally incorporate these keywords: {', '.join(list(kw_dim.missing_keywords)[:5])}",
        ))

    exp_dim = dimensions["experience_fit"]
    if exp_dim.score < 60:
        recs.append(Recommendation(
            priority="medium",
            category="experience_gap",
            title="Experience gap detected",
            description=exp_dim.details,
            action="Highlight transferable skills and relevant projects to compensate.",
        ))

    fmt_dim = dimensions["formatting_score"]
    for issue in fmt_dim.issues:
        recs.append(Recommendation(
            priority="high",
            category="formatting",
            title=f"Fix: {issue}",
            description=f"ATS systems require: {issue}",
            action="Add the missing section to your resume.",
        ))

    return recs


def calculate_ats_score(
    resume: ResumeData,
    job: JobDescriptionData,
    weights: ScoringWeights | None = None,
) -> ATSScoreResult:
    """Calculate composite ATS compatibility score.

    Args:
        resume: Parsed resume data.
        job: Extracted job description data.
        weights: Optional custom scoring weights.

    Returns:
        ATSScoreResult with dimension breakdown and recommendations.
    """
    w = weights or get_role_weights(job.inferred_role_type)

    dimensions = {
        "keyword_coverage": _keyword_coverage(resume, job),
        "skill_alignment": _skill_alignment(resume, job),
        "experience_fit": _experience_fit(resume, job),
        "project_relevance": _project_relevance(resume, job),
        "education_match": _education_match(resume, job),
        "formatting_score": _formatting_score(resume),
    }

    weight_map = {
        "keyword_coverage": w.keyword_coverage,
        "skill_alignment": w.skill_alignment,
        "experience_fit": w.experience_fit,
        "project_relevance": w.project_relevance,
        "education_match": w.education_match,
        "formatting_score": w.formatting_score,
    }

    overall = sum(
        dimensions[k].score * weight_map[k] for k in dimensions
    )
    overall = round(overall, 1)
    grade = _score_to_grade(overall)

    if overall >= 75:
        verdict = "Your resume would likely pass ATS screening for this role."
    elif overall >= 55:
        verdict = "Your resume may pass ATS screening but needs improvement."
    else:
        verdict = "Your resume is unlikely to pass ATS screening. Significant improvements needed."

    recommendations = _build_recommendations(dimensions, job)

    return ATSScoreResult(
        overall=overall,
        grade=grade,
        dimensions=dimensions,
        recommendations=recommendations,
        ats_verdict=verdict,
    )
