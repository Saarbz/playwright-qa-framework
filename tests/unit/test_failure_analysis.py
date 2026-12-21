import json
from pathlib import Path

import pytest

from failure_analysis.classifier import UNCATEGORIZED, classify, load_categories
from failure_analysis.report import build_report
from failure_analysis.results import Failure, load_failures

pytestmark = pytest.mark.unit


def write_result(directory: Path, name: str, status: str, message: str = "", stop: int = 0):
    result = {
        "name": name,
        "fullName": f"tests.ui.test_sample#{name}",
        "status": status,
        "statusDetails": {"message": message, "trace": "Traceback ..."},
        "stop": stop,
    }
    (directory / f"{name}-{stop}-result.json").write_text(json.dumps(result))


def failure(message: str, status: str = "failed") -> Failure:
    return Failure("t", "tests#t", status, message, "", 0)


def test_load_failures_keeps_failed_and_broken_newest_first(tmp_path: Path):
    write_result(tmp_path, "test_ok", "passed")
    write_result(tmp_path, "test_failed", "failed", "AssertionError", stop=100)
    write_result(tmp_path, "test_broken", "broken", "KeyError", stop=200)

    failures = load_failures(tmp_path)

    assert [f.name for f in failures] == ["test_broken", "test_failed"]


def test_load_failures_uses_latest_attempt_of_rerun_test(tmp_path: Path):
    write_result(tmp_path, "test_rerun", "failed", "AssertionError", stop=100)
    write_result(tmp_path, "test_rerun", "passed", stop=200)

    assert load_failures(tmp_path) == []


@pytest.mark.parametrize(
    ("message", "status", "expected"),
    [
        (
            "playwright._impl._errors.TimeoutError: Locator.click: Timeout 2000ms exceeded.\n"
            'Call log:\n  - waiting for get_by_test_id("checkout")',
            "failed",
            "Element not found / locator timeout",
        ),
        # expect() failures carry the same "waiting for" call log but are assertions.
        (
            "AssertionError: Locator expected to have text 'Products'\n"
            'Call log:\n  - waiting for get_by_test_id("title")',
            "failed",
            "Assertion failure (product defect candidate)",
        ),
        ("AssertionError: create booking failed: 503", "failed", "Backend or network error"),
        (
            "AssertionError: Locator expected to have text 'Products'",
            "failed",
            "Assertion failure (product defect candidate)",
        ),
        ("KeyError: 'bookingid'", "broken", "Test code error"),
        ("something unexpected", "failed", UNCATEGORIZED),
    ],
)
def test_classify_follows_allure_categories(message: str, status: str, expected: str):
    assert classify(failure(message, status), load_categories()) == expected


def test_multiline_message_matches_on_any_line():
    message = "AssertionError: expected 200\nassert 503 == 200"

    assert classify(failure(message), load_categories()) == "Backend or network error"


def test_report_without_api_key_has_no_llm_summary(tmp_path: Path, monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    write_result(tmp_path, "test_failed", "failed", "AssertionError: assert 1 == 2", stop=1)

    report = build_report(tmp_path, use_llm=True, limit=10)

    assert "[Assertion failure (product defect candidate)]" in report
    assert "Summary:" not in report


def test_report_with_no_failures(tmp_path: Path):
    assert build_report(tmp_path, use_llm=False, limit=10).startswith("No failed tests")
