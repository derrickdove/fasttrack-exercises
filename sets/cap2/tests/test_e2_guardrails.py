from unittest.mock import Mock

import pytest

from starter.bench_station import Instrument, InstrumentTimeout
from starter.sim_instrument import SimInstrument


def test_e2_missing_reply_times_out():
    with SimInstrument(drop_reply="*IDN?") as sim:
        with Instrument(sim.host, sim.port, timeout=0.2, max_voltage=5) as instrument:
            with pytest.raises(InstrumentTimeout, match=r"\*IDN\?"):
                instrument.query("*IDN?")


def test_e2_connect_timeout_becomes_custom_error(patch_create_connection):
    connect = Mock(side_effect=TimeoutError)
    patch_create_connection(connect)

    with pytest.raises(InstrumentTimeout):
        Instrument("127.0.0.1", 12345, timeout=0.3, max_voltage=5)


@pytest.mark.parametrize("ceiling, setpoint", [(0.0, 0.0), (7.5, 7.5), (7.5, 2.75)])
def test_e2_valid_setpoints(ceiling, setpoint):
    with SimInstrument() as sim:
        with Instrument(sim.host, sim.port, timeout=2.0, max_voltage=ceiling) as instrument:
            instrument.set_voltage(setpoint)
            actual = float(instrument.query("VOLT?"))
            assert actual == setpoint, f"Expected the simulator to store {setpoint} V, got {actual} V."
    voltage_commands = [cmd for cmd in sim.commands if cmd.startswith("VOLT ")]
    assert len(voltage_commands) == 1, f"Expected one VOLT command, got {voltage_commands!r}."


@pytest.mark.parametrize(
    "setpoint", [2.76, -0.01, float("nan"), float("inf"), -float("inf")],
    ids=["above-ceiling", "negative", "nan", "positive-infinity", "negative-infinity"],
)
def test_e2_invalid_setpoints_are_rejected_before_writing(patch_create_connection, setpoint):
    sock = Mock()
    patch_create_connection(Mock(return_value=sock))

    with Instrument("127.0.0.1", 12345, timeout=0.4, max_voltage=2.75) as instrument:
        with pytest.raises(ValueError):
            instrument.set_voltage(setpoint)
        sent = sock.sendall.call_args_list
        assert sent == [], f"Expected no writes for invalid setpoint {setpoint!r}, got {sent!r}."


def test_e2_send_timeout_includes_command(patch_create_connection):
    sock = Mock()
    sock.sendall.side_effect = [TimeoutError("send timed out"), None]
    patch_create_connection(Mock(return_value=sock))

    with Instrument("127.0.0.1", 12345, timeout=0.3, max_voltage=5) as instrument:
        with pytest.raises(InstrumentTimeout, match=r"OUTP ON"):
            instrument.write("OUTP ON")
