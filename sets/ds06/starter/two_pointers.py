def pair_in_sorted(sorted_readings: list[int], target: int) -> tuple[int, int] | None:
    """Return distinct indexes whose readings sum to target, or None."""
    raise NotImplementedError("E1: find a pair that hits the target")


def compact_valid(readings: list[float | None]) -> int:
    """Move non-None values to the front in order and return their count."""
    raise NotImplementedError("E2: pack valid readings at the front")


def merge_sorted_logs(a: list[int], b: list[int]) -> list[int]:
    """Return a new sorted list containing every timestamp from both logs."""
    raise NotImplementedError("E3: merge timestamp logs")
