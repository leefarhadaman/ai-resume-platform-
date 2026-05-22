"""Unit tests for text processing utilities."""
import pytest
from app.utils.text_processing import (
    extract_years_of_experience,
    normalize_skill_name,
    tokenize_for_ats,
    clean_bullet_point,
)


class TestExtractYears:
    def test_range_string(self):
        assert extract_years_of_experience("3-5 years") == {"min": 3, "max": 5}

    def test_to_range_string(self):
        assert extract_years_of_experience("3 to 5 years") == {"min": 3, "max": 5}

    def test_plus_string(self):
        assert extract_years_of_experience("5+ years") == {"min": 5, "max": None}

    def test_written_numbers(self):
        assert extract_years_of_experience("three to five years") == {"min": 3, "max": 5}

    def test_single_number(self):
        result = extract_years_of_experience("5 years experience")
        assert result["min"] == 5

    def test_no_match_returns_none(self):
        result = extract_years_of_experience("no experience required")
        assert result == {"min": None, "max": None}


class TestNormalizeSkill:
    def test_js_alias(self):
        assert normalize_skill_name("JS") == "JavaScript"

    def test_postgres_alias(self):
        assert normalize_skill_name("Postgres") == "PostgreSQL"

    def test_k8s_alias(self):
        assert normalize_skill_name("k8s") == "Kubernetes"

    def test_unknown_skill_returned_as_is(self):
        assert normalize_skill_name("SomeUnknownTech") == "SomeUnknownTech"


class TestTokenizeForATS:
    def test_removes_stop_words(self):
        tokens = tokenize_for_ats("experienced in developing and maintaining APIs")
        assert "in" not in tokens
        assert "and" not in tokens

    def test_returns_lowercase(self):
        tokens = tokenize_for_ats("Python FastAPI")
        assert "python" in tokens
        assert "fastapi" in tokens

    def test_filters_short_tokens(self):
        tokens = tokenize_for_ats("a b c python")
        assert "a" not in tokens
        assert "b" not in tokens
        assert "python" in tokens


class TestCleanBulletPoint:
    def test_removes_bullet_dot(self):
        assert clean_bullet_point("• Developed a REST API") == "Developed a REST API"

    def test_removes_dash(self):
        assert clean_bullet_point("- Led a team of 5") == "Led a team of 5"

    def test_removes_asterisk(self):
        assert clean_bullet_point("* Improved performance") == "Improved performance"

    def test_no_bullet_unchanged(self):
        assert clean_bullet_point("Built microservices") == "Built microservices"
