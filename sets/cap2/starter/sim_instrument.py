"""A local, single-station TCP instrument simulator supplied with Capstone 2."""

from __future__ import annotations

import socketserver
from threading import Event, Thread
from types import TracebackType


class SimInstrument:
    IDN = "BenchSim,VoltageSource,1,1.0"

    def __init__(
        self,
        *,
        offset: float = 0.0,
        delay_reply: str | None = None,
        delay_s: float = 0.0,
        drop_reply: str | None = None,
    ) -> None:
        self.voltage = 0.0
        self.output_on = False
        self.commands: list[str] = []
        self._offset = offset
        self._stopping = Event()

        class Handler(socketserver.StreamRequestHandler):
            timeout = 1.0

            def handle(handler) -> None:
                try:
                    for line in handler.rfile:
                        if not line.endswith(b"\n"):
                            break
                        command = line[:-1].decode("utf-8")
                        self.commands.append(command)
                        reply = self._reply(command)
                        if reply is None or command == drop_reply:
                            continue
                        if command == delay_reply and self._stopping.wait(delay_s):
                            continue
                        handler.wfile.write((reply + "\n").encode("utf-8"))
                except (ConnectionError, TimeoutError):
                    return

        self._server = socketserver.TCPServer(("127.0.0.1", 0), Handler)
        self.host, self.port = self._server.server_address
        self._thread = Thread(
            target=self._server.serve_forever,
            kwargs={"poll_interval": 0.01},
            name="cap2-instrument",
        )

    def _reply(self, command: str) -> str | None:
        if command == "*IDN?":
            return self.IDN
        if command == "VOLT?":
            return str(self.voltage)
        if command == "MEAS?":
            return str(self.voltage + self._offset if self.output_on else 0.0)
        if command.startswith("VOLT "):
            self.voltage = float(command[5:])
        elif command in ("OUTP ON", "OUTP OFF"):
            self.output_on = command == "OUTP ON"
        return None

    def __enter__(self) -> SimInstrument:
        self._thread.start()
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        self._stopping.set()
        self._server.shutdown()
        self._thread.join()
        self._server.server_close()


if __name__ == "__main__":
    with SimInstrument() as instrument:
        print(f"Simulator listening on {instrument.host}:{instrument.port}", flush=True)
        try:
            input("Press Enter to stop.\n")
        except (EOFError, KeyboardInterrupt):
            pass
