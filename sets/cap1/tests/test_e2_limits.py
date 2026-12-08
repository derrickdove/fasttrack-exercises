import pytest

from starter.bench_checker import within_limits


@pytest.mark.parametrize(
    "channel, value, expected",
    [
        ("voltage", 4.7, False),
        ("voltage", 4.8, True),
        ("voltage", 5.0, True),
        ("voltage", 5.2, True),
        ("voltage", 5.3, False),
        ("temperature", 5.0, False),
    ],
)
def test_e2_inclusive_channel_limits(channel, value, expected):
    limits = {"voltage": {"min": 4.8, "max": 5.2}, "temperature": {"min": 10, "max": 35}}
    assert within_limits(channel, value, limits) is expected


@pytest.mark.parametrize(
    "low, high, expected",
    [(-2.5, -2.5, True), (-2.0, 0.0, False), (-4.0, -3.0, False)],
)
def test_e2_limits_come_from_the_current_mapping(low, high, expected):
    limits = {"voltage": {"min": low, "max": high}}
    actual = within_limits("voltage", -2.5, limits)

    assert actual is expected, f"Expected -2.5 within [{low}, {high}] to be {expected}, got {actual!r}."
