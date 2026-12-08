from pathlib import Path
import subprocess
import sys
from textwrap import dedent

import pytest

from starter.hash_maps import count_codes, group_by_channel, pair_for_target, top_channel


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


def test_e2_fast_without_a_matching_pair():
    child_code = dedent("""
        import sys

        from starter.hash_maps import pair_for_target

        try:
            result = pair_for_target(list(range(300_000)), -1)
        except NotImplementedError as error:
            print(error)
            sys.exit(2)

        assert result is None, "Nonnegative readings cannot add to -1"
    """)
    try:
        result = subprocess.run(
            [sys.executable, "-B", "-c", child_code],
            cwd=Path(__file__).resolve().parents[1],
            shell=False,
            capture_output=True,
            encoding="utf-8",
            errors="replace",
            timeout=15,
        )
    except subprocess.TimeoutExpired:
        pytest.fail(
            "A nested-loop answer is too slow for 300,000 readings (15 s limit). "
            "See the New idea section in the ds02 README.",
            pytrace=False,
        )

    # Keep the unfinished exercise recognizable to the set verifier.
    if result.returncode == 2:
        raise NotImplementedError(result.stdout.strip())
    assert result.returncode == 0, result.stderr.strip()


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
