"""Google Flights HTML parser.

TODO: The previous Skyscanner-specific parser was removed when this project
moved to scraping Google Flights search results (URLs generated via the
go-flights CLI). Google Flights' markup/selectors still need to be
identified before real parsing logic can be implemented here.
"""
import logging

logger = logging.getLogger(__name__)


class FlightParser:
    """Placeholder parser for Google Flights search result pages."""

    def parse_from_file(self, file_path: str) -> dict:
        logger.warning("Google Flights parsing is not implemented yet (TODO).")
        return {}
