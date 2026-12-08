import json
import socket
from unittest.mock import Mock

import pytest

from starter.bench_station import Instrument, InstrumentTimeout, run_station
from starter.sim_instrument import SimInstrument


@pytest.fixture
def station_config(tmp_path):
    def write_config(sim, **overrides):
        config = {
            "host": sim.host, "port": sim.port, "timeout": 2.0,
            "max_voltage": 6.0, "setpoint": 5.0,
            "min_measurement": 4.75, "max_measurement": 5.25,
        }
        config.update(overrides)
        path = tmp_path / "station.json"
        path.write_text(json.dumps(config), encoding="utf-8")
        return path

    return write_config


@pytest.mark.parametrize(("offset", "passed"), [(0.25, True), (0.5, False)])
def test_e3_end_to_end(station_config, offset, passed):
    with SimInstrument(offset=offset) as sim:
        result = run_station(station_config(sim))

    assert result == {"setpoint": 5.0, "measured": 5.0 + offset, "passed": passed}
    assert sim.commands[0].startswith("VOLT ")
    assert sim.commands[1:] == ["OUTP ON", "MEAS?", "OUTP OFF"]
    assert not sim.output_on


def test_e3_measurement_timeout_still_turns_output_off(station_config):
    with SimInstrument(drop_reply="MEAS?") as sim:
        with pytest.raises(InstrumentTimeout, match=r"MEAS\?"):
            run_station(station_config(sim, timeout=0.2))

    assert sim.commands[1:] == ["OUTP ON", "MEAS?", "OUTP OFF"]
    assert not sim.output_on


def test_e3_context_preserves_body_error():
    with SimInstrument() as sim:
        with pytest.raises(ValueError, match="station aborted"):
            with Instrument(sim.host, sim.port, timeout=2.0, max_voltage=5) as instrument:
                instrument.query("*IDN?")
                instrument.write("OUTP ON")
                raise ValueError("station aborted")

    assert sim.commands == ["*IDN?", "OUTP ON", "OUTP OFF"]
    assert not sim.output_on


def test_e3_write_five_tests(own_test_count):
    if own_test_count < 5:
        raise NotImplementedError(
            "Add at least 5 distinct collected tests with behavioral assertions "
            f"to tests/test_mine.py. Found {own_test_count}."
        )


def test_e3_failed_off_closes_socket_once(monkeypatch):
    sock = Mock()
    sock.sendall.side_effect = BrokenPipeError
    monkeypatch.setattr(socket, "create_connection", Mock(return_value=sock))
    instrument = Instrument("127.0.0.1", 12345, timeout=0.3, max_voltage=5)

    with pytest.raises(BrokenPipeError):
        instrument.close()
    sock.sendall.assert_called_once_with(b"OUTP OFF\n")
    sock.close.assert_called_once_with()

    sock.reset_mock()
    instrument.close()
    assert sock.mock_calls == []
