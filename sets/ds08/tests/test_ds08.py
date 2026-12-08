import pytest

from starter.queues import RecentReadings, bench_schedule, process_commands


@pytest.mark.parametrize(
    ("commands", "expected"),
    [
        ([], []),
        (["READ"], ["READ"]),
        (["RETRY:READ"], ["READ"]),
        (["ZERO", "READ", "SAVE"], ["ZERO", "READ", "SAVE"]),
        (["RETRY:READ", "ZERO", "RETRY:READ", "SAVE"], ["ZERO", "SAVE", "READ", "READ"]),
        (["RETRY:RETRY:READ", "RETRY:", "SAVE"], ["SAVE", "RETRY:READ", ""]),
        (["retry:READ", " XRETRY:READ", ""], ["retry:READ", " XRETRY:READ", ""]),
        (["RETRY:READ", "RETRY:ZERO"], ["READ", "ZERO"]),
    ],
)
def test_e1_process_commands(commands, expected):
    original = commands.copy()
    result = process_commands(commands)
    assert result == expected
    assert commands == original
    assert result is not commands


@pytest.mark.parametrize("batch", ["ordinary", "mixed"])
def test_e1_queue_work_scales_linearly(batch):
    size = 8_192
    reads = 0

    class CountedBatch(list):
        def charge(self, count):
            nonlocal reads
            reads += count
            assert reads <= 8 * size, f"Read {reads:,} commands for a batch of {size:,}."

        def __iter__(self):
            self.charge(len(self))
            return super().__iter__()

        def __getitem__(self, index):
            result = super().__getitem__(index)
            self.charge(len(result) if isinstance(index, slice) else 1)
            return result

    if batch == "mixed":
        original = ["RETRY:RETRY:READ", "ZERO", "RETRY:", "SAVE"] * (size // 4)
        expected = ["ZERO", "SAVE"] * (size // 4) + ["RETRY:READ", ""] * (size // 4)
    else:
        original = ["ZERO", "SAVE"] * (size // 2)
        expected = original
    commands = CountedBatch(original)
    result = process_commands(commands)
    assert result == expected, f"Expected all {size:,} commands in execution order."
    assert result is not commands, "Expected a new result list."
    assert commands == original, "Expected the input commands to stay unchanged."


@pytest.mark.parametrize(
    ("maxlen", "readings", "expected", "mean"),
    [
        (3, [7], [7], 7.0),
        (3, [1, -2.5], [1, -2.5], -0.75),
        (2, [12, 6, 8], [6, 8], 7.0),
        (1, [4, -2], [-2], -2.0),
        (3, [5, 9, 9, 4], [9, 9, 4], 22 / 3),
    ],
)
def test_e2_recent_readings(maxlen, readings, expected, mean):
    recent = RecentReadings(maxlen)
    for reading in readings:
        assert recent.add(reading) is None
    assert recent.items() == expected
    average = recent.average()
    assert isinstance(average, float)
    assert average == pytest.approx(mean)


def test_e2_empty_history():
    recent = RecentReadings(2)
    assert recent.items() == []
    with pytest.raises(ValueError):
        recent.average()


def test_e2_items_is_a_snapshot():
    recent = RecentReadings(2)
    recent.add(6)
    snapshot = recent.items()
    recent.add(8)
    assert snapshot == [6]
    snapshot.append(9)
    assert recent.items() == [6, 8]


@pytest.mark.parametrize("maxlen", [0, -1])
def test_e2_invalid_capacity_raises_value_error(maxlen):
    with pytest.raises(ValueError):
        RecentReadings(maxlen)


@pytest.mark.parametrize(
    ("jobs", "slice_ms", "expected"),
    [
        ([], 2, []),
        ([("scope", 3)], 5, ["scope"]),
        ([("scope", 7)], 2, ["scope"]),
        ([("scope", 2), ("meter", 1)], 2, ["scope", "meter"]),
        ([("scope", 5), ("meter", 2), ("supply", 4)], 2, ["meter", "supply", "scope"]),
        ([("scope", 6), ("meter", 5), ("supply", 3)], 3, ["supply", "scope", "meter"]),
        ([("scope", 5), ("scope", 2), ("meter", 3)], 2, ["scope", "meter", "scope"]),
    ],
)
def test_e3_bench_schedule(jobs, slice_ms, expected):
    original = jobs.copy()
    assert bench_schedule(jobs, slice_ms) == expected
    assert jobs == original


@pytest.mark.parametrize(
    ("jobs", "slice_ms"),
    [
        ([], 0),
        ([("scope", 1)], -1),
        ([("scope", 0)], 2),
        ([("scope", 1), ("meter", -3)], 2),
    ],
)
def test_e3_invalid_time_raises_value_error(jobs, slice_ms):
    with pytest.raises(ValueError):
        bench_schedule(jobs, slice_ms)
