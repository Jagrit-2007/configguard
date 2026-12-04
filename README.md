# ConfigGuard

**An offline security-configuration linter for Linux and network-device configuration files.**

> Project status: Planning / initial development. The features below describe the intended first version; they should not be presented as already implemented until they are working and tested.

## What is ConfigGuard?

ConfigGuard is a Python command-line tool planned to analyse supported configuration files and identify potentially insecure settings. It will compare parsed settings against community-maintained security rules and report what was detected, why it may be risky, and what change is recommended.

The tool is designed for offline, read-only analysis of files supplied by the user. It will not connect to live hosts or network devices, inspect live traffic, or modify configuration files.

## Why are we building it?

Linux systems and network devices can continue working normally while still containing settings that introduce avoidable security risks. Finding those settings requires familiarity with platform-specific configuration syntax and security practices. ConfigGuard aims to make selected checks easier to run and easier to understand by combining automated rule evaluation with clear explanations and remediation guidance.

## Initial supported formats

- **Linux OpenSSH:** server configuration, beginning with `sshd_config`.
- **Cisco IOS:** plain-text IOS-style running configurations.

These are the initial formats, not a claim of support for every version or configuration feature. Supported syntax and rule coverage will be documented as implementation progresses.

## Planned workflow

1. The user selects a supported configuration file.
2. The matching parser reads the file and extracts settings and context.
3. The parsed settings are placed into a shared structured representation.
4. The rule engine evaluates the representation against the platform's rule pack.
5. ConfigGuard reports findings with severity, rationale, and recommended remediation.

## Planned capabilities

- Offline analysis of supported configuration files.
- Separate OpenSSH and Cisco IOS-style parsers.
- A shared configuration representation and reusable rule engine.
- Community-maintained YAML rule packs, with optional Python checks for complex logic.
- Terminal, JSON, and Markdown reports.
- Sensitive-value redaction in reports.
- GitHub Actions integration for configuration repositories.

## Initial technology stack

- Python 3.10+
- PyYAML
- Python standard library
- pytest
- Ruff
- Git and GitHub
- GitHub Actions

## Project scope and boundaries

ConfigGuard is a configuration-file linter. It is not a network scanner, penetration-testing framework, live monitoring system, or automatic hardening tool. It will not apply changes to a user's files or devices. A finding is a rule-based indication that a setting may be risky; the context and assumptions behind each rule must be documented.

## Project documentation

See [the Project Blueprint](docs/PROJECT_BLUEPRINT.md) for the detailed problem statement, goals, architecture, technology choices, rule design, roadmap, deliverables, and contribution areas.

## Development approach

The first end-to-end milestone will focus on one OpenSSH configuration file: parse selected directives, evaluate a small number of tested rules, and produce a terminal report. Once that workflow is understood and stable, development will expand the SSH rule pack and then add the Cisco IOS-style parser and rule pack.

## Contributions

Contribution instructions, rule-writing guidance, supported-syntax notes, and issue templates will be added as the repository is prepared for contributors. New security rules should include a clear rationale, assumptions, remediation guidance, and tests.
