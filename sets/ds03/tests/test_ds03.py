from random import Random
import tracemalloc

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


def test_e2_work_on_shuffled_separate_windows():
    size = 2_048
    budget = 24 * size
    comparisons = 0

    def counted(method):
        def compare(self, other):
            nonlocal comparisons
            comparisons += 1
            assert comparisons <= budget, (
                f"Expected at most {budget:,} endpoint comparisons; observed {comparisons:,}."
            )
            return method(self, other)

        return compare

    methods = ("__eq__", "__ne__", "__lt__", "__le__", "__gt__", "__ge__")
    operations = {name: counted(getattr(int, name)) for name in methods}
    endpoint = type("Endpoint", (int,), {**operations, "__hash__": int.__hash__})
    expected = [(3 * i, 3 * i + 1) for i in range(size)]
    windows = [(endpoint(start), endpoint(end)) for start, end in expected]
    Random(2026).shuffle(windows)

    result = merge_windows(windows)

    # Compare plain integers so this assertion does not spend the function's budget.
    actual = [(int(start), int(end)) for start, end in result]
    assert actual == expected, "Expected every separate window back in start order."


def _measure_peak(call, *args):
    if tracemalloc.is_tracing():
        return call(*args), None

    tracemalloc.start()
    try:
        tracemalloc.reset_peak()
        baseline, _ = tracemalloc.get_traced_memory()
        result = call(*args)
        _, peak = tracemalloc.get_traced_memory()
        return result, peak - baseline
    finally:
        tracemalloc.stop()


def test_e2_uses_linear_space():
    merge_windows([(4, 5), (0, 1)])

    def measure(size):
        expected = [(512 * i, 512 * i + 256) for i in range(size)]
        windows = expected[::-1]
        result, peak = _measure_peak(merge_windows, windows)
        assert result == expected, "Expected every separate window back in start order."
        return peak

    small = measure(2_048)
    large = measure(8_192)
    if small is not None and large is not None:
        assert large <= 6 * small + 65_536, (
            f"With four times as many windows, peak extra memory grew from {small:,} to {large:,} bytes. "
            "Keep only a sorted copy and a single result list."
        )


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
