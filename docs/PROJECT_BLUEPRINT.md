# ConfigGuard — Project Blueprint and Technical Plan

**Working description:** An offline security-configuration linter for Linux systems and network devices  
**Document status:** Project planning baseline; implementation is in progress  
**Current development focus:** Version 1 — Linux OpenSSH configuration auditing  
**Future direction:** Version 2 — Cisco IOS configuration auditing, to be designed after V1  
**Primary language:** Python 3.10+

---

# 1. Executive Summary

ConfigGuard is a Python command-line tool planned to inspect supported configuration files and identify settings that conflict with a documented security baseline. It explains what was detected, why the setting may matter, and what an administrator should review or change.

The project is intended to grow in two platform-focused versions:

1. **Version 1 — Linux OpenSSH:** Audit supported SSH server configuration, beginning with `sshd_config`.
2. **Version 2 — Cisco IOS:** Add support for Cisco IOS-style configuration files after the Linux SSH implementation is working and tested.

This blueprint defines the project architecture and the current V1 approach. It does **not** define a Cisco IOS pipeline, Cisco policy, or Cisco YAML schema. Those will be designed during V2 rather than guessed in advance.

ConfigGuard is designed for offline, read-only analysis of configuration files supplied by the user. It does not log in to live systems, scan networks, inspect live traffic, create accounts, install keys, restart services, or automatically change configurations. It runs using the current user's permissions and does not require `sudo` just to perform an audit. If the supplied file is not readable, it reports a permission error instead of trying to elevate privileges.

The central idea is that ConfigGuard reads what it can reliably understand from a configuration file, compares those observations with the selected built-in policy rules, and reports the result. Where a safe change depends on facts outside the file—such as whether an administrator account exists or whether a public key login actually works—the tool must say that manual verification is required. It must not guess.

# 2. The Problem We Are Addressing

## 2.1 What is a misconfigured system?

A system can be misconfigured from a security perspective when one or more settings create avoidable exposure or conflict with the security policy intended for that environment. The system may continue working normally even though a setting introduces unnecessary risk.

For example, an SSH server may permit direct remote root login, allow an authentication method that the organisation does not intend to use, or have an authentication setting that conflicts with the intended access policy.

Whether a setting is inappropriate can depend on the machine's role and the surrounding environment. A configuration that is suitable for one system may be unsuitable for another. ConfigGuard must therefore document the assumptions behind each rule and avoid describing every policy difference as a universal vulnerability.

## 2.2 Why can this be difficult to identify?

Configuration formats have their own syntax, defaults, precedence rules, and context. Administrators need to understand which settings matter, how they interact, and what operational effects a change may have. Manual review can be slow and inconsistent, especially for students and people who are still learning system administration.

A user reviewing a configuration needs to understand:

1. Which setting deserves attention?
2. What value or state does the security baseline expect?
3. Why does that expectation exist, and under what assumptions?
4. What should be checked before changing the setting?
5. How can the change be validated, and how can it be rolled back if it causes a problem?

## 2.3 Problem statement

Linux systems rely on configuration files to control services such as remote administration. Some configuration choices can introduce security weaknesses, but identifying them requires familiarity with platform-specific syntax and security practices. There is a need for a lightweight, offline tool that can inspect selected configuration files, compare supported settings with documented security rules, explain potential concerns, and provide practical remediation guidance without changing the user's system.

# 3. Proposed Solution

ConfigGuard will provide a command-line workflow for analysing supported configuration files. For V1, the user selects the OpenSSH audit mode and supplies a path to an SSH server configuration file. ConfigGuard validates the input, reads the file, parses supported directives, loads the built-in Linux SSH baseline, evaluates the rules, and generates a report.

A result should include, where applicable:

- A unique rule identifier and short title.
- The evaluation outcome and rule severity.
- The affected directive and observed value.
- The source location, such as a line number, when available.
- A plain-English explanation of the finding.
- The baseline expectation and why it was selected.
- Assumptions or limitations relevant to the result.
- Remediation prerequisites and manual steps.
- Validation and rollback guidance.
- References to relevant documentation.

ConfigGuard is advisory. It reports what it can determine from the supplied file and explains what a human administrator must verify separately. It does not perform remediation itself.

# 4. Project Versions and Current Scope

## 4.1 Version 1 — Linux OpenSSH Security Auditor

**Target input:** Linux OpenSSH server configuration, beginning with `sshd_config`.  
**Human-readable policy:** `docs/LINUX_SERVER_BASELINE.md`  
**Machine-readable rules:** `src/configguard/rules/linux_ssh/baseline.yaml`  
**Development priority:** Current implementation focus.

V1 will use one built-in, documented Linux SSH security baseline. The initial proposed rules are:

| Rule ID | Directive | Baseline expectation | Important qualification |
|---|---|---|---|
| `SSH-001` | `PermitRootLogin` | `no` | The baseline assumes administration through named, non-root accounts. |
| `SSH-002` | `PermitEmptyPasswords` | `no` | Its practical effect depends on the effective authentication configuration. |
| `SSH-003` | `PasswordAuthentication` | `no` | This is a public-key-oriented baseline choice, not a universal requirement for every SSH environment. |
| `SSH-004` | `PubkeyAuthentication` | `yes` | This permits public-key authentication; it does not prove a user's key is installed or works. |

These are proposed baseline expectations. They must be reviewed against the supported OpenSSH versions, implemented, and tested before being described as stable checks.

The baseline assumes a general-purpose Linux server that requires SSH administration, uses named non-root administrator accounts, and intends to use public-key-oriented administration. A person applying changes must have a tested alternative access path. The assumptions and limitations are documented in `LINUX_SERVER_BASELINE.md`.

The initial parser focuses on explicitly supported directives in the supplied file. It must preserve source locations and directive order. It must not silently assume that missing directives, included files, conditional blocks, duplicate directives, or unsupported syntax have been fully evaluated. Where the effective value cannot be determined reliably, the result must reflect that limitation.

## 4.2 Version 2 — Cisco IOS Security Auditor (Future)

Cisco IOS support is a planned second platform version. It will have a separate parser, policy document, YAML rule pack, remediation guidance, and tests. Those details will be researched and designed after the V1 Linux SSH workflow is implemented and tested.

No Cisco IOS pipeline, policy, rule definitions, or implementation details are specified in this current V1-focused blueprint. Cisco-specific files do not need to be created as part of the present Linux SSH work.

## 4.3 Boundaries for the current project

The current V1 tool will not:

- Connect to or log in to a live Linux host.
- Scan networks, ports, or running services.
- Capture or inspect live network traffic.
- Exploit vulnerabilities or perform penetration testing.
- Automatically edit or apply SSH configuration changes.
- Create or delete users, change group membership, or grant privileges.
- Generate or install SSH keys.
- Restart or reload SSH services.
- Claim that a configuration is completely secure or compliant with every external standard.

The tool reads the file using the current user's permissions. It does not automatically request elevated privileges. An administrator may need appropriate privileges later when manually applying a recommended change or running an operating-system-level validation command.

# 5. How ConfigGuard Will Work — V1 Workflow

This section describes the planned Linux OpenSSH audit pipeline. It is the main end-to-end workflow that should be implemented first.

An illustrative future command is:

```bash
configguard audit --platform openssh --file ./sshd_config
```

This command is an example of the intended interface; it is not a claim that the CLI command is already implemented.

```text
USER COMMAND
    |
    v
CLI / INPUT VALIDATION
    |  - validate command and selected platform
    |  - check that the path exists and refers to a supported file
    |  - check that the current user can read the file
    v
FILE READER
    |  - read the supplied file without changing it
    |  - retain source lines and positions
    v
OPENSSH CONFIGURATION PARSER
    |  - identify supported SSH directives and values
    |  - retain line numbers and directive order
    |  - identify duplicates and unsupported/conditional content
    v
SSH CONFIGURATION MODEL
    |  - structured directives, values, context, and source locations
    |
    +-------------------------------+
    |                               |
    v                               v
LINUX SSH RULE LOADER          LINUX SSH BASELINE
    |                          baseline.yaml
    |  - load YAML              - expected values
    |  - validate structure     - rule conditions and metadata
    +----------------+--------------+
                     |
                     v
                 EVALUATOR
                     |  - compare observed configuration with rules
                     |  - consider supported rule conditions
                     |  - avoid guessing when evidence is incomplete
                     v
        PASS / FINDING / REVIEW / NOT EVALUATED
                     |
                     v
          REMEDIATION GUIDANCE
          - prerequisites to verify
          - manual recommended steps
          - validation checks
          - rollback guidance
                     |
                     v
                  REPORTER
             terminal / JSON / Markdown
```

The parser and rule loader are separate responsibilities. The parser explains what it could extract from the file. The rule loader supplies the documented expectations. The evaluator compares the two; it should not invent missing configuration values or environmental facts.

## 5.1 Stage 1 — CLI and input validation

The CLI receives the user's command and options. It validates the selected audit mode and file path. It should provide clear errors for a missing path, unsupported input, unreadable file, or invalid arguments. It must not run `sudo` or attempt privilege escalation.

## 5.2 Stage 2 — Read the supplied file

The file reader opens the file in read-only mode and makes its contents available to the parser. It should retain enough source information to connect a finding back to a line in the original file. The input is not edited.

## 5.3 Stage 3 — Parse OpenSSH directives

The OpenSSH parser identifies supported directives, values, comments, line numbers, and order. It should also identify conditions it cannot fully interpret, such as unsupported syntax, `Include` files, `Match` blocks, or ambiguous duplicates.

The first parser does not need to understand every OpenSSH feature. It must be honest about what it does not understand. For example, if the effective value depends on an included file or a conditional block that is not evaluated, the tool must not report a confident `PASS` based only on an incomplete view.

## 5.4 Stage 4 — Build a structured configuration model

The parser's output is stored in a structured representation. For V1, this model should retain at least:

- Platform and input identity.
- Directive name and observed value.
- Source line number.
- Original directive order and duplicate occurrences.
- Whether the directive was found in a supported global context or an unsupported/conditional context.
- Parser warnings or incomplete-analysis notes.

The model describes what was observed. It does not claim to know whether a Linux account exists, whether a key is installed, or whether a remote login succeeds.

`configguard.openssh.parse_openssh` records the four V1 baseline directives from text, preserving order, source line, and `Match` context. It flags duplicate directives, unsupported value syntax, `Include`, and `Match` boundaries. Assessment of effective OpenSSH settings requires a separate evaluation step.

## 5.5 Stage 5 — Load the built-in Linux SSH baseline

The rule loader reads `src/configguard/rules/linux_ssh/baseline.yaml` and validates its structure before evaluation. V1 uses one built-in, documented baseline. Users are not selecting arbitrary security policies or supplying custom rule packs in the initial scope.

The human-readable policy document explains the reason for each expectation. The YAML contains the structured information needed by the application, such as rule identifiers, expected values, matching conditions, assumptions, severity, remediation prerequisites, steps, validation, rollback, and references.

## 5.6 Stage 6 — Evaluate each rule

The evaluator compares the parsed configuration model with the loaded baseline rules. For a direct setting check, it asks whether the observed value satisfies the rule's expected value or detection condition.

The baseline determines what is expected. For example, if the baseline says `PermitRootLogin` should be `no`, an explicitly observed value of `yes` conflicts with that rule. A user does not need to separately tell ConfigGuard to turn the setting on or off for this built-in baseline.

However, some security decisions depend on environmental context or other conditions. The initial V1 evaluator must not pretend it can verify facts that are not present in the supplied configuration file. It should use rule assumptions, limitations, and manual-review notes rather than infer that an account or access method is ready.

The initial four SSH checks are direct configuration checks. Their remediation procedures can have dependencies or prerequisites, but ConfigGuard will not implement a general automatic dependency-resolution system unless a specific, testable requirement is identified later.

## 5.7 Stage 7 — Produce an evaluation result

Each rule receives one of the defined outcomes:

- **PASS:** The supported, observed configuration value satisfies that individual rule.
- **FINDING:** The supported, observed configuration value conflicts with the rule's expectation.
- **REVIEW:** Human review is needed because the rule's applicability or surrounding context cannot be decided confidently from the file alone.
- **NOT EVALUATED:** The rule cannot be evaluated using the syntax or information supported by the current implementation.

A `PASS` applies only to that particular rule. It does not mean that the entire Linux server is secure. A missing directive must not automatically become `PASS`; the initial implementation should use `NOT EVALUATED` when it cannot reliably establish the effective value.

## 5.8 Stage 8 — Attach remediation guidance

When a rule produces a finding, ConfigGuard displays the remediation guidance associated with that rule. It should distinguish between:

1. **Prerequisites:** Facts the administrator must verify before changing anything.
2. **Recommended steps:** Manual actions the administrator may take after reviewing the environment.
3. **Validation:** Checks to confirm configuration syntax and, where necessary, actual service access or behaviour.
4. **Rollback:** How to restore the previous configuration or recover access if the change causes a problem.

ConfigGuard only presents this guidance. It does not execute it.

## 5.9 Stage 9 — Generate the report

The first end-to-end milestone is a clear terminal report. JSON and Markdown reports are planned outputs that can be added after the basic pipeline is working. Reports must show the outcome, rule identifier, affected directive, observed value when available, explanation, and any limitations or manual checks relevant to the result.

# 6. How Rules, Dependencies, and Remediation Work

This is an important design principle: **the policy decides what the baseline expects; the evaluator checks what the supplied configuration shows; remediation guidance explains what a human should verify and do.** These are related, but they are not the same operation.

## 6.1 The policy decides the expected setting

For each rule, the baseline defines the intended state. A rule may expect a setting to be enabled or disabled, or it may check a more complex configuration condition. For V1, the initial rules use the expected values documented in `LINUX_SERVER_BASELINE.md` and `baseline.yaml`.

The same rule set is used for the initial V1 audit. ConfigGuard is not a general policy editor in this version. Different environments may have valid reasons to use different settings; the baseline's assumptions and exceptions must make those cases visible rather than presenting the baseline as universal.

## 6.2 The evaluator checks configuration evidence

The evaluator only compares information the parser has reliably extracted with the rule's detection logic. It must not make assumptions about facts outside the supplied file.

For example:

- Observed `PermitRootLogin yes` conflicts with the V1 expectation of `no` and can produce a `FINDING` for SSH-001.
- Observed `PermitRootLogin no` satisfies that directive check and can produce a `PASS` for SSH-001.
- If the directive is absent and the initial implementation cannot reliably establish the effective value, the result is `NOT EVALUATED`, not an automatic `PASS`.

The result is about the directive and rule being checked, not a complete security assessment of the host.

## 6.3 Some remediation steps have prerequisites outside the file

Consider `PermitRootLogin no`. Before an administrator applies this change, they should confirm that a named, non-root administrator account exists, has the necessary privileges, and can establish a working SSH session using the intended authentication method. A recovery path should also be available.

Those facts are not established by simply reading `sshd_config`. ConfigGuard cannot create the user, grant privileges, verify the account's authorised keys, or prove that the user can log in. It should therefore list these as **manual prerequisites** in the remediation guidance.

The same principle applies to `PasswordAuthentication no`: the baseline expects public-key-oriented administration, but `PubkeyAuthentication yes` only shows that the daemon permits public-key authentication. It does not prove that authorised keys are installed or that a key-based login works. The administrator must test that access path before disabling password authentication.

## 6.4 Configuration checks, manual prerequisites, and live validation are different

| Category | What it means | Can V1 verify it from `sshd_config` alone? |
|---|---|---|
| Configuration check | A supported directive has a value that can be compared with a rule. | Yes, when the syntax and context are supported. |
| Manual prerequisite | An administrator account, privilege, key, recovery path, or other condition must be confirmed before applying a change. | No, unless the fact is explicitly represented in the supplied configuration and supported by a specific check. |
| Live validation | A syntax check, fresh SSH connection, or actual administrative operation is tested after a change. | No. ConfigGuard does not connect to the live host. It can explain how the administrator can validate manually. |

This distinction prevents ConfigGuard from claiming that it has verified something it has not inspected.

## 6.5 How interdependent rules are handled in V1

Some settings are related. For example, disabling password authentication is a safer operational recommendation only after the administrator has confirmed that the intended alternative authentication method works.

For the initial V1 scope:

- Each of the four initial rules evaluates its documented configuration condition.
- Rule assumptions and remediation prerequisites explain important relationships between settings.
- The evaluator does not infer that a public key is installed or working merely because `PubkeyAuthentication yes` appears in the file.
- If the configuration contains unsupported or ambiguous information, the result is `REVIEW` or `NOT EVALUATED` as appropriate.
- A more advanced rule-dependency mechanism should only be added later if there is a clear requirement and reliable tests for it.

# 7. Policy Document and YAML Rule File

The human-readable policy and machine-readable YAML file are two representations of the same baseline, for different purposes.

## 7.1 `docs/LINUX_SERVER_BASELINE.md`

This document is for maintainers, contributors, and users. It explains:

- The baseline's purpose and intended environment.
- Assumptions and limitations.
- Each rule's expected setting and rationale.
- Why an expectation was selected.
- Cases that require review or cannot be evaluated.
- Remediation prerequisites and manual steps.
- Validation and rollback guidance.
- References to relevant OpenSSH and distribution documentation.

## 7.2 `src/configguard/rules/linux_ssh/baseline.yaml`

This file contains structured rule data for the application to load. It should include:

- Schema version and baseline metadata.
- Platform and target environment.
- Assumptions and evaluation scope.
- Supported result outcomes.
- Rule identifiers and titles.
- Directive names and expected values or detection conditions.
- Severity and rationale.
- Rule assumptions and manual prerequisites.
- Remediation steps, validation, and rollback.
- Technical references.

The YAML file is not a second independent policy. It must remain consistent with `LINUX_SERVER_BASELINE.md`. A rule should not be added to the application without a documented reason and tests.

# 8. Technical Architecture — V1 Components

The V1 implementation should keep the following responsibilities separate. The exact Python filenames can evolve, but each component should have one clear job.

## 8.1 CLI interface

Accepts the user's command, selects the audit mode and input path, and communicates errors and results.

## 8.2 Input validation and file reader

Checks the supplied path and current-user read permission. Reads the input without modifying it and reports errors without attempting automatic privilege escalation.

## 8.3 OpenSSH parser

Understands the supported SSH directives and retains values, order, line numbers, duplicates, and parser limitations. It must not silently treat unsupported syntax as understood.

## 8.4 Configuration model

Stores the parsed information in a structured form so that evaluation and reporting do not need to re-read raw text. It should retain directive, value, source location, order, and relevant context.

## 8.5 Rule loader

Loads and validates the Linux SSH YAML rule pack. It should provide understandable errors if the file is missing, malformed, or does not follow the supported schema.

## 8.6 Rule evaluator

Compares the parsed configuration representation with the loaded rule conditions and assigns the appropriate outcome. It must not invent missing values or environmental facts.

## 8.7 Remediation guidance

Presents the manual prerequisites, recommended actions, validation, and rollback information associated with a rule. It does not execute commands or make changes.

## 8.8 Finding and report model

Stores the result of each check in a consistent structure and presents it in the terminal first. JSON and Markdown report formats can be added and tested after the first vertical slice works.

# 9. Technology Stack

The initial stack is intentionally small. Dependencies should be added only when a clear requirement justifies them.

- **Python 3.10+:** CLI, file handling, parser, data model, rule loading, evaluation, and reporting.
- **PyYAML:** Reads the machine-readable Linux SSH baseline.
- **Python standard library:** File handling, command-line support, JSON, and text processing.
- **pytest:** Automated tests for parsing, rule evaluation, remediation data, and reporting.
- **Ruff:** Python linting and code-quality checks.
- **Git and GitHub:** Version control and collaboration.
- **GitHub Actions:** Planned automation for tests and code-quality checks. A ConfigGuard audit action can be considered after the local audit pipeline works reliably.

The initial V1 implementation does not require a web framework, database, cloud service, or graphical interface. It is a local command-line tool.

# 10. Security Rule Design Principles

A rule should not be added merely because a setting looks unusual. Every rule must:

1. Apply to a clearly identified platform and configuration context.
2. Explain which observed configuration condition it checks.
3. State the expected value or detection condition.
4. Explain why the condition may create risk or conflict with the baseline.
5. State assumptions, exceptions, and relevant dependencies.
6. Identify prerequisites that a human must verify before applying a change.
7. Provide practical remediation, validation, and rollback guidance where appropriate.
8. Include tests for triggering and non-triggering cases.
9. Avoid claiming that one setting proves a system is vulnerable or secure in every environment.

If a rule depends on information the tool cannot observe, that limitation must be explicit. The application must not turn an unknown condition into a confident `PASS`.

# 11. Reports and User Experience

Reports should be understandable to learners and administrators. A result should answer:

- What rule was checked?
- What setting and value were observed?
- What outcome did the rule receive?
- Why does the baseline expect a different state, if there is a finding?
- What assumptions or limitations apply?
- What should the administrator verify before changing anything?
- What manual remediation, validation, and rollback are recommended?

The terminal report is the first target. JSON is intended for structured automation, and Markdown is intended for sharing and documentation. Each format should represent the same underlying evaluation results.

A report should say, for example, **"This setting conflicts with the ConfigGuard Linux Server Baseline"**, rather than claim that the server is compromised. It should say **"No findings were detected by the rules evaluated"**, rather than claim that the server is secure.

# 12. Testing and Quality Strategy

Testing will use safe, non-production sample configuration files. Real credentials, private keys, and production configuration secrets must not be committed.

The V1 test suite should cover:

- Valid, invalid, missing, and unreadable input files.
- Comments, blank lines, supported directives, and values.
- Directive order and duplicate directives.
- Missing directives and unsupported or conditional content.
- Rules that should trigger and rules that should not trigger.
- Correct use of `PASS`, `FINDING`, `REVIEW`, and `NOT EVALUATED`.
- YAML parsing and rule-schema validation.
- Presence and consistency of remediation prerequisites, steps, validation, and rollback.
- Report consistency and clear error handling.

Every added rule needs a rationale and test fixtures. Automated tests and code-quality checks can be run through GitHub Actions once that workflow is configured.

# 13. Open-Source Contribution Areas

Contribution tasks should be labelled for the current platform and scoped to the actual implementation stage.

## 13.1 Beginner contributions

- Improve documentation and explanations.
- Create safe sample configuration fixtures.
- Add tests for existing parser or rule behaviour.
- Improve report wording and error messages.
- Add a rule using an established template, with maintainer review of its rationale and tests.

## 13.2 Intermediate contributions

- Improve supported OpenSSH parser coverage.
- Add or refine Linux SSH rules.
- Improve the rule loader and schema validation.
- Improve report output and remediation presentation.

## 13.3 Advanced contributions

- Implement complex, context-aware SSH checks where they are justified.
- Improve the internal model where real parser requirements demand it.
- Add structured output integrations if there is a clear use case.

Cisco IOS contributions should be opened and scoped when V2 work begins, not mixed into the current V1 implementation tasks.

# 14. Development Roadmap

## 14.1 Project foundation

- Maintain the project overview and this technical blueprint.
- Establish the Python package and test configuration.
- Review the Linux SSH policy and initial YAML rules.
- Define the parser, configuration model, finding, and rule-loader interfaces.
- Prepare safe test fixtures.

## 14.2 V1 — Linux OpenSSH implementation

1. Review the Linux Server Baseline policy and its initial proposed rules.
2. Implement input validation and read-only file reading.
3. Implement the OpenSSH parser for the supported directives and document its limitations.
4. Implement YAML loading and schema validation for the Linux SSH baseline.
5. Implement the evaluator and four result outcomes.
6. Build the first end-to-end path: read a sample `sshd_config`, parse it, evaluate rules, and display a terminal report.
7. Add positive, negative, missing, duplicate, and unsupported-context tests.
8. Add and test rule-specific remediation prerequisites, steps, validation, and rollback guidance.
9. Add JSON and Markdown reporting after the terminal workflow is reliable.
10. Review V1 documentation, rule coverage, and tests before calling the implementation stable.

## 14.3 V2 — Cisco IOS (Future Planning Only)

After V1 is implemented and tested, begin research for Cisco IOS configuration syntax and its security requirements. The V2 policy, YAML rule pack, parser, pipeline, and tests will be designed as a separate planning and implementation task. They are intentionally not specified in this V1-focused blueprint.

## 14.4 Supporting capabilities

Sensitive-value redaction, GitHub Actions audit integration, and other optional features should be added only when the core V1 workflow is reliable and each feature has a clear, testable requirement. They should not delay the first working Linux SSH audit path.

# 15. Project Deliverables

## 15.1 Current V1 deliverables — Linux OpenSSH

1. Python command-line application for the supported audit mode.
2. Input validation and read-only file reader.
3. OpenSSH configuration parser for documented supported syntax.
4. Shared structured configuration and finding models as required by V1.
5. Linux SSH YAML rule loader and evaluator.
6. `docs/LINUX_SERVER_BASELINE.md` human-readable policy.
7. `src/configguard/rules/linux_ssh/baseline.yaml` machine-readable rule pack.
8. Rule-specific remediation guidance with manual prerequisites, validation, and rollback.
9. Terminal reporting, followed by JSON and Markdown reporting.
10. Automated tests, safe sample fixtures, and user documentation.

## 15.2 Future V2 direction — Cisco IOS

Cisco IOS-specific parser, policy, rule pack, pipeline, tests, and remediation guidance will be defined after the V1 implementation is complete enough to provide a stable foundation. They are not current V1 deliverables.

# 16. Responsibilities of the Project Admin

The Project Admin is responsible for guiding the project from a clear initial scope to a usable and maintainable open-source tool. The role is not to know every future feature in advance. It is to understand the problem, establish a sound foundation, research unfamiliar areas, make careful technical decisions, and help contributors deliver tested improvements.

Key responsibilities include:

- Keeping V1 focused and maintaining a clear future roadmap for V2.
- Learning and documenting supported OpenSSH syntax and security rules.
- Building or guiding the first end-to-end prototype.
- Maintaining the repository structure and development workflow.
- Breaking work into issues with clear acceptance criteria.
- Reviewing pull requests for correctness, tests, documentation, and maintainability.
- Ensuring that security explanations and remediation advice are responsibly worded.
- Keeping the policy, YAML rules, implementation, and documentation consistent.
- Tracking milestones and communicating project progress.

# 17. Risks and How the Project Will Manage Them

- **OpenSSH syntax is more complex than expected:** Start with clearly defined supported syntax, use fixtures, and document limitations.
- **Context-dependent settings create false positives:** Preserve source context, document assumptions, and use `REVIEW` or `NOT EVALUATED` when needed.
- **Security recommendations are too general:** Research each rule, state its assumptions, and avoid universal vulnerability claims.
- **A remediation causes SSH lockout:** Provide prerequisites, require a tested alternate access path, include validation and rollback, and never apply changes automatically.
- **A check requires information outside the file:** State that it is a manual prerequisite or limitation; do not pretend the tool verified it.
- **Missing or duplicate directives are misinterpreted:** Preserve order and ambiguity, and test these cases explicitly.
- **A supplied file is unreadable:** Report the permission error without automatic privilege escalation.
- **The project scope grows too quickly:** Complete V1 Linux SSH before designing V2 Cisco IOS or optional features.
- **Sensitive values appear in reports or fixtures:** Use synthetic test data and document redaction limitations.

# 18. V1 Success Criteria

The Linux OpenSSH version will be considered ready for a stable initial release when:

- Users can supply supported OpenSSH configuration files for offline analysis.
- The application reads files using the current user's permissions and handles unreadable inputs clearly.
- The parser extracts documented supported directives and retains the source context needed by the rules.
- Unsupported or ambiguous content is reported rather than treated as fully evaluated.
- The Linux rule loader loads and validates the built-in YAML baseline.
- The evaluator produces the documented outcomes for supported rules.
- Findings explain the observed setting, baseline expectation, rationale, and relevant limitations.
- Remediation guidance clearly separates manual prerequisites, recommended steps, validation, and rollback.
- Terminal, JSON, and Markdown reports represent the same underlying results once each format is implemented.
- Automated tests cover input handling, parsing, rules, and reporting.
- Documentation explains what the tool can and cannot verify from a supplied configuration file.

# 19. Key Terms

- **Configuration file:** A text file containing settings that control a service or device.
- **Security baseline / policy:** The documented set of expectations used to assess supported configuration settings.
- **Rule:** A machine-readable check that defines what configuration condition is evaluated and what expectation applies.
- **Parser:** A component that reads a particular configuration format and extracts its meaning.
- **Configuration model:** The structured representation of parsed settings and their source context.
- **Rule loader:** The component that reads and validates the YAML rule pack.
- **Rule evaluator:** The component that compares parsed configuration evidence with the loaded rules.
- **Finding:** A result indicating that an observed configuration conflicts with a rule.
- **Manual prerequisite:** A condition an administrator must verify before applying remediation, but which ConfigGuard may not be able to inspect.
- **Remediation:** Recommended manual steps for addressing a finding; ConfigGuard does not execute them.
- **Validation:** Checks an administrator performs to confirm a change has the intended effect.
- **Rollback:** Steps to restore the previous configuration or recover service access.
- **Offline analysis:** Analysis of supplied files without connecting to the host or device represented by those files.
- **Linter:** A tool that checks files against defined rules and reports issues or recommendations.

---

**Project principle:** ConfigGuard compares supported configuration evidence with a documented baseline, explains the result and its limitations, and gives administrators practical guidance. It must never claim to have verified or changed something it has not actually inspected or performed.
