from random import Random

import pytest

from starter.hash_maps import count_codes, group_by_channel, pair_for_target, top_channel


def _counted(base, methods, budget, operation):
    used = 0

    def count(method):
        def call(self, *args):
            nonlocal used
            used += 1
            assert used <= budget, f"Expected at most {budget:,} {operation}; observed {used:,}."
            return method(self, *args)

        return call

    return type("Counted", (base,), {name: count(getattr(base, name)) for name in methods})


_COMPARISONS = ("__eq__", "__ne__", "__lt__", "__le__", "__gt__", "__ge__")


@pytest.mark.parametrize(
    ("codes", "expected"),
    [
        ([], {}),
        (["E7"], {"E7": 1}),
        (["E2", "E7", "E2", "E9", "E7", "E2"], {"E2": 3, "E7": 2, "E9": 1}),
        (["E2", "e2", "E2 ", "", "E2"], {"E2": 2, "e2": 1, "E2 ": 1, "": 1}),
    ],
)
def test_e1_count_codes(codes, expected):
    result = count_codes(codes)
    assert type(result) is dict
    assert result == expected


def test_e1_linear_work_on_shuffled_codes():
    size = 4_096
    code = _counted(str, _COMPARISONS + ("__hash__",), 8 * size, "fault-code operations")
    expected = {f"E{index}": 1 + index % 2 for index in range(size)}
    # Construct each occurrence separately so equal strings still exercise comparisons.
    codes = [code(name) for name, count in expected.items() for _ in range(count)]
    Random(204).shuffle(codes)

    result = count_codes(codes)

    assert type(result) is dict, f"Expected a plain dictionary, got {type(result).__name__}."
    assert result == expected, "Expected each even code once and each odd code twice."


@pytest.mark.parametrize(
    ("readings", "target", "expected"),
    [
        ([], 0, None),
        ([5], 10, None),
        ([5, 1], 10, None),
        ([2, 8, 7], 9, (0, 2)),
        ([-3, 0, 3], 0, (0, 2)),
        ([0, 0, 0], 0, (0, 1)),
        ([1, 4, 6, 9], 10, (1, 2)),
        ([3, 1, 3, 7], 10, (0, 3)),
    ],
)
def test_e2_pair_for_target(readings, target, expected):
    assert pair_for_target(readings, target) == expected


def test_e2_linear_work_with_a_late_match():
    size = 4_096
    target = 3 * size
    methods = _COMPARISONS + ("__add__", "__radd__", "__sub__", "__rsub__", "__hash__")
    reading = _counted(int, methods, 9 * size, "reading operations")
    # Small readings cannot sum to target, and large ones exceed it.
    values = list(range(1, size // 2 + 1)) + list(range(target + 1, target + size // 2))
    Random(205).shuffle(values)
    expected = (values.index(37), len(values))
    readings = [reading(value) for value in values] + [reading(target - 37)]

    result = pair_for_target(readings, target)

    assert result == expected, f"Expected the late matching pair {expected}, got {result}."


@pytest.mark.parametrize(
    ("samples", "expected"),
    [
        ([], {}),
        ([("A", 2.5)], {"A": [2.5]}),
        ([("A", 2.5), ("B", 4.0), ("A", 1.0)], {"A": [2.5, 1.0], "B": [4.0]}),
        ([("a", 0.0), ("A", -2.5), ("a", 0.0)], {"a": [0.0, 0.0], "A": [-2.5]}),
    ],
)
def test_e3_group_by_channel(samples, expected):
    assert group_by_channel(samples) == expected


@pytest.mark.parametrize(
    ("samples", "expected"),
    [
        ([], None),
        ([("", 1.0)], ""),
        ([("A", 2.5), ("B", 4.0), ("B", 1.0)], "B"),
        ([("A", 2.5), ("B", 4.0), ("B", 1.0), ("A", 2.0)], "A"),
        ([("Z", 1.0), ("A", 1.0)], "Z"),
    ],
)
def test_e3_top_channel(samples, expected):
    assert top_channel(samples) == expected


@pytest.mark.parametrize("helper", [group_by_channel, top_channel])
@pytest.mark.parametrize("sample", [("B",), ("B", 4.0, 1.0)])
def test_e3_wrong_sample_length_raises_value_error(helper, sample):
    with pytest.raises(ValueError):
        helper([("A", 2.5), sample])
