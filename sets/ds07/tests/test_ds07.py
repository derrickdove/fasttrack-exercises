import tracemalloc

import pytest

from starter.windows import longest_distinct_codes, longest_stable_run, max_window_average


@pytest.mark.parametrize(
    ("readings", "k", "expected"),
    [
        ([2.5], 1, 2.5),
        ([2.0, 7.0, 5.0, 1.0], 2, 6.0),
        ([-5.5, -4.5, -2.5], 2, -3.5),
        ([8.0, 6.0, 2.0], 3, 16.0 / 3),
        ([1.0, 4.0, 2.0], 1, 4.0),
        ([0.1, 0.2, 0.3], 2, 0.25),
        ([-1e16, 1.0, 1.0], 2, 1.0),
        ([1e308, 1e308], 2, 1e308),
    ],
)
def test_e1_max_window_average(readings, k, expected):
    assert max_window_average(readings, k) == pytest.approx(expected)


@pytest.mark.parametrize(
    ("readings", "k"),
    [
        ([], 1),
        ([], 0),
        ([3.0], 0),
        ([3.0], -1),
        ([3.0], 2),
    ],
)
def test_e1_invalid_k_raises_value_error(readings, k):
    with pytest.raises(ValueError):
        max_window_average(readings, k)


class _CountedReadings(list):
    def __init__(self, readings, budget):
        super().__init__(readings)
        self.budget = budget
        self.reads = 0

    def _record_reads(self, count):
        self.reads += count
        assert self.reads <= self.budget, f"{self.reads} reads exceeded the budget of {self.budget}"

    def __getitem__(self, index):
        if isinstance(index, slice):
            self._record_reads(len(range(*index.indices(len(self)))))
        else:
            self._record_reads(1)
        return super().__getitem__(index)

    def __iter__(self):
        for reading in super().__iter__():
            self._record_reads(1)
            yield reading


def _check_wide_windows():
    size = 16_384
    readings = _CountedReadings(map(float, range(size)), 4 * size)
    result = max_window_average(readings, size // 2)
    assert result == 12_287.5, f"Expected the last window average 12,287.5, got {result!r}."


def test_e1_fast_on_wide_windows():
    _check_wide_windows()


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


def test_e1_wide_window_uses_constant_extra_space():
    max_window_average([2.0, 7.0, 5.0, 1.0], 2)

    def measure(size):
        readings = _CountedReadings(map(float, range(size)), 4 * size)
        result, peak = _measure_peak(max_window_average, readings, size // 2)
        expected = (size // 2 + size - 1) / 2
        assert result == expected, f"Expected the last window's average {expected}, got {result!r}."
        return peak

    small = measure(2_048)
    large = measure(16_384)
    if small is not None and large is not None:
        assert large <= small + 16_384, (
            f"Peak extra memory grew from {small:,} to {large:,} bytes. "
            "Keep a running total without storing a window or all its averages."
        )


@pytest.mark.parametrize(
    ("readings", "tolerance", "expected"),
    [
        ([], 3, 0),
        ([7], 0, 1),
        ([10, 12, 11, 18, 17], 2, 3),
        ([1, 8, 2, 3, 4], 2, 3),
        ([-4, -2, -3], 2, 3),
        ([5, 5, 4, 5], 0, 2),
        ([1, 2, 3, 4], 1, 2),
        ([1, 4, 7], 2, 1),
    ],
)
def test_e2_longest_stable_run(readings, tolerance, expected):
    assert longest_stable_run(readings, tolerance) == expected


@pytest.mark.parametrize("readings", [[], [7]])
def test_e2_negative_tolerance_raises_value_error(readings):
    with pytest.raises(ValueError):
        longest_stable_run(readings, -1)


@pytest.mark.parametrize(
    ("codes", "expected"),
    [
        ([], 0),
        (["E2"], 1),
        (["E2", "E7", "E9"], 3),
        (["E9", "E9", "E9"], 1),
        (["E2", "E7", "E7", "E2"], 2),
        (["E2", "E7", "E2", "E9", "E1"], 4),
        (["E2", "e2", ""], 3),
    ],
)
def test_e3_longest_distinct_codes(codes, expected):
    assert longest_distinct_codes(codes) == expected


def _check_code_window(width):
    size = 4_096
    budget = 8 * size
    operations = 0

    def record_operation():
        nonlocal operations
        operations += 1
        assert operations <= budget, f"{operations} operations exceeded the budget of {budget}"

    class CountedCode(str):
        def __hash__(self):
            record_operation()
            return super().__hash__()

        def __eq__(self, other):
            record_operation()
            return super().__eq__(other)

    codes = [CountedCode(f"E{index % width}") for index in range(size)]
    result = longest_distinct_codes(codes)
    assert result == width, f"Expected a longest distinct run of {width:,} codes, got {result}."


def test_e3_work_on_distinct_codes():
    _check_code_window(4_096)


def test_e3_work_on_repeated_codes():
    _check_code_window(1_024)
