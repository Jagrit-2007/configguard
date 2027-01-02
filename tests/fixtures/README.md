# OpenSSH test fixtures

Synthetic `sshd_config` samples for the parser and rule evaluator that are still to be written. They contain no real hosts, users or keys. The Include and Match sample uses a made-up user and a documentation address range (RFC 5737). Several samples are deliberately insecure: do not copy them to a server.

The rules are in `src/configguard/rules/linux_ssh/baseline.yaml`:

| Rule | Directive | Expected |
| --- | --- | --- |
| SSH-001 | `PermitRootLogin` | `no` |
| SSH-002 | `PermitEmptyPasswords` | `no` |
| SSH-003 | `PasswordAuthentication` | `no` |
| SSH-004 | `PubkeyAuthentication` | `yes` |

## Expected outcomes

| File | SSH-001 | SSH-002 | SSH-003 | SSH-004 |
| --- | --- | --- | --- | --- |
| `baseline_compliant_sshd_config` | PASS | PASS | PASS | PASS |
| `multiple_findings_sshd_config` | FINDING | FINDING | FINDING | FINDING |
| `comments_and_whitespace_sshd_config` | PASS | PASS | PASS | PASS |
| `missing_directives_sshd_config` | PASS | NOT EVALUATED | NOT EVALUATED | PASS |
| `duplicate_directives_sshd_config` | REVIEW | PASS | REVIEW | REVIEW |
| `include_and_match_sshd_config` | REVIEW | REVIEW | REVIEW | REVIEW |

The REVIEW cells follow `docs/PROJECT_BLUEPRINT.md`: the first parser must not report a confident `PASS` when duplicates, `Include` or `Match` leave the effective value unresolved.

## What each file shows

### `baseline_compliant_sshd_config`

All four directives, each once, with the expected value. Also `Port`, `AddressFamily`, `LoginGraceTime`, `MaxAuthTries`, `X11Forwarding` and `PrintMotd`, which no rule checks.

### `multiple_findings_sshd_config`

All four directives with conflicting values (`yes`, `yes`, `yes`, `no` in rule order), plus `Port` and `X11Forwarding`.

### `comments_and_whitespace_sshd_config`

All four directives with compliant values, written with leading spaces and tabs, a tab or `=` between keyword and value, a lower-case keyword, and trailing spaces. The two commented-out `yes` lines must be ignored. `Port`, `MaxAuthTries` (with a comment after its value) and `X11Forwarding` are also present.

### `missing_directives_sshd_config`

Only `PermitRootLogin` and `PubkeyAuthentication` of the four, plus `Port` and `X11Forwarding`. The two absent rules are NOT EVALUATED, even though `sshd` has built-in defaults for them.

### `duplicate_directives_sshd_config`

`PermitRootLogin` (`no` then `yes`), `PasswordAuthentication` (`yes` then `no`), `PubkeyAuthentication` (`yes` twice) and one `PermitEmptyPasswords no`. OpenSSH uses the first value, so the effective values are `no`, `yes`, `yes` and `no`. A parser that implements this precedence could report SSH-001 PASS, SSH-003 FINDING and SSH-004 PASS. Until then, the repeated directives are REVIEW.

### `include_and_match_sshd_config`

All four directives in the global section with compliant values, after an `Include`. Two `Match` blocks then change `PasswordAuthentication` for one user and `PermitRootLogin` for one address range. An included file could override any global value, so all four rules are REVIEW.

The `Include` points at `/etc/ssh/configguard-fixture.d/`, a directory no OpenSSH package creates. It must be empty or absent when the fixture is checked with `sshd`, otherwise the values below can differ.

## Checking the `Match` blocks with `sshd`

`sshd -T` alone prints the global values only. Pass connection parameters with `-C` to evaluate the `Match` blocks. From the repository root, in a throwaway container:

```bash
docker run --rm -v "$PWD/tests/fixtures:/fixtures:ro" ubuntu:24.04 bash -c '
  apt-get update -qq && apt-get install -y -qq openssh-server >/dev/null
  mkdir -p /run/sshd && ssh-keygen -A >/dev/null
  test ! -e /etc/ssh/configguard-fixture.d || exit 1
  for c in "" \
    user=example-admin,host=client.example.invalid,addr=198.51.100.7 \
    user=example-backup,host=client.example.invalid,addr=198.51.100.7 \
    user=example-admin,host=client.example.invalid,addr=192.0.2.10; do
    echo "== ${c:-global}"
    /usr/sbin/sshd -T -f /fixtures/include_and_match_sshd_config ${c:+-C "$c"} |
      grep -Ei "^(permitrootlogin|permitemptypasswords|passwordauthentication|pubkeyauthentication) "
  done'
```

With OpenSSH 9.6p1:

| Connection | `permitrootlogin` | `passwordauthentication` |
| --- | --- | --- |
| none (global) | `no` | `no` |
| neither block matches | `no` | `no` |
| user `example-backup` | `no` | `yes` |
| address `192.0.2.10` | `without-password` | `no` |

`without-password` is how `sshd` prints `prohibit-password`. In all four, `permitemptypasswords` is `no` and `pubkeyauthentication` is `yes`.
