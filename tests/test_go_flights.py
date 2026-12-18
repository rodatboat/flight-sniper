"""Tests for the go_flights CLI wrapper."""
from unittest.mock import patch, MagicMock

from flight_sniper.go_flights import build_flight_url


def _mock_result(stdout):
    result = MagicMock()
    result.stdout = stdout
    return result


@patch("flight_sniper.go_flights.subprocess.run")
def test_build_flight_url_one_way(mock_run):
    mock_run.return_value = _mock_result(
        "https://www.google.com/travel/flights/search?tfs=abc&curr=USD&hl=en\n"
    )

    url = build_flight_url("DFW", "MIA", "2026-09-03")

    assert url == "https://www.google.com/travel/flights/search?tfs=abc&curr=USD&hl=en"
    args = mock_run.call_args[0][0]
    assert args[args.index("-from") + 1] == "DFW"
    assert args[args.index("-to") + 1] == "MIA"
    assert args[args.index("-date") + 1] == "2026-09-03"
    assert "-return" not in args
    assert "-trip" not in args
    assert "-airlines" not in args


@patch("flight_sniper.go_flights.subprocess.run")
def test_build_flight_url_round_trip_with_airlines(mock_run):
    mock_run.return_value = _mock_result(
        "https://www.google.com/travel/flights/search?tfs=xyz&curr=USD&hl=en\n"
    )

    url = build_flight_url(
        "DFW",
        "MIA",
        "2026-09-03",
        return_date="2026-09-08",
        trip="round-trip",
        airlines="AA,DL",
    )

    assert url == "https://www.google.com/travel/flights/search?tfs=xyz&curr=USD&hl=en"
    args = mock_run.call_args[0][0]
    assert args[args.index("-return") + 1] == "2026-09-08"
    assert args[args.index("-trip") + 1] == "round-trip"
    assert args[args.index("-airlines") + 1] == "AA,DL"
