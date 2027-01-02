import pytest

from configguard.baseline import BaselineError, _validate, load_linux_ssh_baseline


def test_loads_bundled_baseline_with_text_values():
    baseline = load_linux_ssh_baseline()

    assert baseline["platform"] == "linux_ssh"
    assert {rule["id"]: rule["expected"] for rule in baseline["rules"]} == {
        "SSH-001": "no",
        "SSH-002": "no",
        "SSH-003": "no",
        "SSH-004": "yes",
    }


def test_rejects_duplicate_rule_ids():
    baseline = load_linux_ssh_baseline()
    baseline["rules"].append(baseline["rules"][0])

    with pytest.raises(BaselineError, match="repeats rule ID SSH-001"):
        _validate(baseline)


def test_rejects_yaml_boolean_in_place_of_expected_text():
    baseline = load_linux_ssh_baseline()
    baseline["rules"][0]["expected"] = False

    with pytest.raises(BaselineError, match="expected must be nonempty text"):
        _validate(baseline)


def test_rejects_overlapping_case_insensitive_outcomes():
    baseline = load_linux_ssh_baseline()
    baseline["rules"][0]["detection_condition"]["finding_when"].append("NO")

    with pytest.raises(BaselineError, match="inconsistent outcomes"):
        _validate(baseline)
