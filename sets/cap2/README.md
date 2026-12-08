# Capstone 2 — Bench station over TCP

**Day 57 · 60 minutes · Python · simulated instrument**

Build a voltage test station for a supplied simulator. Reuse the driver ideas
from d19, context-manager cleanup from d20, TCP/LF framing from d23, and
partial-read reasoning from d29. Use the standard library and pytest. The
tracker brief also covers the Day 58 C++ sample buffer and the demo.

## Files

- `starter/bench_station.py` contains the driver and station stubs plus a supplied CLI.
- `starter/sim_instrument.py` runs the simulator. Leave it as supplied.
- `tests/test_e1_protocol.py`, `test_e2_guardrails.py`, and `test_e3_station.py` are the acceptance tests.
- `tests/test_mine.py` is where you add at least five tests of your own.

## Simulator

Use `with SimInstrument(*, offset=0.0, delay_reply=None, delay_s=0.0, drop_reply=None) as sim`
from `starter.sim_instrument` in tests. It listens at `(sim.host, sim.port)` on
`127.0.0.1` with an OS-assigned port. It starts at 0 V with output OFF.
The simulator accepts this UTF-8, LF-terminated command set.

| Command | Effect or reply |
| --- | --- |
| `*IDN?` | `BenchSim,VoltageSource,1,1.0` |
| `VOLT <value>` | Store the float setpoint |
| `VOLT?` | Return the setpoint |
| `MEAS?` | Return setpoint plus offset when ON, or 0.0 when OFF |
| `OUTP ON` / `OUTP OFF` | Enable or disable the output |

Only queries produce replies. A reply selected by exact command for
`drop_reply` is omitted. A reply selected for `delay_reply` waits `delay_s`
seconds. Use one simulator instance per test. Complete a query to confirm the
simulator accepted the connection before checking a sequence of writes.
Inspect `sim.commands` and `sim.output_on` after the simulator context exits
and joins its thread.

## E1 · Connect and frame commands (15 minutes)

- `Instrument(host: str, port: int, timeout: float, max_voltage: float)` opens
  one socket immediately using `socket.create_connection((host, port), timeout=timeout)`.
  The timeout is in seconds and also applies to each send and receive.
- `write(command: str) -> None` sends UTF-8 command text plus one LF using
  `sendall`. The caller supplies a single command without CR or LF.
- `query(command: str) -> str` sends one command, reads through the first LF,
  and returns the decoded text without the LF. Preserve spaces and any bytes
  after that LF for the next query. If the peer closes before LF, raise
  `ConnectionError`. Only one query may be in flight.
- For E1, implement `close() -> None` to release the socket idempotently and
  the context manager to return the driver and call `close` on exit.

## E2 · Bound the wait and the setpoint (15 minutes)

- Wrap connect, send, and receive timeouts in `InstrumentTimeout` (a
  `TimeoutError` subclass). Include the command text for send/receive
  timeouts. Other socket errors propagate. After a query fails, close the
  driver instead of issuing another query.
- `set_voltage(value: float) -> None` raises `ValueError` before sending for
  values outside the inclusive interval from 0 to `max_voltage`, including
  NaN and infinity. Otherwise send `VOLT <value>`. Use this method for
  setpoints. The lower-level `write` and `query` handle framing.

## E3 · Run a station test and leave output OFF (20 minutes)

- Extend `close() -> None` to attempt `OUTP OFF` once before releasing the
  socket, even after a command fails. Release it if the OFF send raises.
  Repeated closes do nothing. `__enter__() -> Instrument` returns the driver.
  `__exit__(exc_type, exc_value, traceback) -> None` calls `close()` every time.
  Let the body exception propagate if cleanup also raises a socket error.
  Otherwise let an OFF send error propagate to the caller. OFF is a write-only
  command, so a broken connection can prevent the simulator from receiving it.
- `run_station(config_path: Path) -> dict[str, float | bool]` loads the UTF-8
  JSON config below. Assume a valid schema, finite numeric values, a positive
  timeout, a nonnegative voltage ceiling, and ordered measurement bounds.
  Inside the driver context, set the voltage, send `OUTP ON`, and query
  `MEAS?` once. Convert the reply to a float. Return exactly
  `{"setpoint": float, "measured": float, "passed": bool}`, including both
  measurement limits in the passing range. File, JSON, and driver errors
  propagate.

## Write your own tests and run the set (10 minutes)

Add at least five distinct `test_e3_*` functions to `tests/test_mine.py`. In
each collected test, assert a result from `starter.bench_station` or use
`pytest.raises` around a call to it. You can put the assertion in a module-level
helper in the same file or assert on a starter result returned by such a helper
or a pytest fixture. The assertion must run and check an expected result.
Assertions such as `assert True` and `assert result == result` earn no credit.
Each function counts once, and all of its collected cases must pass. Try closing twice, running the station
at zero volts, or passing an invalid config setpoint. Use temporary files for
configs. Allow two seconds for TCP
success checks and use short deadlines for intentional timeout checks.

From the repo root, run the tests as you complete each milestone.

```powershell
python -m pytest sets/cap2/tests/test_e1_protocol.py -q
python -m pytest sets/cap2/tests/test_e2_guardrails.py -q
python -m pytest sets/cap2/tests/test_e3_station.py -q -k "not write_five_tests"
python -m pytest sets/cap2 -q
```

The set is complete when E1–E3 and your five tests pass. Show a passing
measurement and the dropped-reply safe-off test in your demo.

## Try the CLI

In one terminal, run `python -m sets.cap2.starter.sim_instrument`. Save the
following JSON as `station.json` and replace port 0 with the port printed by the
simulator. In a second terminal, run
`python -m sets.cap2.starter.bench_station station.json`.

```json
{
  "host": "127.0.0.1",
  "port": 0,
  "timeout": 0.5,
  "max_voltage": 6.0,
  "setpoint": 5.0,
  "min_measurement": 4.75,
  "max_measurement": 5.25
}
```

Expect `{"setpoint": 5.0, "measured": 5.0, "passed": true}`. Stop the simulator
with Enter. Use the tracker brief for the branch, commit, and Day 58 demo.
