def count_codes(codes: list[str]) -> dict[str, int]:
    """Return the number of occurrences of each fault code."""
    raise NotImplementedError("E1: count fault codes")


def pair_for_target(readings: list[int], target: int) -> tuple[int, int] | None:
    """Return a matching pair of indexes, choosing the smallest j then i."""
    raise NotImplementedError("E2: find two readings that add to a target")


def group_by_channel(samples: list[tuple[str, float]]) -> dict[str, list[float]]:
    """Return each channel's values in arrival order."""
    raise NotImplementedError("E3: group samples by channel")


def top_channel(samples: list[tuple[str, float]]) -> str | None:
    """Return the most sampled channel, using first appearance to break ties."""
    raise NotImplementedError("E3: find the busiest channel")
