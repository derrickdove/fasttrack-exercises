from pathlib import Path
import subprocess
import sys
from textwrap import dedent

import pytest

from starter.queues import RecentReadings, bench_schedule, process_commands


@pytest.mark.parametrize(
    ("commands", "expected"),
    [
        ([], []),
        (["READ"], ["READ"]),
        (["RETRY:READ"], ["READ"]),
        (["ZERO", "READ", "SAVE"], ["ZERO", "READ", "SAVE"]),
        (["RETRY:READ", "ZERO", "RETRY:READ", "SAVE"], ["ZERO", "SAVE", "READ", "READ"]),
        (["RETRY:RETRY:READ", "RETRY:", "SAVE"], ["SAVE", "RETRY:READ", ""]),
        (["retry:READ", " XRETRY:READ", ""], ["retry:READ", " XRETRY:READ", ""]),
        (["RETRY:READ", "RETRY:ZERO"], ["READ", "ZERO"]),
    ],
)
def test_e1_process_commands(commands, expected):
    original = commands.copy()
    result = process_commands(commands)
    assert result == expected
    assert commands == original
    assert result is not commands


@pytest.mark.parametrize("batch", ["ordinary", "mixed"])
def test_e1_fast_on_waiting_commands(batch):
    child_code = dedent("""
        import sys
        from time import process_time

        from starter.queues import process_commands

        if sys.argv[1] == "mixed":
            commands = ["RETRY:RETRY:READ", "ZERO", "RETRY:", "SAVE"] * 62_500
            expected = ["ZERO", "SAVE"] * 62_500 + ["RETRY:READ", ""] * 62_500
        else:
            commands = ["ZERO", "SAVE"] * 125_000
            expected = commands.copy()
        original = commands.copy()

        try:
            started = process_time()
            result = process_commands(commands)
            elapsed = process_time() - started
        except NotImplementedError as error:
            print(error)
            sys.exit(2)

        assert result == expected, "Commands executed out of order"
        assert commands == original, "Input command list changed"
        print(f"{elapsed:.6f} s CPU")
        assert elapsed <= 3.0, f"Command queue used {elapsed:.3f} s CPU (budget: 3 s)"
    """)
    try:
        result = subprocess.run(
            [sys.executable, "-B", "-c", child_code, batch],
            cwd=Path(__file__).resolve().parents[1],
            capture_output=True,
            text=True,
            timeout=30,
        )
    except subprocess.TimeoutExpired:
        pytest.fail("Command queue did not finish within the 30 s watchdog.", pytrace=False)

    if result.returncode == 2:
        raise NotImplementedError(result.stdout.strip())
    assert result.returncode == 0, result.stderr.strip()


@pytest.mark.parametrize(
    ("maxlen", "readings", "expected", "mean"),
    [
        (3, [7], [7], 7.0),
        (3, [1, -2.5], [1, -2.5], -0.75),
        (2, [12, 6, 8], [6, 8], 7.0),
        (1, [4, -2], [-2], -2.0),
        (3, [5, 9, 9, 4], [9, 9, 4], 22 / 3),
    ],
)
def test_e2_recent_readings(maxlen, readings, expected, mean):
    recent = RecentReadings(maxlen)
    for reading in readings:
        assert recent.add(reading) is None
    assert recent.items() == expected
    average = recent.average()
    assert isinstance(average, float)
    assert average == pytest.approx(mean)


def test_e2_empty_history():
    recent = RecentReadings(2)
    assert recent.items() == []
    with pytest.raises(ValueError):
        recent.average()


def test_e2_items_is_a_snapshot():
    recent = RecentReadings(2)
    recent.add(6)
    snapshot = recent.items()
    recent.add(8)
    assert snapshot == [6]
    snapshot.append(9)
    assert recent.items() == [6, 8]


@pytest.mark.parametrize("maxlen", [0, -1])
def test_e2_invalid_capacity_raises_value_error(maxlen):
    with pytest.raises(ValueError):
        RecentReadings(maxlen)


@pytest.mark.parametrize(
    ("jobs", "slice_ms", "expected"),
    [
        ([], 2, []),
        ([("scope", 3)], 5, ["scope"]),
        ([("scope", 7)], 2, ["scope"]),
        ([("scope", 2), ("meter", 1)], 2, ["scope", "meter"]),
        ([("scope", 5), ("meter", 2), ("supply", 4)], 2, ["meter", "supply", "scope"]),
        ([("scope", 6), ("meter", 5), ("supply", 3)], 3, ["supply", "scope", "meter"]),
        ([("scope", 5), ("scope", 2), ("meter", 3)], 2, ["scope", "meter", "scope"]),
    ],
)
def test_e3_bench_schedule(jobs, slice_ms, expected):
    original = jobs.copy()
    assert bench_schedule(jobs, slice_ms) == expected
    assert jobs == original


@pytest.mark.parametrize(
    ("jobs", "slice_ms"),
    [
        ([], 0),
        ([("scope", 1)], -1),
        ([("scope", 0)], 2),
        ([("scope", 1), ("meter", -3)], 2),
    ],
)
def test_e3_invalid_time_raises_value_error(jobs, slice_ms):
    with pytest.raises(ValueError):
        bench_schedule(jobs, slice_ms)
