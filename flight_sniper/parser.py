"""Google Flights HTML parser.

Saved search pages embed their data in AF_initDataCallback({key: 'ds:N', ...})
script blocks. The search results are in ds:1, which google_payload parses.
"""
import json
import logging
import re
from pathlib import Path

from .google_payload import parse_search_results

logger = logging.getLogger(__name__)

SEARCH_RESULTS_KEY = "ds:1"
_AF_RE = re.compile(
    r"AF_initDataCallback\(\{key: '(ds:\d+)', hash: '[^']*', data:(.*?), sideChannel: \{\}\}\);",
    re.S,
)


class FlightParser:
    """Parses a saved Google Flights search page into a dict."""

    def parse_from_file(self, file_path: str) -> dict:
        html = Path(file_path).read_text(encoding="utf-8")
        raw = dict(_AF_RE.findall(html)).get(SEARCH_RESULTS_KEY)
        if raw is None:
            logger.error(f"No {SEARCH_RESULTS_KEY} results block found in {file_path}")
            return {}
        try:
            payload = json.loads(raw)
        except ValueError as e:
            logger.error(f"Results block in {file_path} is not valid JSON: {e}")
            return {}
        return parse_search_results(payload)
