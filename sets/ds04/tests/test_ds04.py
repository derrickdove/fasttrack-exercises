from pathlib import Path
import subprocess
import sys
from textwrap import dedent

import pytest

from starter.stacks import MinStack, brackets_balanced, days_until_higher


@pytest.mark.parametrize(
    ("command", "expected"),
    [
        ("", True),
        ("x", True),
        ("(", False),
        ("]", False),
        ("READ[ch1]{range(10)}", True),
        ("CAL() RESET[]", True),
        ("READ([ch1)]", False),
        ("READ([ch1})", False),
        (")(", False),
        ("READ[(ch1)", False),
    ],
)
def test_e1_brackets_balanced(command, expected):
    assert brackets_balanced(command) is expected


def test_e2_single_reading():
    stack = MinStack()
    assert stack.push(-4) is None
    assert stack.top() == -4
    assert stack.current_min() == -4
    assert stack.pop() == -4


def test_e2_restores_minimum_when_popping():
    stack = MinStack()
    for reading in [8, -2, -2, 4]:
        stack.push(reading)

    assert stack.top() == 4
    assert stack.current_min() == -2
    for removed, expected_top, expected_min in [(4, -2, -2), (-2, -2, -2), (-2, 8, 8)]:
        assert stack.pop() == removed
        assert stack.top() == expected_top
        assert stack.current_min() == expected_min

    assert stack.pop() == 8
    stack.push(11)
    assert stack.current_min() == 11


def test_e2_fast_minimum_queries():
    child_code = dedent("""
        import sys
        from time import process_time

        from starter.stacks import MinStack

        try:
            stack = MinStack()
            for reading in range(200_000, 0, -1):
                stack.push(reading)

            started = process_time()
            # Check the budget in batches so a full scan per query fails promptly.
            for _ in range(200):
                for _ in range(1000):
                    minimum = stack.current_min()
                elapsed = process_time() - started
                assert elapsed < 1.0, f"Minimum queries exceeded the 1 s CPU limit ({elapsed:.3f} s)"
                assert minimum == 1, "The smallest reading should remain 1"
        except NotImplementedError as error:
            print(error)
            sys.exit(2)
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
        pytest.fail("The minimum-query test child did not finish within 30 s.", pytrace=False)

    if result.returncode == 2:
        raise NotImplementedError(result.stdout.strip())
    assert result.returncode == 0, result.stderr.strip()


@pytest.mark.parametrize("operation", ["pop", "top", "current_min"])
def test_e2_empty_raises_index_error(operation):
    stack = MinStack()
    with pytest.raises(IndexError):
        getattr(stack, operation)()

    stack.push(2)
    assert stack.pop() == 2
    with pytest.raises(IndexError):
        getattr(stack, operation)()


@pytest.mark.parametrize(
    ("readings", "expected"),
    [
        ([], []),
        ([2.5], [0]),
        ([2.5, 1.0, 1.0, 3.0], [3, 2, 1, 0]),
        ([4.0, 2.0, 2.0, 1.0], [0, 0, 0, 0]),
        ([-2.5, -1.5, -0.5], [1, 1, 0]),
        ([3.0, 4.0, 5.0], [1, 1, 0]),
        ([1.0, 1.0, 1.0], [0, 0, 0]),
        ([float("-inf"), 0.0, float("inf")], [1, 1, 0]),
    ],
)
def test_e3_days_until_higher(readings, expected):
    original = readings.copy()
    assert days_until_higher(readings) == expected
    assert readings == original


def test_e3_fast_on_descending_readings():
    child_code = dedent("""
        import sys

        from starter.stacks import days_until_higher
        try:
            result = days_until_higher([float(n) for n in range(100_000, 0, -1)])
        except NotImplementedError as error:
            print(error)
            sys.exit(2)

        assert result == [0] * 100_000, "No descending reading has a higher one later"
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
            "A nested scan is too slow for 100,000 descending readings (15 s limit). "
            "See the New idea section in the ds04 README.",
            pytrace=False,
        )

    # Keep the unfinished exercise recognizable to the set verifier.
    if result.returncode == 2:
        raise NotImplementedError(result.stdout.strip())
    assert result.returncode == 0, result.stderr.strip()
