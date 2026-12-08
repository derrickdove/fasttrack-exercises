from pathlib import Path

import pytest

from starter.bench_checker import build_report, check_file, write_report

DATA = Path(__file__).resolve().parents[1] / "data"
SAMPLE_REPORT = {
    "status": "FAIL",
    "passed": 2,
    "failed": 1,
    "rejected": 3,
    "failures": [{"row": 4, "channel": "voltage", "value": 5.4}],
    "rejections": [
        {"row": 5, "reason": "missing field"},
        {"row": 6, "reason": "non-numeric value"},
        {"row": 7, "reason": "unknown channel"},
    ],
}


def test_e3_pass_report():
    limits = {"voltage": {"min": 4.8, "max": 5.2}}
    readings = [{"row": 2, "channel": "voltage", "value": 5.0}]
    assert build_report(readings, [], limits) == {
        "status": "PASS", "passed": 1, "failed": 0, "rejected": 0,
        "failures": [], "rejections": [],
    }


def test_e3_empty_report_is_a_failure():
    expected = {
        "status": "FAIL", "passed": 0, "failed": 0, "rejected": 0,
        "failures": [], "rejections": [],
    }
    actual = build_report([], [], {})
    assert actual == expected, f"Expected empty run report {expected!r}, got {actual!r}."


def test_e3_out_of_range_readings_without_rejections():
    limits = {"voltage": {"min": 1.0, "max": 3.0}}
    too_low = {"row": 2, "channel": "voltage", "value": 0.5}
    in_range = {"row": 3, "channel": "voltage", "value": 2.0}
    too_high = {"row": 4, "channel": "voltage", "value": 3.5}
    expected = {
        "status": "FAIL", "passed": 1, "failed": 2, "rejected": 0,
        "failures": [too_low, too_high], "rejections": [],
    }
    actual = build_report([too_low, in_range, too_high], [], limits)
    assert actual == expected, f"Expected report for out-of-range readings {expected!r}, got {actual!r}."


@pytest.mark.parametrize(
    "readings", [[], [{"row": 2, "channel": "voltage", "value": 2.0}]],
    ids=["rejections-only", "rejections-with-valid-reading"],
)
def test_e3_rejections_without_out_of_range_readings(readings):
    limits = {"voltage": {"min": 1.0, "max": 3.0}}
    rejected = [{"row": 3, "reason": "missing field"}, {"row": 4, "reason": "unknown channel"}]
    expected = {
        "status": "FAIL", "passed": len(readings), "failed": 0, "rejected": 2,
        "failures": [], "rejections": rejected,
    }
    actual = build_report(readings, rejected, limits)
    assert actual == expected, f"Expected report for rejected rows {expected!r}, got {actual!r}."


def test_e3_report_replaces_existing_output(tmp_path):
    output = tmp_path / "report.txt"
    output.write_text("Old report data\n" * 20, encoding="utf-8")
    report = {
        "status": "FAIL", "passed": 0, "failed": 1, "rejected": 0,
        "failures": [{"row": 2, "channel": "température", "value": -5.0}],
        "rejections": [],
    }
    result = write_report(output, report)
    assert result is None, f"Expected write_report to return None, got {result!r}."

    expected = "Status: FAIL\nPassed: 0\nFailed: 1\nRejected: 0\nRow 2: température=-5.0 out of range\n"
    actual = output.read_text(encoding="utf-8")
    assert actual == expected, f"Expected the new report only {expected!r}, got {actual!r}."


def test_e3_sample_files(tmp_path):
    output = tmp_path / "report.txt"
    assert check_file(DATA / "measurements.csv", DATA / "limits.json", output) == SAMPLE_REPORT
    assert output.read_text(encoding="utf-8") == (
        "Status: FAIL\n"
        "Passed: 2\nFailed: 1\nRejected: 3\n"
        "Row 4: voltage=5.4 out of range\n"
        "Row 5: missing field\n"
        "Row 6: non-numeric value\n"
        "Row 7: unknown channel\n"
    )


def test_e3_write_five_tests(own_test_gate_cases, request):
    own_test_gate_cases()
    request.getfixturevalue("own_test_gate")
