from pathlib import Path

from starter.bench_checker import build_report, check_file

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


def test_e3_write_five_tests(own_test_count):
    if own_test_count < 5:
        raise NotImplementedError(
            "Add at least 5 distinct collected tests with behavioral assertions "
            f"to tests/test_mine.py. Found {own_test_count}."
        )
