def has_duplicate(readings: list[int]) -> bool:
    """Return whether any reading occurs more than once."""
    raise NotImplementedError("E1: flag a repeated reading")


def first_repeat(codes: list[str]) -> str | None:
    """Return the first fault code to recur, or None if no code recurs."""
    raise NotImplementedError("E2: report the first fault code to recur")


def repeats_within(readings: list[int], k: int) -> bool:
    """Return whether equal readings occur at distinct indexes at most k apart."""
    raise NotImplementedError("E3: catch readings that recur nearby")
