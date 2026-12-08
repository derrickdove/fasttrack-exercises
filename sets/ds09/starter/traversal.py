def reachable(wiring: dict[str, list[str]], start: str) -> set[str]:
    """Return all instruments reachable from start, including start."""
    raise NotImplementedError("E1: find where a command can go")


def fewest_hops(wiring: dict[str, list[str]], start: str, goal: str) -> int | None:
    """Return the fewest hops from start to goal, or None if unreachable."""
    raise NotImplementedError("E2: find the shortest route")


def count_faulty_regions(grid: list[str]) -> int:
    """Return the number of four-connected regions of faulty cells."""
    raise NotImplementedError("E3: count separate faulty regions")
