# ConfigGuard Linux Server Baseline v1

**Document ID:** `CG-LINUX-BASELINE-001`  
**Version:** `0.1-draft`  
**Status:** Proposed baseline for ConfigGuard V1; rules require implementation and testing  
**Platform:** Linux OpenSSH server  
**Initial input:** A user-supplied OpenSSH server configuration file, beginning with `sshd_config`  
**Machine-readable rules:** [`../src/configguard/rules/linux_ssh/baseline.yaml`](../src/configguard/rules/linux_ssh/baseline.yaml)

---

## 1. Purpose

This document defines the proposed built-in security baseline that ConfigGuard V1 will use when auditing supported Linux OpenSSH server configuration files.

The baseline gives ConfigGuard a documented set of expectations against which it can evaluate settings. It is an opinionated starting point for a general-purpose Linux server that is administered remotely. It is not a universal definition of a secure Linux system, a certification, or a replacement for an organisation's own security policy.

ConfigGuard will analyse configuration files supplied by the user. It will work offline and perform read-only analysis. It will report findings and recommend manual remediation; it will not change the source file or administer the live system.

## 2. Scope

The first baseline focuses on four OpenSSH server directives:

| Rule ID | Directive | Baseline expectation | Initial severity |
|---|---|---|---|
| `SSH-001` | `PermitRootLogin` | `no` | High |
| `SSH-002` | `PermitEmptyPasswords` | `no` | Medium |
| `SSH-003` | `PasswordAuthentication` | `no` | Medium |
| `SSH-004` | `PubkeyAuthentication` | `yes` | Medium |

These expectations form a public-key-oriented administrative access baseline. They are not presented as requirements that suit every Linux server or every organisation. An administrator should review the assumptions and operational requirements before applying a recommendation.

### 2.1 What is in scope

- A user-supplied OpenSSH server configuration file, initially `sshd_config`.
- The four directives listed in this document, within the syntax and context that the V1 parser explicitly supports.
- Rule results, explanations, and manual remediation guidance.

### 2.2 What is not in scope for the initial baseline

- Connecting to a live SSH server or testing a live login.
- Checking local accounts, group membership, `sudo` privileges, password state, or authorised-key contents.
- Creating users, changing privileges, generating or installing keys, or changing file permissions.
- Editing configuration files, restarting services, or applying remediation automatically.
- Fully resolving every `Include` file or every conditional `Match` block in the initial parser.
- Claiming compliance with CIS, NIST, or another external benchmark.
- Proving that a server is completely secure.

## 3. Intended environment and assumptions

This baseline assumes:

1. The target is a general-purpose Linux server running OpenSSH, rather than a specialised appliance or a system with a documented exception.
2. SSH remote administration is required.
3. Administrators are expected to use named, non-root accounts.
4. Those accounts have only the administrative privileges they require.
5. Public-key authentication is the intended SSH authentication method for the baseline.
6. An administrator can test an alternative access path, such as a console or out-of-band management path, before applying changes that could affect remote access.

An organisation may have legitimate requirements that differ from these assumptions. A finding means that a supported, observed configuration value conflicts with this baseline. It does not by itself prove that the server is compromised or insecure in every environment.

## 4. How ConfigGuard evaluates this baseline

The intended V1 flow is:

1. The user selects the OpenSSH audit mode and supplies a configuration-file path.
2. The CLI checks the input path and reports missing, invalid, or unreadable files.
3. The file reader reads the supplied file without modifying it.
4. The OpenSSH parser extracts supported directives, values, source line numbers, and relevant context.
5. The rule loader reads and validates the Linux SSH rules from `baseline.yaml`.
6. The evaluator compares the parsed configuration with the corresponding rule conditions.
7. The reporter displays the results and the remediation guidance associated with each finding.

The parser reports what it can establish from the supplied file. The baseline provides the expectations. The evaluator combines those two inputs; the parser itself does not decide whether a setting is secure.

### 4.1 Evaluation outcomes

Each rule evaluation uses one of these outcomes:

| Outcome | Meaning |
|---|---|
| `PASS` | The supported configuration evidence satisfies this specific rule. |
| `FINDING` | A supported, explicitly observed value conflicts with the baseline expectation. |
| `REVIEW` | The result is ambiguous, context-dependent, or affected by syntax the initial parser cannot safely interpret. Human review is required. |
| `NOT EVALUATED` | The rule could not be evaluated from the supplied file and the parser's supported scope. |

A `PASS` applies only to the individual rule. It does not mean the entire SSH service or Linux server is secure.

### 4.2 Missing directives

A missing directive must not automatically be reported as `PASS`. Defaults can vary with OpenSSH versions, distribution packaging, included files, and configuration context. In the initial baseline, a missing directive is `NOT EVALUATED` unless a future, documented implementation can reliably determine its effective value for the supported environment.

### 4.3 Includes, Match blocks, and directive order

OpenSSH supports `Include` directives and conditional `Match` blocks. The initial parser will not claim complete evaluation of included files or conditional settings unless that support is implemented and tested.

OpenSSH generally uses the first obtained value for most directives. Therefore, the parser must preserve directive order and must not assume that the last occurrence wins. When duplicate directives, included snippets, or conditional sections make a result uncertain, ConfigGuard should report `REVIEW` or `NOT EVALUATED` rather than produce an overconfident result.

### 4.4 What file-only evidence cannot prove

A configuration-file audit cannot establish whether:

- A named administrator account exists.
- The account has the required administrative privileges.
- The account has a correctly installed and authorised public key.
- A remote SSH login actually succeeds.
- The live daemon is using exactly the file supplied for analysis.

The report must distinguish configuration observations from facts that require checking the live system.

## 5. Baseline rules

### SSH-001 — Direct root SSH login

**Directive:** `PermitRootLogin`  
**Expected value:** `no`  
**Initial severity:** High  
**Finding condition:** An explicitly evaluated value that permits root SSH login, including `yes`, `prohibit-password`, or `forced-commands-only`, does not meet this baseline.

**Rationale:** This baseline requires administrators to connect using named, non-root accounts instead of authenticating directly as the privileged root account. OpenSSH supports several `PermitRootLogin` modes; some modes still permit root access using selected authentication methods. The baseline deliberately requires `no`.

**Prerequisites before remediation:**

- Confirm that a named, non-root administrator account exists or can be provisioned through the operating system's normal administration process.
- Confirm that the account has the administrative privileges it requires.
- Confirm that the approved authentication method works for that account.
- Confirm that a recovery route is available before changing remote-access settings.

**Recommended manual remediation:**

1. Identify an authorised named, non-root administrator account. If one does not exist, arrange account creation through the system administrator's normal process; ConfigGuard does not create accounts.
2. Grant only the administrative privileges required by that account and verify that they work.
3. Configure and test the approved SSH authentication method for that account.
4. Open a separate SSH session using the named administrator. Keep the existing session open while testing.
5. Back up the relevant SSH configuration file and any snippets that the administrator intends to change.
6. Set `PermitRootLogin no` in the effective configuration location. Do not add a second conflicting directive without understanding OpenSSH's precedence rules.
7. Validate the configuration syntax using the distribution's documented procedure. On systems where the command is available, an administrator can run `sudo sshd -t`.
8. Apply the change using the target distribution's documented service procedure.
9. Test a new SSH connection and the required administrative operations using the named account.
10. If access fails, use the still-open session or recovery console to restore the backup and investigate the cause.

**Validation:** The intended effective setting is `PermitRootLogin no`, the configuration passes syntax validation, and the named administrator can establish a new session and perform required administrative tasks. A syntax check alone does not prove that remote login works.

**Rollback:** Restore the backed-up configuration through the existing session or recovery console, validate it, and test the required access path again.

### SSH-002 — Empty-password authentication

**Directive:** `PermitEmptyPasswords`  
**Expected value:** `no`  
**Initial severity:** Medium  
**Finding condition:** An explicitly evaluated value of `yes` conflicts with this baseline. Unsupported or ambiguous values require review rather than being silently treated as safe.

**Rationale:** When password authentication is allowed, this directive controls whether accounts with empty password strings may authenticate through that method. The baseline does not permit SSH authentication using empty passwords. The practical effect of this directive depends on the effective authentication configuration.

**Prerequisites before remediation:**

- Review whether any account or service relies on an empty password.
- Ensure affected users have an appropriate authentication method before changing access behaviour.

**Recommended manual remediation:**

1. Review account and authentication requirements. Do not assume that changing this SSH directive fixes account password hygiene.
2. Ensure that affected accounts do not depend on empty passwords and have an appropriate authentication method.
3. Back up the relevant SSH configuration file or snippet.
4. Set `PermitEmptyPasswords no` in the effective configuration location.
5. Validate the SSH configuration syntax using the target distribution's documented procedure.
6. Apply the change using the distribution's documented service procedure, if a reload or restart is required.
7. Test required administrator access while retaining a recovery route.

**Validation:** The intended effective setting is `PermitEmptyPasswords no`, syntax validation succeeds, and required administrator access continues to work.

**Rollback:** Restore the backed-up configuration through an existing session or recovery console, validate it, and investigate why the change affected access.

### SSH-003 — Password authentication

**Directive:** `PasswordAuthentication`  
**Expected value:** `no`  
**Initial severity:** Medium  
**Finding condition:** An explicitly evaluated value of `yes` conflicts with this baseline.

**Rationale:** This baseline chooses public-key-oriented SSH administration and does not permit the SSH password-authentication method. This is a baseline policy choice, not a universal claim that password authentication is unacceptable in every environment. Disabling `PasswordAuthentication` alone does not prove that all interactive or password-like authentication paths are disabled; for example, `KbdInteractiveAuthentication` is a separate directive.

**Prerequisites before remediation:**

- Identify all administrators who require SSH access.
- Confirm that each required administrator has a working, approved alternative authentication method.
- Confirm that public-key authentication is enabled where it is intended to be used.
- Review whether keyboard-interactive authentication, multi-factor authentication, or another method is required by the environment.
- Confirm administrative privileges and a recovery route.

**Recommended manual remediation:**

1. Identify the users who require remote administrative access.
2. Confirm their named accounts and required privileges.
3. Arrange authorised public keys using the organisation's approved process. Private keys must remain private.
4. Confirm that public-key authentication is permitted by the effective SSH configuration.
5. Test a new public-key SSH login for every required administrator before disabling password authentication.
6. Review keyboard-interactive and other authentication requirements separately. Do not assume this rule disables every other authentication method.
7. Back up the relevant SSH configuration file and snippets.
8. Set `PasswordAuthentication no` in the effective configuration location.
9. Validate the configuration syntax using the target distribution's documented procedure.
10. Apply the change using the distribution's documented service procedure.
11. Test a new public-key connection and the required administrative operations before closing the existing session.
12. If access fails, restore the backup through the existing session or recovery console.

**Validation:** The intended effective setting is `PasswordAuthentication no`, syntax validation succeeds, and required administrators can establish new sessions using the approved authentication method. This rule does not prove that public key is the only authentication method.

**Rollback:** Restore the backed-up configuration through an existing session or recovery console. Do not re-enable password authentication without reviewing the environment's policy and access requirements.

### SSH-004 — Public-key authentication

**Directive:** `PubkeyAuthentication`  
**Expected value:** `yes`  
**Initial severity:** Medium  
**Finding condition:** An explicitly evaluated value of `no` conflicts with this baseline.

**Rationale:** Public-key authentication is the intended administrative authentication method for this baseline. Permitting it in the daemon configuration is necessary for that access method, but it does not prove that a user's public key is installed, trusted, or working.

**Prerequisites before remediation:**

- Confirm that public-key authentication is appropriate for the server and its administrators.
- Identify the administrator accounts and public keys that should be authorised.
- Confirm an alternative access path in case the change affects remote administration.

**Recommended manual remediation:**

1. Identify the authorised administrator accounts and the public keys that should be trusted.
2. Arrange installation of the authorised public keys through the normal account-administration process. ConfigGuard does not install keys or change file permissions.
3. Verify the account's key-file location, ownership, and permissions using the target distribution's documentation.
4. Set `PubkeyAuthentication yes` in the effective configuration location.
5. Back up the relevant SSH configuration file or snippet before changing it.
6. Validate the configuration syntax using the target distribution's documented procedure.
7. Apply the change using the distribution's documented service procedure.
8. Test a new SSH connection using an authorised key before closing the existing session.
9. If the connection fails, use the existing session or recovery console to restore the backup and investigate key placement, permissions, account status, and other authentication settings.

**Validation:** The intended effective setting is `PubkeyAuthentication yes` and a required administrator can successfully authenticate with an authorised public key. ConfigGuard's file-only audit can check the directive but cannot independently prove that the login succeeds.

**Rollback:** Restore the backed-up configuration through an existing session or recovery console if the change disrupts required access.

## 6. Remediation and privilege boundary

ConfigGuard provides recommendations; an administrator decides whether and when to apply them.

- Running ConfigGuard must not require `sudo` by default.
- ConfigGuard reads only files that the current user has permission to read.
- If a supplied file is unreadable, ConfigGuard reports a permission error. It must not automatically request elevated privileges or retry through privilege escalation.
- Applying SSH changes, validating the live daemon configuration, or managing the SSH service may require administrator privileges. Those actions are performed manually by the system administrator, outside ConfigGuard.
- Remediation instructions must warn about remote lockout risks when a change can affect SSH access.

## 7. Report wording

ConfigGuard should use careful, evidence-based language:

- Prefer: **"This setting conflicts with the ConfigGuard Linux Server Baseline v1."**
- Avoid: **"The server is hacked"** or **"The server is completely insecure."**
- Prefer: **"No findings were detected by the rules that could be evaluated."**
- Avoid: **"The server is secure."**
- Identify when a check is incomplete because of a missing directive, an included file, a conditional section, duplicate directives, unsupported syntax, or missing environmental information.
- Present remediation as advice for an administrator to review and apply. Do not describe manual recommendations as automatic actions performed by ConfigGuard.

## 8. References

Rule behaviour and remediation procedures must be checked against the OpenSSH version and Linux distribution that ConfigGuard claims to support. Initial references:

- [OpenBSD `sshd_config(5)` manual](https://man.openbsd.org/sshd_config) — OpenSSH directive semantics, accepted values, defaults, `Include`, `Match`, authentication methods, and configuration precedence.
- [Ubuntu Server: OpenSSH](https://ubuntu.com/server/docs/service-openssh/) — Ubuntu configuration files and snippets, syntax validation, service operation, and cautions about losing remote access.

These references are starting points, not a claim that every Linux distribution behaves identically. Before a rule is marked stable, maintainers must verify its behaviour for the supported OpenSSH versions and distributions.

## 9. Review and maintenance

This document is a proposed baseline. Before marking it stable, maintainers should:

1. Review the rationale, assumptions, and severity of every rule.
2. Verify directive semantics against the documentation for the supported OpenSSH versions and distributions.
3. Implement parser behaviour for supported syntax and explicitly report unsupported or ambiguous cases.
4. Add positive, negative, missing-value, duplicate-directive, and unsupported-context tests for every rule where applicable.
5. Review remediation for lockout and operational risks.
6. Keep this document and `src/configguard/rules/linux_ssh/baseline.yaml` consistent whenever a rule changes.

**Project principle:** ConfigGuard evaluates the supplied configuration against a documented baseline. It does not decide that one setting is universally secure in every environment, and it does not apply changes to the user's system.
