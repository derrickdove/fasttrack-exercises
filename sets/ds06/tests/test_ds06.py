import sys
import tracemalloc

import pytest

from starter.two_pointers import compact_valid, merge_sorted_logs, pair_in_sorted


@pytest.mark.parametrize(
    ("readings", "target", "pairs"),
    [
        ([], 8, set()),
        ([4], 8, set()),
        ([1, 3, 5, 8], 8, {(1, 2)}),
        ([1, 3, 6, 8], 9, {(0, 3), (1, 2)}),
        ([-8, -3, 0, 2, 5], -1, {(1, 3)}),
        ([4, 4], 8, {(0, 1)}),
        ([1, 3, 5], 9, set()),
    ],
)
def test_e1_pair_in_sorted(readings, target, pairs):
    original = readings.copy()
    result = pair_in_sorted(readings, target)
    if pairs:
        assert result in pairs
    else:
        assert result is None
    assert readings == original


def test_e1_work_when_no_pair_matches():
    size = 4_096
    budget = 4 * size
    operations = 0

    def record_operation():
        nonlocal operations
        operations += 1
        assert operations <= budget, f"{operations} operations exceeded the budget of {budget}"

    class CountedReading(int):
        __hash__ = int.__hash__

        def __add__(self, other):
            record_operation()
            return super().__add__(other)

        def __radd__(self, other):
            record_operation()
            return super().__radd__(other)

        def __eq__(self, other):
            record_operation()
            return super().__eq__(other)

    readings = [CountedReading(2 * index) for index in range(size)]
    assert pair_in_sorted(readings, size - 1) is None


def test_e1_missing_list_raises_type_error():
    with pytest.raises(TypeError):
        pair_in_sorted(None, 8)


@pytest.mark.parametrize(
    ("readings", "expected"),
    [
        ([], []),
        ([3.5], [3.5]),
        ([None], []),
        ([None, 0.0, None, 2.5, -3.0, 2.5, None], [0.0, 2.5, -3.0, 2.5]),
        ([None, None], []),
        ([2.5, -3.0, 0.0], [2.5, -3.0, 0.0]),
    ],
)
def test_e2_compact_valid(readings, expected):
    original_length = len(readings)
    count = compact_valid(readings)
    assert count == len(expected)
    assert readings[:count] == expected
    assert len(readings) == original_length


def test_e2_compaction_uses_constant_extra_space():
    readings = [None, 0.0, 2.5, -1.0] * 25_000
    capacity = len(readings)

    tracemalloc.start()
    try:
        tracemalloc.reset_peak()
        baseline, _ = tracemalloc.get_traced_memory()
        count = compact_valid(readings)
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()

    assert count == 75_000
    assert len(readings) == capacity
    assert readings[:count] == [0.0, 2.5, -1.0] * 25_000
    assert peak - baseline <= 65_536, f"Compaction allocated {peak - baseline:,} extra bytes"


def test_e2_missing_list_raises_type_error():
    with pytest.raises(TypeError):
        compact_valid(None)


@pytest.mark.parametrize(
    ("a", "b", "expected"),
    [
        ([], [], []),
        ([], [4], [4]),
        ([4], [], [4]),
        ([4], [4], [4, 4]),
        ([2, 7], [1, 7, 9], [1, 2, 7, 7, 9]),
        ([1, 3, 9, 10], [2, 3], [1, 2, 3, 3, 9, 10]),
        ([0, 0, 5], [0, 1, 2], [0, 0, 0, 1, 2, 5]),
    ],
)
def test_e3_merge_sorted_logs(a, b, expected):
    original_a, original_b = a.copy(), b.copy()
    result = merge_sorted_logs(a, b)
    assert result == expected
    assert result is not a and result is not b
    assert (a, b) == (original_a, original_b)


@pytest.mark.parametrize(("a", "b"), [(None, []), ([], None)])
def test_e3_missing_list_raises_type_error(a, b):
    with pytest.raises(TypeError):
        merge_sorted_logs(a, b)


def test_e3_does_not_sort():
    sort_calls = []

    def record_sorts(frame, event, callee):
        if event == "c_call" and (
            callee is sorted or (
                callee.__name__ == "sort" and isinstance(callee.__self__, list)
            )
        ):
            sort_calls.append(callee.__name__)

    previous = sys.getprofile()
    sys.setprofile(record_sorts)
    try:
        merged = merge_sorted_logs([1, 3, 7], [2, 3, 6])
    finally:
        sys.setprofile(previous)

    assert merged == [1, 2, 3, 3, 6, 7]
    assert not sort_calls, f"Merge the sorted logs directly. Calls observed: {sort_calls}"
