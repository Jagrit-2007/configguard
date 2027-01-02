# OpenSSH configuration fixtures

Synthetic `sshd_config` samples for the ConfigGuard V1 parser and rule evaluator.
Every file is hand-written test data. None of it was copied from a real server,
and none of it should be deployed.

The four rules exercised here come from
`src/configguard/rules/linux_ssh/baseline.yaml` (`CG-LINUX-BASELINE-001`):

| Rule | Directive | Passes when |
| --- | --- | --- |
| SSH-001 | `PermitRootLogin` | `no` |
| SSH-002 | `PermitEmptyPasswords` | `no` |
| SSH-003 | `PasswordAuthentication` | `no` |
| SSH-004 | `PubkeyAuthentication` | `yes` |

## Files

### `baseline_compliant_sshd_config`

A small, realistic hardened server configuration. All four directives are
present with the passing value, so SSH-001 to SSH-004 should all pass and the
file should produce no findings.

Directives present: `Port`, `AddressFamily`, `ListenAddress`,
`PermitRootLogin`, `PermitEmptyPasswords`, `PasswordAuthentication`,
`PubkeyAuthentication`, `AuthorizedKeysFile`, `KbdInteractiveAuthentication`,
`UsePAM`, `X11Forwarding`, `AllowTcpForwarding`, `MaxAuthTries`,
`ClientAliveInterval`, `ClientAliveCountMax`.

### `multiple_findings_sshd_config`

One failing value for each of the four rules: root login allowed, empty
passwords allowed, password auth allowed, public-key auth disabled. This is the
fixture to use when checking that findings are reported separately and are not
collapsed into a single result.

### `comments_and_whitespace_sshd_config`

The same passing values as the compliant baseline, written the way real files
are written: full-line comments, an indented comment, a commented-out
`ListenAddress`, tab and multi-space separators, an indented directive, and a
trailing-whitespace line. It also contains two comments that mention directives
(`# PermitRootLogin yes`, `#PasswordAuthentication yes`) which must not be read
as configuration. All four rules should pass; a finding here means the parser
is reading comments.

### `missing_directives_sshd_config`

`PermitRootLogin` and `PasswordAuthentication` are absent, so SSH-001 and
SSH-003 should report `NOT EVALUATED` per `missing_directive_outcome` in the
baseline. SSH-002 and SSH-004 are present and pass.

### `duplicate_directives_sshd_config`

`PermitRootLogin`, `PasswordAuthentication` and `PubkeyAuthentication` each
appear twice with conflicting values. OpenSSH uses the **first** obtained value
for each keyword, so the effective configuration here is the passing one, and a
parser that keeps the last value would report a finding that does not exist.
Treat this file as the regression case for directive precedence, and as the
case where a duplicate should be surfaced to the reviewer rather than silently
resolved.

### `include_and_match_sshd_config`

A passing top-level configuration followed by `Include /etc/ssh/sshd_config.d/*.conf`
and three `Match` blocks (`Match User git`, `Match Address 192.0.2.0/24`,
`Match all`).

Expected handling for V1:

- The four top-level directives are visible and pass.
- The `Include` target is outside the analysed file, so the effective value
  cannot be established from this file alone: report `REVIEW`, not a pass, when
  the included directory could override a directive.
- `Match` blocks are conditional and only apply to matching connections. A
  file-only parser cannot say whether they take effect, so settings inside them
  are `REVIEW` rather than pass or finding.

## Adding a fixture

Keep the file name in the `*_sshd_config` shape, start it with a comment saying
what it demonstrates, and add a section to this README covering which rules
should pass, which should produce findings, and which should come back as
`REVIEW` or `NOT EVALUATED`. Fixtures are test data only: no real hostnames,
addresses, keys or credentials.
