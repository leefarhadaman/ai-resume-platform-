"""ATS keyword databases by role category."""

ATS_KEYWORDS_BY_ROLE: dict[str, list[str]] = {
    "backend_developer": [
        "REST API", "microservices", "SQL", "NoSQL", "Docker", "Kubernetes",
        "CI/CD", "agile", "scrum", "unit testing", "integration testing",
        "database design", "API design", "authentication", "authorization",
        "caching", "message queue", "event-driven", "scalability",
    ],
    "frontend_developer": [
        "React", "TypeScript", "CSS", "HTML", "responsive design",
        "accessibility", "WCAG", "performance optimization", "webpack",
        "testing", "component library", "state management", "REST API",
        "GraphQL", "CI/CD", "agile",
    ],
    "data_scientist": [
        "machine learning", "deep learning", "Python", "SQL", "statistics",
        "data visualization", "feature engineering", "model evaluation",
        "A/B testing", "pandas", "numpy", "scikit-learn", "TensorFlow",
        "PyTorch", "Jupyter", "data pipeline", "ETL",
    ],
    "devops_engineer": [
        "Kubernetes", "Docker", "Terraform", "CI/CD", "AWS", "GCP", "Azure",
        "monitoring", "observability", "Prometheus", "Grafana", "Linux",
        "bash scripting", "infrastructure as code", "GitOps", "Helm",
        "security", "networking",
    ],
    "product_manager": [
        "product roadmap", "user stories", "agile", "scrum", "stakeholder management",
        "data-driven", "KPIs", "OKRs", "user research", "A/B testing",
        "go-to-market", "prioritization", "cross-functional", "product strategy",
    ],
    "general": [
        "communication", "teamwork", "problem-solving", "leadership",
        "project management", "agile", "collaboration", "analytical",
    ],
}


def get_keywords_for_role(role_type: str) -> list[str]:
    """Get ATS keywords for a given role type.

    Args:
        role_type: Role category string.

    Returns:
        List of relevant ATS keywords.
    """
    return ATS_KEYWORDS_BY_ROLE.get(role_type, ATS_KEYWORDS_BY_ROLE["general"])
