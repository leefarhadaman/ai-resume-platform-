"""Text processing utilities for ATS analysis."""
from __future__ import annotations

import re

# Common stop words to exclude from ATS tokenization
STOP_WORDS = {
    "a", "an", "the", "and", "or", "but", "in", "on", "at", "to", "for",
    "of", "with", "by", "from", "is", "are", "was", "were", "be", "been",
    "have", "has", "had", "do", "does", "did", "will", "would", "could",
    "should", "may", "might", "shall", "can", "need", "dare", "ought",
    "used", "able", "this", "that", "these", "those", "it", "its",
}

# Skill name normalization map
SKILL_ALIASES: dict[str, str] = {
    "js": "JavaScript",
    "javascript": "JavaScript",
    "ts": "TypeScript",
    "typescript": "TypeScript",
    "py": "Python",
    "python": "Python",
    "postgres": "PostgreSQL",
    "postgresql": "PostgreSQL",
    "k8s": "Kubernetes",
    "kubernetes": "Kubernetes",
    "ml": "Machine Learning",
    "ai": "Artificial Intelligence",
    "fastapi": "FastAPI",
    "react": "React",
    "reactjs": "React",
    "nodejs": "Node.js",
    "node": "Node.js",
    "aws": "AWS",
    "gcp": "GCP",
    "azure": "Azure",
    "docker": "Docker",
    "git": "Git",
    "ci/cd": "CI/CD",
    "cicd": "CI/CD",
    "rest": "REST APIs",
    "graphql": "GraphQL",
    "sql": "SQL",
    "nosql": "NoSQL",
    "mongodb": "MongoDB",
    "redis": "Redis",
    "elasticsearch": "Elasticsearch",
    "kafka": "Apache Kafka",
    "spark": "Apache Spark",
    "tensorflow": "TensorFlow",
    "pytorch": "PyTorch",
    "scikit-learn": "Scikit-learn",
    "sklearn": "Scikit-learn",
}

WRITTEN_NUMBERS = {
    "one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
    "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
}


def normalize_skill_name(skill: str) -> str:
    """Normalize a skill name to its canonical form.

    Args:
        skill: Raw skill string (any casing).

    Returns:
        Canonical skill name.
    """
    return SKILL_ALIASES.get(skill.lower(), skill)


def tokenize_for_ats(text: str) -> list[str]:
    """Tokenize text for ATS keyword matching, removing stop words.

    Args:
        text: Input text.

    Returns:
        List of meaningful lowercase tokens.
    """
    tokens = re.findall(r"\b[a-zA-Z][a-zA-Z0-9+#.\-/]*\b", text.lower())
    return [t for t in tokens if t not in STOP_WORDS and len(t) > 1]


def extract_years_of_experience(text: str) -> dict:
    """Parse experience requirement strings into min/max years.

    Args:
        text: Experience requirement string (e.g. "3-5 years", "5+ years").

    Returns:
        Dict with 'min' and 'max' keys (int or None).
    """
    text_lower = text.lower()

    # Replace written numbers
    for word, num in WRITTEN_NUMBERS.items():
        text_lower = text_lower.replace(word, str(num))

    # "3-5 years" or "3 to 5 years"
    range_match = re.search(r"(\d+)\s*(?:-|to)\s*(\d+)\s*years?", text_lower)
    if range_match:
        return {"min": int(range_match.group(1)), "max": int(range_match.group(2))}

    # "5+ years"
    plus_match = re.search(r"(\d+)\+\s*years?", text_lower)
    if plus_match:
        return {"min": int(plus_match.group(1)), "max": None}

    # "at least 3 years"
    at_least_match = re.search(r"at\s+least\s+(\d+)\s*years?", text_lower)
    if at_least_match:
        return {"min": int(at_least_match.group(1)), "max": None}

    # Single number "5 years"
    single_match = re.search(r"(\d+)\s*years?", text_lower)
    if single_match:
        n = int(single_match.group(1))
        return {"min": n, "max": n}

    return {"min": None, "max": None}


def clean_bullet_point(bullet: str) -> str:
    """Remove leading bullet characters from a string.

    Args:
        bullet: Raw bullet point text.

    Returns:
        Cleaned text without leading punctuation.
    """
    return re.sub(r"^[\s•\-\*\u2022\u2023\u25E6\u2043]+", "", bullet).strip()
