import pytest

from starter.probe import final_position, first_out_of_bounds, stays_near_home


@pytest.mark.parametrize(
    ("commands", "expected"),
    [
        ("", (0, 0)),
        ("F", (0, 1)),
        ("L", (0, 0)),
        ("FFRF", (1, 2)),
        ("LF", (-1, 0)),
        ("RRF", (0, -1)),
        ("LLLLF", (0, 1)),
        ("FRFRFRF", (0, 0)),
    ],
)
def test_e1_final_position(commands, expected):
    assert final_position(commands) == expected


def test_e1_invalid_command_names_character_and_index():
    with pytest.raises(ValueError) as error:
        final_position("FR?")
    assert "?" in str(error.value)
    assert "2" in str(error.value)


@pytest.mark.parametrize(
    ("commands", "limit", "expected"),
    [
        ("", 0, None),
        ("L", 0, None),
        ("F", 0, 0),
        ("RFFF", 2, 3),
        ("FF", 2, None),
        ("LFF", 1, 2),
        ("RRFF", 1, 3),
        ("FRRFF", 0, 0),
        ("F?", 0, 0),
    ],
)
def test_e2_first_out_of_bounds(commands, limit, expected):
    assert first_out_of_bounds(commands, limit) == expected


@pytest.mark.parametrize("commands", ["", "?F"])
def test_e2_negative_limit_raises_value_error(commands):
    with pytest.raises(ValueError, match=r"(?i)\blimit\b"):
        first_out_of_bounds(commands, -1)


def test_e2_invalid_command_before_crossing():
    with pytest.raises(ValueError) as error:
        first_out_of_bounds("F?F", 1)
    assert "?" in str(error.value)
    assert "1" in str(error.value)


@pytest.mark.parametrize(
    ("commands", "expected"),
    [
        ("", True),
        ("F", False),
        ("R", True),
        ("FF", False),
        ("FR", True),
        ("FRR", True),
        ("FL", True),
        ("FRRRR", False),
        ("FRFRFRF", True),
        ("FRRFRR", True),
        ("RFRRR", False),
    ],
)
def test_e3_stays_near_home(commands, expected):
    assert stays_near_home(commands) is expected


def test_e3_invalid_command_names_character_and_index():
    with pytest.raises(ValueError) as error:
        stays_near_home("FRf")
    assert "f" in str(error.value)
    assert "2" in str(error.value)
