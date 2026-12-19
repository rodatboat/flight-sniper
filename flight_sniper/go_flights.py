"""Wrapper around the go-flights CLI binary for building Google Flights search URLs.

The go-flights binary (see bin/go-flights) builds a Google Flights search URL
and prints it to stdout. This module shells out to that binary instead of
re-implementing URL construction in Python.
"""
import os
import shutil
import logging
import subprocess

logger = logging.getLogger(__name__)

# Path or name of the go-flights binary. Defaults to relying on PATH (e.g. the
# Docker image installs it at /usr/local/bin/go-flights).
GO_FLIGHTS_BIN = os.getenv("GO_FLIGHTS_BIN", "go-flights")


def build_flight_url(
    from_airport: str,
    to_airport: str,
    depart_date: str,
    return_date: str | None = None,
    trip: str | None = None,
    adults: int = 1,
    children: int = 0,
    infants_in_seat: int = 0,
    infants_on_lap: int = 0,
    cabin_class: str = "economy",
    currency: str = "USD",
    lang: str = "en",
    max_stops: int = 3,
    airlines: str | None = None,
    depart_from: int | None = None,
    depart_to: int | None = None,
    arrive_from: int | None = None,
    arrive_to: int | None = None,
    mode: str | None = None,
    sort: str | None = None,
) -> str:
    """Build a Google Flights search URL by invoking the go-flights binary.

    Args:
        from_airport: Departure airport IATA code, e.g. DFW.
        to_airport: Arrival airport IATA code, e.g. MIA.
        depart_date: Departure date as YYYY-MM-DD.
        return_date: Optional return date as YYYY-MM-DD; adds a return leg.
        trip: Optional trip type: "one-way" or "round-trip".
        adults: Number of adults.
        children: Number of children.
        infants_in_seat: Number of infants in seat.
        infants_on_lap: Number of infants on lap.
        cabin_class: Cabin class: economy, premium-economy, business, first.
        currency: ISO 4217 currency code, e.g. USD.
        lang: Language tag, e.g. en, es.
        max_stops: Maximum number of stops.
        airlines: Optional comma-separated airline codes, e.g. AA,DL.
        depart_from: Optional earliest departure hour (0-23).
        depart_to: Optional latest departure hour (1-24).
        arrive_from: Optional earliest arrival hour (0-23).
        arrive_to: Optional latest arrival hour (1-24).
        mode: Optional result tab: "best" or "cheapest".
        sort: Optional result order: top-flights, price, departure, arrival,
            duration, or emissions.

    Returns:
        The Google Flights search URL printed by go-flights.

    Raises:
        FileNotFoundError: If the go-flights binary cannot be found.
        subprocess.CalledProcessError: If go-flights exits with an error.
    """
    binary = shutil.which(GO_FLIGHTS_BIN) or GO_FLIGHTS_BIN

    args = [
        binary,
        "-from", from_airport,
        "-to", to_airport,
        "-date", depart_date,
        "-adults", str(adults),
        "-children", str(children),
        "-infants-in-seat", str(infants_in_seat),
        "-infants-on-lap", str(infants_on_lap),
        "-class", cabin_class,
        "-currency", currency,
        "-lang", lang,
        "-max-stops", str(max_stops),
    ]
    if return_date:
        args += ["-return", return_date]
    if trip:
        args += ["-trip", trip]
    if airlines:
        args += ["-airlines", airlines]
    if depart_from is not None:
        args += ["-depart-from", str(depart_from)]
    if depart_to is not None:
        args += ["-depart-to", str(depart_to)]
    if arrive_from is not None:
        args += ["-arrive-from", str(arrive_from)]
    if arrive_to is not None:
        args += ["-arrive-to", str(arrive_to)]
    if mode:
        args += ["-mode", mode]
    if sort:
        args += ["-sort", sort]

    logger.info(f"Running: {' '.join(args)}")
    result = subprocess.run(args, capture_output=True, text=True, check=True)
    url = result.stdout.strip()
    logger.info(f"Generated URL: {url}")
    return url
