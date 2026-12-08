from pathlib import Path
import subprocess
import sys
from textwrap import dedent

import pytest

from starter.windows import merge_windows, order_samples, uncovered_gaps


@pytest.mark.parametrize(
    ("samples", "expected"),
    [
        ([], []),
        ([("A", 0, 1.0)], [("A", 0, 1.0)]),
        (
            [("B", -2, 1.0), ("A", 5, 2.0), ("A", -1, 3.0)],
            [("A", -1, 3.0), ("A", 5, 2.0), ("B", -2, 1.0)],
        ),
        (
            [("A", 2, 9.0), ("B", 0, 0.0), ("A", 2, 1.0), ("A", 1, 3.0)],
            [("A", 1, 3.0), ("A", 2, 9.0), ("A", 2, 1.0), ("B", 0, 0.0)],
        ),
    ],
)
def test_e1_order_samples(samples, expected):
    original = samples.copy()
    result = order_samples(samples)
    assert result == expected
    assert result is not samples
    assert samples == original


@pytest.mark.parametrize(
    ("windows", "expected"),
    [
        ([], []),
        ([(5, 5)], [(5, 5)]),
        ([(8, 9), (1, 4), (3, 6)], [(1, 6), (8, 9)]),
        ([(7, 9), (4, 7), (1, 4)], [(1, 9)]),
        ([(4, 8), (4, 4), (5, 6), (4, 8)], [(4, 8)]),
        ([(3, 4), (1, 2)], [(1, 2), (3, 4)]),
        ([(-2, 0), (-5, -2)], [(-5, 0)]),
    ],
)
def test_e2_merge_windows(windows, expected):
    original = windows.copy()
    assert merge_windows(windows) == expected
    assert windows == original


def test_e2_fast_on_separate_windows():
    child_code = dedent("""
        from random import Random
        import sys
        from time import perf_counter

        from starter.windows import merge_windows

        expected = [(3 * i, 3 * i + 1) for i in range(50_000)]
        windows = expected.copy()
        Random(2026).shuffle(windows)
        try:
            started = perf_counter()
            result = merge_windows(windows)
            elapsed = perf_counter() - started
        except NotImplementedError as error:
            print(error)
            sys.exit(2)

        assert elapsed < 1.0, f"Merging 50,000 separate windows took {elapsed:.3f} s (1 s limit)"
        assert result == expected, "50,000 separate windows should just be sorted"
    """)
    try:
        result = subprocess.run(
            [sys.executable, "-B", "-c", child_code],
            cwd=Path(__file__).resolve().parents[1],
            shell=False,
            capture_output=True,
            encoding="utf-8",
            errors="replace",
            timeout=30,
        )
    except subprocess.TimeoutExpired:
        pytest.fail("The merge test child did not finish within 30 s.", pytrace=False)

    # Keep the unfinished exercise recognizable to the set verifier.
    if result.returncode == 2:
        raise NotImplementedError(result.stdout.strip())
    assert result.returncode == 0, result.stderr.strip()


@pytest.mark.parametrize("windows", [[(2, 1)], [(0, 10), (5, 4)]])
def test_e2_reversed_window_raises_value_error(windows):
    with pytest.raises(ValueError):
        merge_windows(windows)


@pytest.mark.parametrize(
    ("windows", "start", "end", "expected"),
    [
        ([], 0, 5, [(0, 5)]),
        ([(2, 4)], 0, 6, [(0, 1), (5, 6)]),
        ([(8, 12), (-2, 2), (5, 5)], 0, 10, [(3, 4), (6, 7)]),
        ([(1, 2), (3, 4)], 1, 4, []),
        ([(2, 5), (0, 2), (5, 9)], 1, 8, []),
        ([(-8, -3), (8, 9)], -2, 2, [(-2, 2)]),
        ([(2, 3), (-3, -2)], -2, 2, [(-1, 1)]),
        ([(2, 2)], 2, 2, []),
        ([], 2, 2, [(2, 2)]),
    ],
)
def test_e3_uncovered_gaps(windows, start, end, expected):
    original = windows.copy()
    assert uncovered_gaps(windows, start, end) == expected
    assert windows == original


@pytest.mark.parametrize(
    ("windows", "start", "end"),
    [
        ([], 2, 1),
        ([(2, 1)], 0, 5),
        ([(0, 5), (20, 19)], 0, 5),
    ],
)
def test_e3_reversed_range_raises_value_error(windows, start, end):
    with pytest.raises(ValueError):
        uncovered_gaps(windows, start, end)
