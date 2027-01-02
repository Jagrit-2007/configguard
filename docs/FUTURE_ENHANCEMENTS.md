# ConfigGuard — Future Enhancements

**Document status:** Planned ideas; not part of the current V1 implementation  
**Current software package version:** `0.1.0`  
**Applies to:** ConfigGuard V1 (Linux OpenSSH) and potential later releases

This document records ideas that may be considered after the first Linux OpenSSH audit workflow is implemented and working. These items are intentionally kept separate from the current V1 scope so that the initial implementation remains focused and achievable.

---

## 1. Interactive Remediation-Prerequisite Assessment

### 1.1 Purpose

The current V1 design checks the supplied OpenSSH configuration file against the built-in Linux SSH baseline. Some remediation procedures also depend on facts that cannot be established from `sshd_config` alone.

For example, before an administrator disables direct root SSH login, they should confirm that a named, non-root administrator account exists, has the required privileges, can establish a working SSH session, and that a recovery path is available.

A future interactive assessment could guide the administrator through these prerequisites instead of only displaying them as a checklist.

### 1.2 Proposed user experience

When a rule produces a `FINDING`, ConfigGuard could display the remediation prerequisites associated with that rule and ask the administrator relevant Yes/No/Not sure questions.

Example for `SSH-001 — PermitRootLogin`:

1. Does a named, non-root administrator account exist?
2. Does that account have the administrative privileges it needs?
3. Has a fresh SSH login using that account been successfully tested?
4. Is an alternative recovery method available, such as console or out-of-band access?

The questions must be specific to the finding and its remediation. ConfigGuard should not ask unrelated questions or repeat the same prerequisite unnecessarily.

### 1.3 Proposed readiness outcomes

The answers would determine whether ConfigGuard can present remediation as ready to review, blocked, or still requiring confirmation.

| Proposed outcome | Meaning |
|---|---|
| `USER_CONFIRMED` | The user answered Yes to all required prerequisite questions. This is self-reported confirmation, not independent technical verification by ConfigGuard. |
| `BLOCKED` | The user answered No to at least one required prerequisite. ConfigGuard should explain what needs attention before the change is attempted. |
| `NEEDS_CONFIRMATION` | One or more answers are Not sure or unanswered. The prerequisite has not been confirmed. |

These are proposed remediation-readiness outcomes. They are separate from the existing rule-evaluation outcomes: `PASS`, `FINDING`, `REVIEW`, and `NOT EVALUATED`.

A user's Yes answer must never change a rule's audit result. For example, if `PermitRootLogin yes` conflicts with the baseline, the rule remains `FINDING` even when all remediation prerequisites are user-confirmed.

### 1.4 Possible YAML representation

The current YAML can store prerequisites as explanatory text. If an interactive assessment is implemented later, the rule schema may be extended to represent questions as structured data.

Illustrative future format only:

```yaml
remediation:
  prerequisites:
    - id: non_root_admin_exists
      question: "Does a named non-root administrator account exist?"
      required_answer: yes

    - id: admin_privileges_confirmed
      question: "Does the account have the administrative privileges it needs?"
      required_answer: yes

    - id: ssh_login_tested
      question: "Has a fresh SSH login using this account been tested successfully?"
      required_answer: yes

    - id: recovery_access_available
      question: "Is an alternative recovery method available?"
      required_answer: yes
```

This is not the approved current YAML schema. Do not add this format to the active V1 rule pack until the feature is designed, reviewed, and tested.

### 1.5 Important trust and safety limitation

Answers supplied by a user are self-reported. ConfigGuard cannot describe a prerequisite as independently verified merely because the user selected Yes.

The interface and reports must make this distinction clear. The tool should record that the user confirmed the prerequisite, not claim that it inspected the Linux account, verified the privileges, checked the key, or tested an SSH login.

### 1.6 Rule-specific questions

Questions should be attached to the relevant remediation, not asked as one universal questionnaire for every finding.

Examples:

- Before changing `PermitRootLogin`, ask about a working named non-root administrator and recovery access.
- Before disabling `PasswordAuthentication`, ask whether each required administrator has a working alternative authentication method, whether public-key access has been tested, and whether keyboard-interactive authentication is required.
- For other rules, ask only the prerequisites that are genuinely relevant to their recommended change.

### 1.7 No automatic remediation

Even if every prerequisite is user-confirmed, ConfigGuard will only present the recommended manual steps. It will not:

- Create or delete users.
- Change group membership or grant privileges.
- Generate or install SSH keys.
- Edit SSH configuration files.
- Restart or reload SSH services.
- Apply changes to a live system.

The administrator remains responsible for reviewing and applying changes.

---

## 2. Optional Local System Inspection

A later enhancement could investigate whether selected prerequisites can be checked automatically when ConfigGuard is running on the same Linux host whose SSH configuration is being audited.

Potential areas for research include:

- Whether a named local account exists.
- Whether the account belongs to relevant administrative groups or has applicable sudo permissions.
- Whether expected `authorized_keys` files are present and have appropriate ownership and permissions.

This would require a separately designed local-inspection mode, careful permission handling, clear target-host identity, and tests. Inspecting the machine where ConfigGuard runs must not be confused with inspecting a configuration file that belongs to another host.

Local inspection must not automatically escalate privileges. If information is unavailable because of permissions or system configuration, ConfigGuard must report that limitation rather than guess.

This feature is **not part of current V1** and should only be considered after the basic file-based audit is reliable.

---

## 3. Live Validation — Future Research Only

A future feature could help administrators validate selected changes on a system they explicitly control. Possible checks may include SSH configuration syntax validation and a user-performed test of a fresh administrative SSH connection.

This requires separate scope, consent, security, and operational-risk decisions. It must not be implied that the current offline auditor performs live validation.

For current V1, ConfigGuard may display manual validation instructions, but the administrator performs the checks outside the application.

---

## 4. Development Priority

The order of work should remain:

1. Complete the current V1 file-based Linux OpenSSH audit workflow.
2. Test the input reader, OpenSSH parser, YAML rule loader, evaluator, and terminal reporting.
3. Verify that findings and remediation guidance accurately reflect the Linux SSH baseline.
4. Once a working end-to-end audit exists, review this document and decide whether to design the interactive prerequisite assessment.
5. Consider local system inspection or live validation only after a separate requirements and safety review.

Do not delay the first working V1 audit by implementing these future enhancements early.

---

## 5. Current Scope Reminder

The current V1 remains an offline, read-only audit of a user-supplied Linux OpenSSH configuration file against one built-in, documented baseline.

Current V1 includes:

- Supported OpenSSH configuration parsing.
- The four initial documented SSH baseline rules.
- Rule outcomes: `PASS`, `FINDING`, `REVIEW`, and `NOT EVALUATED`.
- Explanations, remediation prerequisites, manual steps, validation instructions, and rollback guidance.
- Terminal reporting as the first reporting milestone.

Current V1 does **not** include:

- Interactive Yes/No prerequisite questionnaires.
- Automatic inspection of local users, privileges, or authorised-key files.
- Live SSH login testing.
- Automatic remediation or privilege escalation.
- Cisco IOS auditing; Cisco remains a later V2 platform with its own separately designed policy, rules, and parser.

**Project principle:** Build and verify the smallest reliable Linux SSH auditor first. Add guided prerequisite assessment only after that working foundation exists and its requirements are properly reviewed.
