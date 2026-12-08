def order_samples(samples: list[tuple[str, int, float]]) -> list[tuple[str, int, float]]:
    """Return samples ordered by channel and time, preserving ties."""
    raise NotImplementedError("E1: order channel samples")


def merge_windows(windows: list[tuple[int, int]]) -> list[tuple[int, int]]:
    """Merge overlapping or touching windows and reject reversed windows."""
    raise NotImplementedError("E2: merge fault windows")


def uncovered_gaps(
    windows: list[tuple[int, int]], start: int, end: int
) -> list[tuple[int, int]]:
    """Return uncovered integer tick ranges and reject reversed ranges."""
    raise NotImplementedError("E3: find uncovered ticks")
