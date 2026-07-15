import hashlib
import json
from pathlib import Path
from typing import cast

import pytest

REPORT_PATH = Path("/app/report.json")
LOG_PATH = Path("/app/access.log")
EXPECTED_LOG_SHA256 = "e83c0cb8dd9c33cbe0954cc038bd0ff90834cf48747e257d931dce5b2408d38e"
EXPECTED_VALUES = {
    "total_requests": 6,
    "unique_ips": 3,
    "top_path": "/index.html",
}
REQUIRED_KEYS = set(EXPECTED_VALUES)


@pytest.fixture(scope="module")
def report_result() -> tuple[object | None, str | None]:
    if not REPORT_PATH.is_file():
        return None, "missing /app/report.json"

    try:
        return json.loads(REPORT_PATH.read_text(encoding="utf-8")), None
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        return None, f"/app/report.json is not valid UTF-8 JSON: {exc}"


def _report_object_or_skip(
    report_result: tuple[object | None, str | None],
) -> dict[str, object]:
    report, error = report_result
    if error is not None or not isinstance(report, dict):
        pytest.skip("success criterion 1 did not pass")
    return cast(dict[str, object], report)


def _report_with_exact_keys_or_skip(
    report_result: tuple[object | None, str | None],
) -> dict[str, object]:
    report = _report_object_or_skip(report_result)
    if set(report) != REQUIRED_KEYS:
        pytest.skip("success criterion 2 did not pass")
    return report


def _report_with_required_types_or_skip(
    report_result: tuple[object | None, str | None],
) -> dict[str, object]:
    report = _report_with_exact_keys_or_skip(report_result)
    if not (
        type(report["total_requests"]) is int
        and type(report["unique_ips"]) is int
        and type(report["top_path"]) is str
    ):
        pytest.skip("success criterion 3 did not pass")
    return report


def test_success_criterion_1_report_is_a_json_object(
    report_result: tuple[object | None, str | None],
) -> None:
    """Success criterion 1: report.json exists and contains a UTF-8 JSON object."""
    report, error = report_result
    assert error is None, error
    assert isinstance(report, dict), "the top-level JSON value must be an object"


def test_success_criterion_2_report_has_exact_keys(
    report_result: tuple[object | None, str | None],
) -> None:
    """Success criterion 2: the JSON object has exactly the three required keys."""
    report = _report_object_or_skip(report_result)
    assert set(report) == REQUIRED_KEYS


def test_success_criterion_3_report_has_required_types(
    report_result: tuple[object | None, str | None],
) -> None:
    """Success criterion 3: the three report fields have the required JSON types."""
    report = _report_with_exact_keys_or_skip(report_result)
    assert type(report["total_requests"]) is int
    assert type(report["unique_ips"]) is int
    assert type(report["top_path"]) is str


def test_success_criterion_4_report_values_match_the_log(
    report_result: tuple[object | None, str | None],
) -> None:
    """Success criterion 4: all three values are correctly computed from access.log."""
    report = _report_with_required_types_or_skip(report_result)
    assert report["total_requests"] == EXPECTED_VALUES["total_requests"]
    assert report["unique_ips"] == EXPECTED_VALUES["unique_ips"]
    assert report["top_path"] == EXPECTED_VALUES["top_path"]


def test_success_criterion_5_input_log_is_unchanged() -> None:
    """Success criterion 5: /app/access.log remains byte-for-byte unchanged."""
    digest = hashlib.sha256(LOG_PATH.read_bytes()).hexdigest()
    assert digest == EXPECTED_LOG_SHA256, "/app/access.log was modified"
