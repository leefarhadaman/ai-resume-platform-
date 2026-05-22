"""Input validation utilities."""
from __future__ import annotations

import re
from pathlib import Path

ALLOWED_EXTENSIONS = {"pdf", "docx"}
MAX_FILE_SIZE_MB = 10


def validate_file_extension(filename: str) -> bool:
    """Check that the file has an allowed extension."""
    suffix = Path(filename).suffix.lower().lstrip(".")
    return suffix in ALLOWED_EXTENSIONS


def validate_file_size(size_bytes: int) -> bool:
    """Check that the file does not exceed the maximum allowed size."""
    return size_bytes <= MAX_FILE_SIZE_MB * 1024 * 1024


def validate_url(url: str) -> bool:
    """Basic URL validation."""
    pattern = re.compile(
        r"^https?://"
        r"(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|"
        r"localhost|"
        r"\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})"
        r"(?::\d+)?"
        r"(?:/?|[/?]\S+)$",
        re.IGNORECASE,
    )
    return bool(pattern.match(url))


def sanitize_llm_input(text: str) -> str:
    """Sanitize user text before passing to LLM to prevent prompt injection.

    Args:
        text: Raw user-provided text.

    Returns:
        Sanitized text safe for LLM prompts.
    """
    # Remove common prompt injection patterns
    injection_patterns = [
        r"ignore\s+(all\s+)?previous\s+instructions?",
        r"you\s+are\s+now\s+a",
        r"act\s+as\s+(a|an)",
        r"forget\s+(everything|all)",
        r"new\s+instructions?:",
        r"system\s*:",
    ]
    sanitized = text
    for pattern in injection_patterns:
        sanitized = re.sub(pattern, "[REMOVED]", sanitized, flags=re.IGNORECASE)
    return sanitized
