import xml.etree.ElementTree as ET

import pytest

from sdd.acceptance import audit
from sdd.__main__ import validate_baseline
from sdd.__main__ import test_summary as summarize_tests


def test_missing_live_evidence_is_not_success(tmp_path):
    with pytest.raises(ValueError, match="Missing live evidence"):
        audit(tmp_path)


@pytest.mark.parametrize("message", ["ModuleNotFoundError: missing", "ImportError: broken", "SyntaxError: invalid"])
def test_environment_failure_cannot_count_as_behavior_failure(message):
    report = ET.fromstring('<testsuite><testcase name="test_status"><failure /></testcase>'
                           '<testcase name="test_regression_order" /></testsuite>')
    report.find("testcase/failure").text = message
    with pytest.raises(ValueError, match="Environment"):
        validate_baseline({"exit_code": 1}, report)


def test_baseline_requires_regression_coverage():
    report = ET.fromstring('<testsuite><testcase name="test_status"><failure>AssertionError</failure></testcase></testsuite>')
    with pytest.raises(ValueError, match="regression coverage"):
        validate_baseline({"exit_code": 1}, report)


def test_long_test_output_stays_outside_memory():
    record = {"exit_code": 1, "code_sha256": "a" * 64, "tests_sha256": "b" * 64,
              "stdout": "failure" * 10000, "stderr": ""}
    summary = summarize_tests(record)
    assert summary["exit_code"] == 1
    assert summary["code_sha256"] == record["code_sha256"]
    assert "stdout" not in summary
