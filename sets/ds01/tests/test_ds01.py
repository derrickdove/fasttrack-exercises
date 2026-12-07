from pathlib import Path
import subprocess
import sys
from textwrap import dedent

import pytest

from starter.duplicates import first_repeat, has_duplicate, repeats_within


@pytest.mark.parametrize(
    ("readings", "expected"),
    [
        ([], False),
        ([7], False),
        ([12, -2, 7], False),
        ([12, -2, 12], True),
        ([-3, 0, -3], True),
        ([5, 5, 5], True),
    ],
)
def test_e1_has_duplicate(readings, expected):
    assert has_duplicate(readings) is expected


def test_e1_fast_on_distinct_readings():
    child_code = dedent("""
        import sys

        from starter.duplicates import has_duplicate

        try:
            result = has_duplicate(list(range(300_000)))
        except NotImplementedError as error:
            print(error)
            sys.exit(2)

        assert result is False, "300,000 distinct readings should return False"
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
            "See the New idea section in the ds01 README.",
            pytrace=False,
        )

    # Keep the unfinished exercise recognizable to the set verifier.
    if result.returncode == 2:
        raise NotImplementedError(result.stdout.strip())
    assert result.returncode == 0, result.stderr.strip()


@pytest.mark.parametrize(
    ("codes", "expected"),
    [
        ([], None),
        (["E2"], None),
        (["E2", "E7", "E9"], None),
        (["E2", "E7", "E9", "E7", "E2"], "E7"),
        (["E9", "E2", "E9", "E2"], "E9"),
        (["E9", "E9", "E9"], "E9"),
    ],
)
def test_e2_first_repeat(codes, expected):
    assert first_repeat(codes) == expected


@pytest.mark.parametrize(
    ("readings", "k", "expected"),
    [
        ([], 2, False),
        ([7], 2, False),
        ([8, 4, 1], 3, False),
        ([8, 4, 8], 2, True),
        ([8, 4, 8], 1, False),
        ([-3, -3], 1, True),
        ([5, 5, 5], 1, True),
        ([5, 5, 5], 0, False),
        ([4, 1, 2, 4, 4], 1, True),
    ],
)
def test_e3_repeats_within(readings, k, expected):
    assert repeats_within(readings, k) is expected


@pytest.mark.parametrize("readings", [[], [8, 8]])
def test_e3_negative_k_raises_value_error(readings):
    with pytest.raises(ValueError):
        repeats_within(readings, -1)
