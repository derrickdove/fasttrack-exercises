from pathlib import Path
import subprocess
import sys
from textwrap import dedent

import pytest

from starter.search import find_reading, first_at_or_above, min_sample_rate


def _counted_number(base, operations, budget):
    count = 0

    def counted(method):
        def operation(self, other):
            nonlocal count
            count += 1
            assert count <= budget, f"{count} operations exceeded the budget of {budget}"
            return method(self, other)

        return operation

    return type("CountedNumber", (base,), {
        name: counted(getattr(base, name)) for name in operations
    })


_COMPARISONS = ("__eq__", "__ne__", "__lt__", "__le__", "__gt__", "__ge__")


def _run_work_check(check):
    child_code = dedent("""
        import runpy
        import sys

        try:
            runpy.run_path(sys.argv[1])[sys.argv[2]]()
        except NotImplementedError as error:
            print(error)
            sys.exit(2)
    """)
    try:
        result = subprocess.run(
            [sys.executable, "-B", "-c", child_code, str(Path(__file__).resolve()), check],
            cwd=Path(__file__).resolve().parents[1],
            capture_output=True,
            encoding="utf-8",
            errors="replace",
            timeout=30,
        )
    except subprocess.TimeoutExpired:
        pytest.fail(f"{check} did not finish within the 30 s watchdog", pytrace=False)

    if result.returncode == 2:
        raise NotImplementedError(result.stdout.strip())
    assert result.returncode == 0, result.stderr.strip()


@pytest.mark.parametrize(
    ("readings", "value", "expected"),
    [
        ([], 4, -1),
        ([4], 4, 0),
        ([4], 5, -1),
        ([-7, -2, 0, 6, 9], -7, 0),
        ([-7, -2, 0, 6, 9], 6, 3),
        ([-7, -2, 0, 6, 9], 9, 4),
        ([-7, -2, 0, 6, 9], 5, -1),
        ([-7, -2, 0, 6, 9], -8, -1),
        ([-7, -2, 0, 6, 9], 10, -1),
    ],
)
def test_e1_find_reading(readings, value, expected):
    assert find_reading(readings, value) == expected


def test_e1_any_matching_index_is_valid():
    assert find_reading([-4, 2, 2, 2, 5], 2) in (1, 2, 3)


def _check_missing_reading():
    reading = _counted_number(int, _COMPARISONS, 64)
    readings = [reading(value) for value in range(0, 131_072, 2)]
    assert find_reading(readings, 65_537) == -1


def test_e1_uses_own_search():
    forbidden_calls = set()

    def record_calls(frame, event, callee):
        if event == "c_call":
            if getattr(callee, "__module__", None) == "_bisect":
                forbidden_calls.add("bisect")
            if callee.__name__ == "index" and isinstance(callee.__self__, list):
                forbidden_calls.add("list.index")
        if event == "call" and frame.f_globals.get("__name__") == "bisect":
            forbidden_calls.add("bisect")

    previous = sys.getprofile()
    sys.setprofile(record_calls)
    try:
        assert find_reading([2, 4, 6, 8], 6) == 2
        assert find_reading([2, 4, 6, 8], 5) == -1
    finally:
        sys.setprofile(previous)

    assert not forbidden_calls, f"Write your own binary search. Calls observed: {forbidden_calls}"


def test_e1_fast_on_missing_reading():
    _run_work_check("_check_missing_reading")


@pytest.mark.parametrize(
    ("readings", "limit", "expected"),
    [
        ([], 1.5, 0),
        ([2.5], 2.5, 0),
        ([2.5], 3.0, 1),
        ([-4.5, -1.0, 2.5, 2.5, 8.0], -5.0, 0),
        ([-4.5, -1.0, 2.5, 2.5, 8.0], 0.0, 2),
        ([-4.5, -1.0, 2.5, 2.5, 8.0], 2.5, 2),
        ([-4.5, -1.0, 2.5, 2.5, 8.0], 8.0, 4),
        ([-4.5, -1.0, 2.5, 2.5, 8.0], 9.0, 5),
        ([2.5, 2.5, 2.5], 2.5, 0),
    ],
)
def test_e2_first_at_or_above(readings, limit, expected):
    assert first_at_or_above(readings, limit) == expected


def _check_lower_boundary():
    reading = _counted_number(float, _COMPARISONS, 64)
    readings = [reading(index // 2) for index in range(65_536)]
    assert first_at_or_above(readings, 25_000.0) == 50_000


def test_e2_work_at_duplicate_boundary():
    _run_work_check("_check_lower_boundary")


@pytest.mark.parametrize(
    ("bursts", "seconds", "expected"),
    [
        ([], 0, 1),
        ([], 5, 1),
        ([7], 1, 7),
        ([7], 2, 4),
        ([7], 9, 1),
        ([7, 10], 4, 5),
        ([7, 10], 2, 10),
        ([9, 2, 9], 5, 5),
        ([1, 1, 1], 3, 1),
    ],
)
def test_e3_min_sample_rate(bursts, seconds, expected):
    assert min_sample_rate(bursts, seconds) == expected


@pytest.mark.parametrize(("bursts", "seconds"), [([], -1), ([7], 0), ([7, 10], 1)])
def test_e3_insufficient_seconds_raises_value_error(bursts, seconds):
    with pytest.raises(ValueError):
        min_sample_rate(bursts, seconds)


def _check_large_bursts():
    operations = _COMPARISONS + (
        "__add__", "__radd__", "__sub__", "__rsub__", "__floordiv__", "__rfloordiv__",
        "__truediv__", "__rtruediv__", "__divmod__", "__rdivmod__",
    )
    burst = _counted_number(int, operations, 512)
    bursts = [burst(size) for size in (10**12, 8 * 10**11, 10**11)]
    # At 500 billion the costs are 2 + 2 + 1. Below it they are at least 3 + 2 + 1.
    assert min_sample_rate(bursts, 5) == 500_000_000_000
    assert min_sample_rate([burst(2**54 + 1)], 2) == 2**53 + 1


def test_e3_fast_on_large_bursts():
    _run_work_check("_check_large_bursts")
