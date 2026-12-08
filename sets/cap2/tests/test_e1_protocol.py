import socket
from unittest.mock import Mock

import pytest

from starter.bench_station import Instrument
from starter.sim_instrument import SimInstrument


def test_e1_idn_over_tcp():
    with SimInstrument() as sim:
        with Instrument(sim.host, sim.port, timeout=2.0, max_voltage=5) as instrument:
            assert instrument.query("*IDN?") == SimInstrument.IDN


def test_e1_fragments_and_surplus_bytes(monkeypatch):
    sock = Mock()
    sock.recv.side_effect = [b"  Ben", b"ch \n4.2\n"]
    connect = Mock(return_value=sock)
    monkeypatch.setattr(socket, "create_connection", connect)
    instrument = Instrument("127.0.0.1", 12345, timeout=0.4, max_voltage=5)

    instrument.write("OUTP ON")
    assert instrument.query("*IDN?") == "  Bench "
    assert instrument.query("VOLT?") == "4.2"
    assert sock.recv.call_count == 2
    assert [call.args[0] for call in sock.sendall.call_args_list] == [
        b"OUTP ON\n", b"*IDN?\n", b"VOLT?\n",
    ]
    connect.assert_called_once_with(("127.0.0.1", 12345), timeout=0.4)


def test_e1_eof_before_lf_is_connection_error(monkeypatch):
    sock = Mock()
    sock.recv.side_effect = [b"partial reply", b""]
    monkeypatch.setattr(socket, "create_connection", Mock(return_value=sock))

    with Instrument("127.0.0.1", 12345, timeout=0.4, max_voltage=5) as instrument:
        with pytest.raises(ConnectionError):
            instrument.query("*IDN?")
