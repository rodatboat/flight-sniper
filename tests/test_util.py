"""Tests for flight_sniper.util."""
from flight_sniper.util import validate_iata


def test_validate_iata_known_code():
    assert validate_iata("DFW") is True
    assert validate_iata("dfw") is True


def test_validate_iata_unknown_code():
    assert validate_iata("ZZZ") is False
