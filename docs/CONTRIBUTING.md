# 🤝 Contributing Guide

Thank you for contributing! This guide covers code standards, branch strategy, commit format, and the PR process.

---

## Getting Started

```bash
# Fork via GitHub UI, then:
git clone https://github.com/YOUR-USERNAME/ai-resume-platform.git
cd ai-resume-platform
git remote add upstream https://github.com/your-org/ai-resume-platform.git
```

Follow the [Local Development Setup](../README.md) to get the stack running.

---

## Development Workflow

```bash
git fetch upstream
git checkout develop
git merge upstream/develop
git checkout -b feature/your-feature-name

# Make changes, commit often
git commit -m "feat(scorer): add experience-level weighting"

git push origin feature/your-feature-name
# Open PR against develop
```

---

## Branch Strategy

| Branch | Purpose | Base |
|--------|---------|------|
| `main` | Production releases | — |
| `develop` | Active development | `main` |
| `feature/*` | New features | `develop` |
| `fix/*` | Bug fixes | `develop` |
| `hotfix/*` | Critical prod fixes | `main` |
| `docs/*` | Documentation | `develop` |
| `chore/*` | Dependencies, CI | `develop` |

Never commit directly to `main` or `develop`.

---

## Commit Message Format

We follow [Conventional Commits](https://conventionalcommits.org):

```
<type>(<scope>): <short description>
```

Types: `feat` `fix` `docs` `style` `refactor` `test` `chore` `perf`

Examples:
```
feat(parser): add support for .docx resume parsing
fix(scorer): correct keyword weight calculation
test(integration): add test cases for JD scraper
chore(deps): upgrade fastapi to 0.111
```

---

## Code Standards

### Python
- Style: PEP 8 via `ruff`
- Type hints required on all function signatures
- Google-style docstrings on all public functions
- Max line length: 100 characters

### TypeScript
- ESLint + Prettier enforced
- Functional components with typed props
- No `any` types — use `unknown` and narrow properly
- Always use the typed API client in `src/lib/api.ts`

---

## PR Checklist

Before opening a PR:
- [ ] Tests pass: `pytest` / `npm run test`
- [ ] Linting passes: `ruff check .` / `npm run lint`
- [ ] Type checking passes: `mypy app/` / `npm run typecheck`
- [ ] New functionality has tests
- [ ] `docs/CHANGELOG.md` updated under `[Unreleased]`

---

## Good First Issues

Look for issues tagged `good first issue` or `help wanted`.

Suggested starter contributions:
- Add a new role profile in `backend/app/utils/ats_keywords.py`
- Add a job board scraper for Indeed or Wellfound
- Add dark mode toggle to the frontend
- Improve mobile responsiveness of the score dashboard
- Write missing unit tests for `jd_extractor.py`

---

## Questions?

- 💬 [GitHub Discussions](../../discussions) — ideas and questions
- 🐛 [Issues](../../issues) — bug reports
- 📧 contributors@resumeplatform.dev — sensitive matters

We aim to respond to all PRs within 48 hours.
