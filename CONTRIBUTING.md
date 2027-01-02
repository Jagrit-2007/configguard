# Contributing to ConfigGuard

Thank you for your interest in contributing to ConfigGuard. This guide explains the current project scope, repository layout, development setup, workflow, and pull request expectations.

## 1. Getting Started

ConfigGuard is an offline, read-only security configuration linter written in Python. It reads configuration files supplied by the user and compares them with a documented security baseline.

**Current scope (V1): Linux OpenSSH.** V1 focuses on auditing Linux OpenSSH server configuration files, beginning with `sshd_config`, against the four initial rules in `docs/LINUX_SERVER_BASELINE.md`. The package skeleton and the machine-readable baseline are in place. The parser, rule loader, evaluator, and reporter are planned components that have not yet been implemented.

**Future scope (V2): Cisco IOS.** Cisco IOS support is planned for V2 only. Its parser, policy, and YAML rule schema will be designed after V1 works. Do not present Cisco IOS features as implemented, and do not add V2 code to V1 tasks unless a maintainer asks for it.

Read these documents before you start:

- [`README.md`](README.md) for the project overview.
- [`docs/PROJECT_BLUEPRINT.md`](docs/PROJECT_BLUEPRINT.md) for the architecture, design principles, and testing strategy.
- [`docs/LINUX_SERVER_BASELINE.md`](docs/LINUX_SERVER_BASELINE.md) for the V1 rules and their rationale.
- [`docs/FUTURE_ENHANCEMENTS.md`](docs/FUTURE_ENHANCEMENTS.md) for ideas that are **not** part of current V1.

## 2. Repository Structure

```text
configguard/
├── docs/
│   ├── PROJECT_BLUEPRINT.md
│   ├── LINUX_SERVER_BASELINE.md
│   └── FUTURE_ENHANCEMENTS.md
├── src/
│   └── configguard/
│       ├── __init__.py
│       ├── cli.py
│       └── rules/
│           └── linux_ssh/
│               └── baseline.yaml
├── tests/
├── pyproject.toml
├── README.md
├── LICENSE
└── CONTRIBUTING.md
```

- **`docs/`** holds the human-readable design and policy documents: the technical blueprint, the Linux SSH security baseline, and planned future enhancements.
- **`src/configguard/`** holds the Python package. The package uses a `src/` layout. `src/configguard/rules/linux_ssh/baseline.yaml` is the machine-readable V1 baseline and must stay consistent with `docs/LINUX_SERVER_BASELINE.md`. Cisco IOS rule files will live under `src/configguard/rules/cisco_ios/` when V2 work begins.
- **`tests/`** is the test directory configured in `pyproject.toml` (`testpaths = ["tests"]`). Add automated tests here as functionality lands. Keep safe sample configuration fixtures under `tests/fixtures/`. The directory is created when the first tests or fixtures are added.
- **`pyproject.toml`** defines the package metadata, dependencies, optional `dev` dependencies, pytest settings, Ruff settings, and package data.
- **`README.md`** gives the project overview, scope, and links to the documentation.
- **`LICENSE`** contains the project licence.

## 3. Development Setup

ConfigGuard requires **Python 3.10 or newer** (`requires-python = ">=3.10"` in `pyproject.toml`).

The project uses these packages:

- **PyYAML (`>=6.0`):** loads the YAML security rules at runtime.
- **pytest (`>=8.0`, dev extra):** runs automated tests.
- **Ruff (`>=0.5`, dev extra):** checks code quality and lint rules.

Set up a local environment from the repository root:

```bash
python -m venv .venv
```

Activate the virtual environment with the command for your shell:

**Linux / macOS:**

```bash
source .venv/bin/activate
```

**Windows PowerShell:**

```powershell
.\.venv\Scripts\Activate.ps1
```

**Windows Command Prompt:**

```bat
call .\.venv\Scripts\activate.bat
```

Then install the project and its development dependencies:

```bash
python -m pip install -e ".[dev]"
```

Check that the tools are available:

```bash
ruff --version
pytest --version
```

## 4. Contribution Workflow

1. Read the relevant project documentation before you start, especially the blueprint and the Linux SSH baseline.
2. Check existing issues and pull requests before opening a new issue, so you do not duplicate work.
3. Claim or discuss an issue with a maintainer before beginning work. Wait for the issue to be assigned to you.
4. Create a separate branch for your change, for example `docs/update-readme` or `feat/parser-skeleton`.
5. Keep each pull request focused on its assigned issue. Do not mix unrelated refactoring, documentation, or V2 work into the same pull request.
6. Open a pull request that references the issue it closes.

## 5. Code Quality and Testing

- Follow the existing Python project conventions and keep changes small and readable.
- Use Ruff for linting. Run it from the repository root:

  ```bash
  ruff check .
  ```

  Ruff is configured in `pyproject.toml` with target Python 3.10, a line length of 100, and the `E`, `F`, `I`, and `UP` rule sets.
- Use pytest for automated tests. Run the test suite from the repository root:

  ```bash
  pytest
  ```

  pytest is configured to look in `tests/` and to use the `-ra` summary option. The test suite is still being established. Note that "no tests collected" is not a successful test run; once the initial smoke test is merged, pytest should discover and execute it.
- Include relevant tests when you add or change functionality. Cover positive cases, negative cases, missing or invalid input, and edge cases such as duplicate directives or unsupported syntax where they apply.
- Do not add new dependencies unless a clear requirement justifies them and a maintainer agrees.
- Automated tests and code-quality checks are planned to run through GitHub Actions once a workflow is configured. Run the commands locally before you open a pull request.

## 6. Documentation and Security Rule Contributions

- Keep `docs/LINUX_SERVER_BASELINE.md` and `src/configguard/rules/linux_ssh/baseline.yaml` consistent whenever a rule changes.
- New security rules must include a clear rationale, stated assumptions, detection conditions, and remediation guidance. Follow the rule design principles in `docs/PROJECT_BLUEPRINT.md`.
- Use synthetic configuration examples and fixtures only. Do not include real usernames, passwords, private keys, production server details, or other secrets.
- Never commit real credentials, private keys, `.env` files, or production configuration secrets.
- Be honest about parser limitations. Do not describe planned or unsupported behaviour as already implemented.
- Keep report wording evidence-based. Do not claim that a server is secure or compromised based on a single rule.

## 7. Pull Request Guidelines

- Write a clear, descriptive PR title, for example `docs: add CONTRIBUTING.md` or `feat: add OpenSSH parser skeleton`.
- Explain what changed, why it changed, and how you checked it.
- Reference the related issue in the PR description, for example `Closes #6`.
- List the checks you ran, such as `ruff check .` and `pytest`, and note anything you could not run.
- Keep documentation, tests, and code changes in the same PR when they belong to the same issue.
- Respond to review feedback and push updates to the same branch.
- Do not merge your own pull request. Wait for maintainer approval.
