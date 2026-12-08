import json

import pytest

from starter.bench_checker import load_limits, read_measurements

@pytest.mark.parametrize("voltage_min, voltage_max", [(4.8, 5.2), (-1.25, 2.5)])
def test_e1_load_limits(tmp_path, voltage_min, voltage_max):
    expected = {
        "voltage": {"min": voltage_min, "max": voltage_max},
        "température": {"min": -10, "max": 35},
    }
    path = tmp_path / "limits.json"
    path.write_text(json.dumps(expected, ensure_ascii=False), encoding="utf-8")

    actual = load_limits(path)
    assert actual == expected, f"Expected limits from the given file {expected!r}, got {actual!r}."


def test_e1_reject_rows_and_continue(tmp_path):
    csv_path = tmp_path / "measurements.csv"
    csv_path.write_text(
        'channel,value\n" voltage ", 5.0 \nvoltage\n,5\nvoltage,noise\n'
        'voltage,nan\nunknown,2\nunknown,noise\nvoltage,4,extra\n\n'
        'voltage,+inf\nvoltage,-inf\nvoltage,1e309\nvoltage,4.8\n',
        encoding="utf-8",
    )
    readings, rejected = read_measurements(csv_path, {"voltage": {"min": 4.8, "max": 5.2}})
    expected_readings = [
        {"row": 2, "channel": "voltage", "value": 5.0},
        {"row": 14, "channel": "voltage", "value": 4.8},
    ]
    expected_rejections = [
        {"row": 3, "reason": "missing field"},
        {"row": 4, "reason": "missing field"},
        {"row": 5, "reason": "non-numeric value"},
        {"row": 6, "reason": "non-numeric value"},
        {"row": 7, "reason": "unknown channel"},
        {"row": 8, "reason": "non-numeric value"},
        {"row": 9, "reason": "extra field"},
        {"row": 10, "reason": "missing field"},
        {"row": 11, "reason": "non-numeric value"},
        {"row": 12, "reason": "non-numeric value"},
        {"row": 13, "reason": "non-numeric value"},
    ]
    assert readings == expected_readings, f"Expected readings {expected_readings!r}, got {readings!r}."
    assert rejected == expected_rejections, (
        f"Expected rejected rows {expected_rejections!r}, got {rejected!r}."
    )


def test_e1_quoted_multiline_record_numbers(tmp_path):
    csv_path = tmp_path / "measurements.csv"
    csv_path.write_text('channel,value\n"voltage\n",5.0\nvoltage,4.8\n', encoding="utf-8")

    readings, rejected = read_measurements(csv_path, {"voltage": {"min": 4.8, "max": 5.2}})

    assert readings == [
        {"row": 2, "channel": "voltage", "value": 5.0},
        {"row": 3, "channel": "voltage", "value": 4.8},
    ]
    assert rejected == []


def test_e1_wrong_header_is_a_file_error(tmp_path):
    csv_path = tmp_path / "measurements.csv"
    csv_path.write_text("value,channel\n5.0,voltage\n", encoding="utf-8")
    with pytest.raises(ValueError):
        read_measurements(csv_path, {})
