"""Utility functions for Flight Sniper."""
import logging

import airportsdata

logger = logging.getLogger(__name__)

airports = airportsdata.load("IATA")


def validate_iata(code: str) -> bool:
    """Return True if code is a known IATA airport code."""
    return code.upper() in airports
