# Contributing to ConfigGuard

Thank you for your interest in contributing to ConfigGuard. This guide explains
how to get started, set up your development environment, and submit changes.

## Getting Started

ConfigGuard is an offline Python CLI tool that audits Linux OpenSSH and Cisco IOS
configuration files against community-maintained security rules.

- The current project scope is **V1: Linux OpenSSH**. Linux SSH policy and YAML
  rules are the focus of V1.
- Cisco IOS support belongs to **future V2** development. Do not present planned
  V2 functionality as already implemented.

## Repository Structure

- `docs/` — project documentation, including the Linux server baseline and the
  project blueprint.
- `src/configguard/` — the Python package: CLI entry point and rule loading.
- `tests/` — automated tests (pytest).
- Root-level files: `pyproject.toml` (build, dependencies, tool config),
  `README.md`, `LICENSE`.

## Development Setup

Prerequisites: Python 3.10 or newer.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -e ".[dev]"
```

On Windows:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
```

Dependencies:

- **PyYAML** (>= 6.0) — loads the community-maintained YAML security rules.
- **pytest** (>= 8.0) — automated tests.
- **Ruff** (>= 0.5) — linting and import sorting.

## Contribution Workflow

1. Read the relevant documentation in `docs/` before starting.
2. Check existing issues to avoid duplicates.
3. Discuss or claim an issue before beginning work.
4. Create a separate branch for your changes.
5. Keep pull requests focused and related to their assigned issue.

## Code Quality and Testing

- Follow the existing Python conventions (target Python 3.10, line length 100).
- Use Ruff for linting: `.venv/bin/ruff check .`
- Use pytest for tests: `.venv/bin/python -m pytest`
- Include relevant tests when introducing or changing functionality.

## Documentation and Security Rule Contributions

- Keep the Linux SSH policy and YAML rules consistent.
- New security rules must include rationale, assumptions, detection conditions,
  and remediation guidance.
- Use synthetic configuration examples only.
- Never commit real credentials, private keys, or production secrets.

## Pull Request Guidelines

- Write clear PR titles and descriptions.
- Reference the related issue (e.g. `Closes #6`).
- Explain what changed and how it was checked.
- Respond to review feedback.
- Do not merge without maintainer approval.
