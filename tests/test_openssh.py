from configguard.openssh import Directive, ParseWarning, parse_openssh


def test_preserves_order_duplicate_directives_and_source():
    parsed = parse_openssh(
        '# sample\r\n\r\n  PermitRootLogin=no\r\n\tpermitrootlogin YES # later\r\n'
        'PasswordAuthentication = "no"\r\nPort 22\r\nPubkeyAuthentication yes\r\n',
        source="sshd_config",
    )

    assert parsed.source == "sshd_config"
    assert parsed.directives == (
        Directive("permitrootlogin", "no", 3, None),
        Directive("permitrootlogin", "YES", 4, None),
        Directive("passwordauthentication", "no", 5, None),
        Directive("pubkeyauthentication", "yes", 7, None),
    )
    assert parsed.warnings == (ParseWarning(4, "Duplicate directive: permitrootlogin"),)


def test_preserves_match_context_without_following_includes():
    parsed = parse_openssh(
        "PermitEmptyPasswords no\n"
        "Include sshd_config.d/*.conf\n"
        "Match User guest\n"
        "  PermitEmptyPasswords yes\n"
        "Match all\n"
        "  PermitEmptyPasswords no\n",
        source="sshd_config",
    )

    assert parsed.directives == (
        Directive("permitemptypasswords", "no", 1, None),
        Directive("permitemptypasswords", "yes", 4, 3),
        Directive("permitemptypasswords", "no", 6, 5),
    )
    assert parsed.warnings == (
        ParseWarning(2, "Include files are not read"),
        ParseWarning(3, "Match conditions are not evaluated"),
        ParseWarning(5, "Match conditions are not evaluated"),
    )


def test_invalid_baseline_syntax_is_not_recorded_as_a_value():
    parsed = parse_openssh(
        'PasswordAuthentication\nPubkeyAuthentication yes no\nPermitRootLogin "no\n',
        source="sshd_config",
    )

    assert parsed.directives == ()
    assert [warning.line for warning in parsed.warnings] == [1, 2, 3]
