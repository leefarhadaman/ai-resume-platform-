"""Unit tests for the ATS scoring engine."""
import pytest
from app.services.scorer import (
    calculate_ats_score,
    ScoringWeights,
    _score_to_grade,
)
from app.services.resume_parser import ResumeData, ContactInfo, Experience, Education, Project
from app.services.jd_extractor import JobDescriptionData, ExperienceRequirement


def make_resume(**kwargs) -> ResumeData:
    defaults = dict(
        contact=ContactInfo(name="Jane Dev", email="jane@test.com"),
        summary="Software engineer",
        skills=["Python", "FastAPI", "PostgreSQL"],
        experience=[
            Experience(title="Engineer", company="Corp", start_date="2020-01", end_date="present", bullets=[])
        ],
        education=[Education(degree="B.S. CS", school="University", year=2019)],
        projects=[],
        certifications=[],
        total_years_experience=4.0,
        all_text_tokens=["python", "fastapi", "postgresql", "api", "backend"],
    )
    defaults.update(kwargs)
    return ResumeData(**defaults)


def make_job(**kwargs) -> JobDescriptionData:
    defaults = dict(
        title="Backend Engineer",
        company="Acme",
        required_skills=["Python", "FastAPI", "PostgreSQL"],
        preferred_skills=["Docker"],
        responsibilities=["Build APIs"],
        experience_required=ExperienceRequirement(min_years=3, max_years=7),
        education_required="Bachelor's in CS",
        ats_keywords=["python", "fastapi", "postgresql", "api", "backend"],
        inferred_role_type="backend_developer",
    )
    defaults.update(kwargs)
    return JobDescriptionData(**defaults)


class TestScoreToGrade:
    def test_90_plus_is_A(self):
        assert _score_to_grade(95) == "A"
        assert _score_to_grade(90) == "A"

    def test_80_to_89_is_B(self):
        assert _score_to_grade(85) == "B"
        assert _score_to_grade(80) == "B"

    def test_70_to_79_is_C(self):
        assert _score_to_grade(75) == "C"

    def test_60_to_69_is_D(self):
        assert _score_to_grade(65) == "D"

    def test_below_60_is_F(self):
        assert _score_to_grade(55) == "F"
        assert _score_to_grade(0) == "F"


class TestKeywordCoverage:
    def test_full_match_scores_high(self):
        resume = make_resume(all_text_tokens=["python", "fastapi", "postgresql"])
        job = make_job(ats_keywords=["python", "fastapi", "postgresql"])
        result = calculate_ats_score(resume, job)
        assert result.dimensions["keyword_coverage"].score == 100.0

    def test_no_match_scores_zero(self):
        resume = make_resume(all_text_tokens=["java", "spring"])
        job = make_job(ats_keywords=["python", "fastapi"])
        result = calculate_ats_score(resume, job)
        assert result.dimensions["keyword_coverage"].score == 0.0

    def test_partial_match_scores_proportionally(self):
        resume = make_resume(all_text_tokens=["python", "docker"])
        job = make_job(ats_keywords=["python", "docker", "kubernetes", "redis"])
        result = calculate_ats_score(resume, job)
        assert 45 <= result.dimensions["keyword_coverage"].score <= 55


class TestSkillAlignment:
    def test_exact_match_scores_100(self):
        skills = ["Python", "FastAPI", "PostgreSQL"]
        resume = make_resume(skills=skills)
        job = make_job(required_skills=skills)
        result = calculate_ats_score(resume, job)
        assert result.dimensions["skill_alignment"].score == 100.0

    def test_missing_skills_listed(self):
        resume = make_resume(skills=["Python"])
        job = make_job(required_skills=["Python", "FastAPI", "Docker"])
        result = calculate_ats_score(resume, job)
        missing = result.dimensions["skill_alignment"].missing_skills
        assert "FastAPI" in missing
        assert "Docker" in missing
        assert "Python" not in missing

    def test_empty_skills_scores_zero(self):
        resume = make_resume(skills=[])
        job = make_job(required_skills=["Python", "FastAPI"])
        result = calculate_ats_score(resume, job)
        assert result.dimensions["skill_alignment"].score == 0.0


class TestExperienceFit:
    def test_within_range_scores_100(self):
        resume = make_resume(total_years_experience=5.0)
        job = make_job(experience_required=ExperienceRequirement(min_years=3, max_years=7))
        result = calculate_ats_score(resume, job)
        assert result.dimensions["experience_fit"].score == 100.0

    def test_below_minimum_penalized(self):
        resume = make_resume(total_years_experience=1.0)
        job = make_job(experience_required=ExperienceRequirement(min_years=5, max_years=10))
        result = calculate_ats_score(resume, job)
        assert result.dimensions["experience_fit"].score < 60

    def test_overqualified_not_heavily_penalized(self):
        resume = make_resume(total_years_experience=15.0)
        job = make_job(experience_required=ExperienceRequirement(min_years=2, max_years=5))
        result = calculate_ats_score(resume, job)
        assert result.dimensions["experience_fit"].score >= 60


class TestOverallScore:
    def test_perfect_match_scores_high(self):
        resume = make_resume()
        job = make_job()
        result = calculate_ats_score(resume, job)
        assert result.overall >= 70

    def test_no_match_scores_low(self):
        resume = make_resume(skills=[], all_text_tokens=["cooking", "painting"])
        job = make_job(ats_keywords=["python", "kubernetes", "terraform"])
        result = calculate_ats_score(resume, job)
        assert result.overall < 60

    def test_result_has_all_dimensions(self):
        result = calculate_ats_score(make_resume(), make_job())
        expected = {
            "keyword_coverage", "skill_alignment", "experience_fit",
            "project_relevance", "education_match", "formatting_score"
        }
        assert set(result.dimensions.keys()) == expected

    def test_overall_within_valid_range(self):
        result = calculate_ats_score(make_resume(), make_job())
        assert 0 <= result.overall <= 100
