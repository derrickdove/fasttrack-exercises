import socket
from unittest.mock import Mock

import pytest

from starter.bench_station import Instrument, InstrumentTimeout
from starter.sim_instrument import SimInstrument


def test_e2_missing_reply_times_out():
    with SimInstrument(drop_reply="*IDN?") as sim:
        with Instrument(sim.host, sim.port, timeout=0.2, max_voltage=5) as instrument:
            with pytest.raises(InstrumentTimeout, match=r"\*IDN\?"):
                instrument.query("*IDN?")


def test_e2_connect_timeout_becomes_custom_error(monkeypatch):
    connect = Mock(side_effect=TimeoutError)
    monkeypatch.setattr(socket, "create_connection", connect)

    with pytest.raises(InstrumentTimeout):
        Instrument("127.0.0.1", 12345, timeout=0.3, max_voltage=5)


def test_e2_setpoint_ceiling():
    with SimInstrument() as sim:
        with Instrument(sim.host, sim.port, timeout=2.0, max_voltage=5) as instrument:
            instrument.set_voltage(5)
            with pytest.raises(ValueError):
                instrument.set_voltage(5.01)
            assert float(instrument.query("VOLT?")) == 5
    voltage_commands = [cmd for cmd in sim.commands if cmd.startswith("VOLT ")]
    assert len(voltage_commands) == 1


def test_e2_send_timeout_includes_command(monkeypatch):
    sock = Mock()
    sock.sendall.side_effect = [TimeoutError("send timed out"), None]
    monkeypatch.setattr(socket, "create_connection", Mock(return_value=sock))

    with Instrument("127.0.0.1", 12345, timeout=0.3, max_voltage=5) as instrument:
        with pytest.raises(InstrumentTimeout, match=r"OUTP ON"):
            instrument.write("OUTP ON")
