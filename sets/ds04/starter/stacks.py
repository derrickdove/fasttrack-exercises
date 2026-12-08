def brackets_balanced(command: str) -> bool:
    """Return whether the command's brackets are balanced."""
    raise NotImplementedError("E1: match command brackets")


class MinStack:
    """A stack of integers that can report its current minimum."""

    def __init__(self) -> None:
        pass

    def push(self, x: int) -> None:
        """Put x on top of the stack."""
        raise NotImplementedError("E2: push a reading")

    def pop(self) -> int:
        """Remove and return the top reading, or raise IndexError if empty."""
        raise NotImplementedError("E2: pop a reading")

    def top(self) -> int:
        """Return the top reading, or raise IndexError if empty."""
        raise NotImplementedError("E2: peek at the top reading")

    def current_min(self) -> int:
        """Return the smallest reading, or raise IndexError if empty."""
        raise NotImplementedError("E2: report the current minimum")


def days_until_higher(readings: list[float]) -> list[int]:
    """Return distances to the next strictly higher reading, or 0 if none.

    Readings can be any floats except NaN.
    """
    raise NotImplementedError("E3: find the wait for higher readings")
