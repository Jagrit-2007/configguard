
# ConfigGuard

**Understand. Detect. Secure.**

An offline security-configuration linter for Linux systems and network devices.

## What is ConfigGuard?

ConfigGuard is a Python-based command-line tool designed to audit configuration files against documented, platform-specific security baselines.

It identifies potentially risky configuration settings, explains their security implications, and provides detailed remediation guidance.

ConfigGuard performs offline, read-only analysis of user-supplied configuration files. It does not connect to live systems or automatically modify configurations.

## Project Versions

ConfigGuard is planned in two platform-focused versions.

### Version 1 – Linux OpenSSH Security Auditor

The first version focuses on Linux OpenSSH server configuration files, beginning with `sshd_config`.

It uses a built-in Linux SSH security baseline containing documented rules, evaluation conditions, and step-by-step remediation guidance.

**Status:** Active development.

### Version 2 – Cisco IOS Security Auditor

The second version will extend ConfigGuard to Cisco IOS-style network-device configuration files.

It will introduce a separate Cisco IOS parser, security baseline, YAML rule pack, and remediation guidance.

**Status:** Planned.

## How It Works

Each version follows its own platform-specific audit pipeline:

1. Accept and validate the supplied configuration file.
2. Parse the file using the appropriate platform parser.
3. Convert extracted settings into a structured representation.
4. Load the corresponding platform security rules.
5. Evaluate the configuration against those rules.
6. Generate findings and remediation guidance.
7. Present the audit results.

## Technology Stack

- Python 3.10+
- PyYAML
- pytest
- Ruff
- Git and GitHub
- GitHub Actions

## Project Scope

- Offline configuration-file analysis.
- Platform-specific security baselines and rule packs.
- Read-only auditing.
- Detailed manual remediation guidance.
- Terminal, JSON, and Markdown reporting as implementation progresses.

ConfigGuard is not a network scanner, penetration-testing framework,
live monitoring system, or automatic hardening tool.

## Documentation

- [Project Blueprint](docs/PROJECT_BLUEPRINT.md)
- [Linux Server Security Baseline](docs/LINUX_SERVER_BASELINE.md)

The Cisco IOS policy documentation will be added during Version 2 development.

## Development Roadmap

1. Complete the Linux OpenSSH parser and baseline.
2. Implement and test the Linux SSH evaluation pipeline.
3. Add reporting and supporting capabilities.
4. Design and implement the Cisco IOS parser and baseline.
5. Implement and test the Cisco IOS evaluation pipeline.
6. Stabilise the project and prepare releases.

## Contributions

Contribution instructions, rule-writing guidance, supported-syntax notes, and issue templates will be added as the repository is prepared for contributors. New security rules should include a clear rationale, assumptions, remediation guidance, and tests.
