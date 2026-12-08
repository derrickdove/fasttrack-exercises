"""Complete the instrument driver and station workflow."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from types import TracebackType


class InstrumentTimeout(TimeoutError):
    """An instrument connection, send, or receive timed out."""


class Instrument:
    def __init__(self, host: str, port: int, timeout: float, max_voltage: float) -> None:
        raise NotImplementedError("E1: connect and initialize the receive buffer")

    def write(self, command: str) -> None:
        raise NotImplementedError("E1: send the command and LF")

    def query(self, command: str) -> str:
        raise NotImplementedError("E1: read one entire LF-terminated reply")

    def set_voltage(self, value: float) -> None:
        raise NotImplementedError("E2: validate the voltage before sending VOLT")

    def close(self) -> None:
        raise NotImplementedError("E1: release the socket, then add safe-off in E3")

    def __enter__(self) -> Instrument:
        raise NotImplementedError("E1: return this driver")

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        raise NotImplementedError("E1: close on exit, then preserve the body error in E3")


def run_station(config_path: Path) -> dict[str, float | bool]:
    raise NotImplementedError("E3: load config, set voltage, enable, measure, and check limits")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config", type=Path)
    args = parser.parse_args()
    print(json.dumps(run_station(args.config)))


if __name__ == "__main__":
    main()
