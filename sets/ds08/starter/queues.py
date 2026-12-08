def process_commands(commands: list[str]) -> list[str]:
    """Return commands in execution order, deferring each RETRY entry once."""
    raise NotImplementedError("E1: process the command queue")


class RecentReadings:
    """Keep the newest readings up to a fixed capacity."""

    def __init__(self, maxlen: int) -> None:
        """Start with an empty history. Raise ValueError if maxlen < 1."""
        raise NotImplementedError("E2: initialize the reading history")

    def add(self, x: float) -> None:
        """Save x, dropping the oldest reading if the history is full."""
        raise NotImplementedError("E2: add a reading")

    def average(self) -> float:
        """Return the mean of the retained readings. Raise ValueError if empty."""
        raise NotImplementedError("E2: average the recent readings")

    def items(self) -> list[float]:
        """Return a fresh list of the retained readings, oldest first."""
        raise NotImplementedError("E2: list the recent readings")


def bench_schedule(jobs: list[tuple[str, int]], slice_ms: int) -> list[str]:
    """Return job names in round-robin completion order."""
    raise NotImplementedError("E3: simulate the bench schedule")
