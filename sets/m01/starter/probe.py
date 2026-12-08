def final_position(commands: str) -> tuple[int, int]:
    """Return the probe's final (x, y) after reading the commands."""
    raise NotImplementedError("E1: final_position")


def first_out_of_bounds(commands: str, limit: int) -> int | None:
    """Return the index of the first exit from the safe area, or None."""
    raise NotImplementedError("E2: first_out_of_bounds")


def stays_near_home(commands: str) -> bool:
    """Return whether the probe stays within a fixed distance of home."""
    raise NotImplementedError("E3: stays_near_home")
