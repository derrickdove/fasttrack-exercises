def find_reading(sorted_readings: list[int], value: int) -> int:
    """Return the index of any match in the sorted readings, or -1."""
    raise NotImplementedError("E1: find a reading")


def first_at_or_above(sorted_readings: list[float], limit: float) -> int:
    """Return the first index at or above the limit, or the list length."""
    raise NotImplementedError("E2: find the first reading at or above a limit")


def min_sample_rate(burst_sizes: list[int], seconds: int) -> int:
    """Return the smallest positive rate that processes all bursts in time."""
    raise NotImplementedError("E3: find the minimum sample rate")
