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


def test_e1_nested_bracket_work_scales_linearly():
    reads = 0

    class CountedCommand(str):
        def charge(self, amount):
            nonlocal reads
            reads += amount
            assert reads <= 8 * len(self), "Read the command in a single pass with a stack."

        def __iter__(self):
            self.charge(len(self))
            return iter(str(self))

        def __getitem__(self, index):
            result = super().__getitem__(index)
            self.charge(len(result))
            return result

    depth = 4_096
    command = CountedCommand("([{READ" * depth + "}])" * depth)
    result = brackets_balanced(command)
    assert result is True, f"Expected {depth:,} correctly nested groups to balance, got {result!r}."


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


def _exercise_stack_updates(readings):
    stack = MinStack()
    first = readings[0]
    for reading in readings:
        stack.push(reading)
        expected = min(first, reading)
        minimum = stack.current_min()
        assert minimum == expected, f"Expected a minimum of {expected}, got {minimum}."

    for index in range(len(readings) - 1, -1, -1):
        reading = readings[index]
        top = stack.top()
        removed = stack.pop()
        assert (top, removed) == (reading, reading), (
            f"Expected top and pop to return {reading}, got {top} and {removed}."
        )
        if index:
            expected = min(first, readings[index - 1])
            minimum = stack.current_min()
            assert minimum == expected, f"Expected the restored minimum {expected}, got {minimum}."


def test_e2_updates_and_queries_scale_linearly():
    size = 2_048
    budget = 48 * size
    comparisons = 0

    def counted(method):
        def compare(self, other):
            nonlocal comparisons
            comparisons += 1
            assert comparisons <= budget, (
                f"Expected at most {budget:,} comparisons while using the stack; observed {comparisons:,}. "
                "Avoid rescanning the stack during pushes, pops or queries."
            )
            return method(self, other)

        return compare

    methods = ("__eq__", "__ne__", "__lt__", "__le__", "__gt__", "__ge__")
    operations = {name: counted(getattr(int, name)) for name in methods}
    reading = type("Reading", (int,), {**operations, "__hash__": int.__hash__})
    readings = [reading(value) for value in range(1, size + 1)]
    _exercise_stack_updates(readings)
    _exercise_stack_updates(readings[::-1])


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


def test_e3_linear_work_on_descending_readings():
    size = 4_096
    budget = 4 * size
    comparisons = 0

    def counted(method):
        def compare(self, other):
            nonlocal comparisons
            comparisons += 1
            assert comparisons <= budget, (
                f"Expected at most {budget:,} reading comparisons; observed {comparisons:,}."
            )
            return method(self, other)

        return compare

    methods = ("__lt__", "__le__", "__gt__", "__ge__")
    reading = type("Reading", (float,), {name: counted(getattr(float, name)) for name in methods})
    result = days_until_higher([reading(value) for value in range(size, 0, -1)])

    assert result == [0] * size, "Expected zero waits because no descending reading has a higher one later."
