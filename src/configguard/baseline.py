"""Load and validate the bundled OpenSSH security baseline."""

from importlib.resources import files
from typing import Any

import yaml


class BaselineError(ValueError):
    """The bundled baseline could not be read or has an invalid structure."""


def load_linux_ssh_baseline() -> dict[str, Any]:
    """Return a fresh copy of the built-in Linux OpenSSH baseline."""
    directory = files("configguard").joinpath("rules").joinpath("linux_ssh")
    try:
        data = yaml.safe_load(directory.joinpath("baseline.yaml").read_text(encoding="utf-8"))
    except (OSError, UnicodeError, yaml.YAMLError) as exc:
        raise BaselineError(f"Cannot load the Linux SSH baseline: {exc}") from exc

    return _validate(data)


def _require_text(data: dict, fields: tuple[str, ...], where: str) -> None:
    for field in fields:
        value = data.get(field)
        if not isinstance(value, str) or not value.strip():
            raise BaselineError(f"{where}.{field} must be nonempty text")


def _text_list(value: object, where: str) -> list[str]:
    if not isinstance(value, list) or not value or not all(
        isinstance(item, str) and item.strip() for item in value
    ):
        raise BaselineError(f"{where} must be a nonempty list of text values")
    return value


def _validate_condition(rule: dict, where: str) -> None:
    condition = rule.get("detection_condition")
    if not isinstance(condition, dict) or condition.get("match") != "directive_value":
        raise BaselineError(f"{where}.detection_condition must match a directive value")
    if type(condition.get("case_sensitive")) is not bool:
        raise BaselineError(f"{where}.detection_condition.case_sensitive must be a boolean")

    expected = rule["expected"]
    passed = _text_list(condition.get("pass_when"), f"{where}.detection_condition.pass_when")
    findings = _text_list(
        condition.get("finding_when"), f"{where}.detection_condition.finding_when"
    )
    if not condition["case_sensitive"]:
        expected = expected.casefold()
        passed = [value.casefold() for value in passed]
        findings = [value.casefold() for value in findings]
    if expected not in passed or set(passed).intersection(findings):
        raise BaselineError(f"{where}.detection_condition has inconsistent outcomes")

    if condition.get("unknown_value_outcome") != "REVIEW":
        raise BaselineError(f"{where}.detection_condition.unknown_value_outcome must be REVIEW")
    if condition.get("missing_directive_outcome") != "NOT EVALUATED":
        raise BaselineError(
            f"{where}.detection_condition.missing_directive_outcome must be NOT EVALUATED"
        )


def _validate(data: object) -> dict[str, Any]:
    if not isinstance(data, dict):
        raise BaselineError("The Linux SSH baseline must be a mapping")
    if type(data.get("schema_version")) is not int or data["schema_version"] != 1:
        raise BaselineError("The Linux SSH baseline requires schema_version 1")
    if data.get("platform") != "linux_ssh" or data.get("target_input") != "sshd_config":
        raise BaselineError("The Linux SSH baseline must target sshd_config")
    _require_text(data, ("baseline_id", "version", "status"), "baseline")

    rules = data.get("rules")
    if not isinstance(rules, list) or not rules:
        raise BaselineError("baseline.rules must be a nonempty list")
    seen: set[str] = set()
    for index, rule in enumerate(rules, start=1):
        where = f"baseline.rules[{index}]"
        if not isinstance(rule, dict):
            raise BaselineError(f"{where} must be a mapping")
        metadata = ("id", "title", "directive", "expected", "severity")
        guidance = ("rationale", "validation", "rollback")
        _require_text(rule, metadata + guidance, where)
        if rule["id"] in seen:
            raise BaselineError(f"{where} repeats rule ID {rule['id']}")
        seen.add(rule["id"])
        _validate_condition(rule, where)
        _text_list(rule.get("assumptions"), f"{where}.assumptions")
        _text_list(rule.get("references"), f"{where}.references")
        remediation = rule.get("remediation")
        if not isinstance(remediation, dict):
            raise BaselineError(f"{where}.remediation must be a mapping")
        for field in ("prerequisites", "steps"):
            _text_list(remediation.get(field), f"{where}.remediation.{field}")
    return data
