"""Load bench measurements, check their limits, and write a text report."""
from argparse import ArgumentParser
from pathlib import Path


def load_limits(path: Path) -> dict:
    """Read the UTF-8 JSON mapping channel names to min/max bounds."""
    raise NotImplementedError("E1: load the limits")


def read_measurements(path: Path, limits: dict) -> tuple[list[dict], list[dict]]:
    """Return lists of valid readings and rejected rows, in CSV order."""
    raise NotImplementedError("E1: parse and validate the rows")


def within_limits(channel: str, value: float, limits: dict) -> bool:
    """Return whether a valid reading is between its channel's bounds."""
    raise NotImplementedError("E2: compare against both bounds")


def build_report(readings: list[dict], rejected: list[dict], limits: dict) -> dict:
    """Summarize the run and include the rows that need attention."""
    raise NotImplementedError("E3: build the report dictionary")


def write_report(path: Path, report: dict) -> None:
    """Write the summary and row diagnostics as UTF-8 text."""
    raise NotImplementedError("E3: write the report")


def check_file(csv_path: Path, limits_path: Path, report_path: Path) -> dict:
    """Run the checker, write the summary, and return the report dictionary."""
    raise NotImplementedError("E3: connect the steps")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("csv_path", type=Path)
    parser.add_argument("limits_path", type=Path)
    parser.add_argument("report_path", type=Path)
    args = parser.parse_args()
    check_file(args.csv_path, args.limits_path, args.report_path)
