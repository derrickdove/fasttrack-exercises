from unittest.mock import Mock

import pytest

from starter.bench_station import Instrument
from starter.sim_instrument import SimInstrument


def test_e1_idn_over_tcp():
    with SimInstrument() as sim:
        with Instrument(sim.host, sim.port, timeout=2.0, max_voltage=5) as instrument:
            assert instrument.query("*IDN?") == SimInstrument.IDN


def test_e1_fragments_and_surplus_bytes(patch_create_connection):
    sock = Mock()
    sock.recv.side_effect = [b"  Caf\xc3", b"\xa9 \n4.2\n"]
    connect = Mock(return_value=sock)
    patch_create_connection(connect)
    instrument = Instrument("127.0.0.1", 12345, timeout=0.4, max_voltage=5)

    instrument.write("ÉTAT")
    reply = instrument.query("ÉTAT?")
    assert reply == "  Café ", f"Expected the UTF-8 reply '  Café ', got {reply!r}."
    surplus = instrument.query("VOLT?")
    assert surplus == "4.2", f"Expected the buffered reply '4.2', got {surplus!r}."
    assert sock.recv.call_count == 2, f"Expected two socket reads, got {sock.recv.call_count}."
    expected = [b"\xc3\x89TAT\n", b"\xc3\x89TAT?\n", b"VOLT?\n"]
    sent = [call.args[0] for call in sock.sendall.call_args_list]
    assert sent == expected, f"Expected UTF-8 commands with one LF each {expected!r}, got {sent!r}."
    connect.assert_called_once_with(("127.0.0.1", 12345), timeout=0.4)


def test_e1_eof_before_lf_is_connection_error(patch_create_connection):
    sock = Mock()
    sock.recv.side_effect = [b"partial reply", b""]
    patch_create_connection(Mock(return_value=sock))

    with Instrument("127.0.0.1", 12345, timeout=0.4, max_voltage=5) as instrument:
        with pytest.raises(ConnectionError):
            instrument.query("*IDN?")
