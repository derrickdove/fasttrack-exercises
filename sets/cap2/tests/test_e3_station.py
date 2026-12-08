import json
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


@pytest.mark.parametrize(
    "setpoint, offset, low, high, passed",
    [
        pytest.param(2.75, -0.5, 2.25, 3.0, True, id="lower-bound"),
        pytest.param(2.75, -0.625, 2.25, 3.0, False, id="below-lower-bound"),
        pytest.param(4.0, 0.5, 3.75, 4.5, True, id="upper-bound"),
        pytest.param(4.0, 0.625, 3.75, 4.5, False, id="above-upper-bound"),
    ],
)
def test_e3_end_to_end(station_config, setpoint, offset, low, high, passed):
    with SimInstrument(offset=offset) as sim:
        result = run_station(
            station_config(sim, setpoint=setpoint, min_measurement=low, max_measurement=high)
        )

    expected = {"setpoint": setpoint, "measured": setpoint + offset, "passed": passed}
    assert result == expected, f"Expected station result {expected!r} for [{low}, {high}], got {result!r}."
    assert sim.commands[1:] == ["OUTP ON", "MEAS?", "OUTP OFF"], (
        f"Expected VOLT, OUTP ON, MEAS?, then OUTP OFF, got {sim.commands!r}."
    )
    assert sim.commands[0].startswith("VOLT "), f"Expected VOLT first, got {sim.commands[0]!r}."
    assert sim.voltage == setpoint, f"Expected the simulator setpoint {setpoint} V, got {sim.voltage} V."
    assert not sim.output_on, "Expected the simulator output to be OFF after the run, got ON."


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


def test_e3_write_five_tests(own_test_gate_cases, request):
    own_test_gate_cases()
    request.getfixturevalue("own_test_gate")


def test_e3_failed_off_closes_socket_once(patch_create_connection):
    sock = Mock()
    sock.sendall.side_effect = BrokenPipeError
    patch_create_connection(Mock(return_value=sock))
    instrument = Instrument("127.0.0.1", 12345, timeout=0.3, max_voltage=5)

    with pytest.raises(BrokenPipeError):
        instrument.close()
    sock.sendall.assert_called_once_with(b"OUTP OFF\n")
    sock.close.assert_called_once_with()

    sock.reset_mock()
    instrument.close()
    assert sock.mock_calls == []


def test_e3_failed_off_preserves_the_original_body_error(patch_create_connection):
    sock = Mock()
    sock.sendall.side_effect = BrokenPipeError("OFF send failed")
    patch_create_connection(Mock(return_value=sock))
    instrument = Instrument("127.0.0.1", 12345, timeout=0.3, max_voltage=5)
    body_error = ValueError("station aborted")

    with pytest.raises(ValueError) as raised:
        with instrument:
            raise body_error

    assert raised.value is body_error, f"Expected the original body error, got {raised.value!r}."
    instrument.close()
    sock.sendall.assert_called_once_with(b"OUTP OFF\n")
    sock.close.assert_called_once_with()
