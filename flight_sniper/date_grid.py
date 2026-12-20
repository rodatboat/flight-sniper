"""Parser for Google Flights' "Date grid" view.

Round trip: a 7x7 matrix of departure x return dates. Each priced cell is a div whose
aria-label looks like "$53, low price, Jan 25 to Jan 29, selected".

One way: a single row of consecutive departure dates. Cells are labelled only with
the price (e.g. "$24, low price, selected"); the date comes from the column offset
relative to the selected cell, which is the search departure date.

The round-trip labels have no year, so it is inferred from the search departure date.
"""
import html as html_lib
import logging
import re
from datetime import date, datetime, timedelta

logger = logging.getLogger(__name__)

_TAG_RE = re.compile(r"<div\b[^>]*>")
_ATTR_RE = re.compile(r'(data-col|aria-label)="([^"]*)"')
_ROUND_TRIP_RE = re.compile(
    r"^\$(?P<price>[\d,]+), (?:(?P<level>low price|cheapest price), )?"
    r"(?P<dep>[A-Z][a-z]{2} \d{1,2}) to (?P<ret>[A-Z][a-z]{2} \d{1,2})(?P<selected>, selected)?$"
)
_ONE_WAY_RE = re.compile(
    r"^\$(?P<price>[\d,]+)(?:, (?P<level>low price|cheapest price))?(?P<selected>, selected)?$"
)
_LEVELS = {"low price": "low", "cheapest price": "cheapest"}


def _grid_cells(html: str) -> list[tuple[int, str]]:
    """Return (column, aria-label) for every grid cell in the page."""
    cells = []
    for tag in _TAG_RE.findall(html):
        attrs = dict(_ATTR_RE.findall(tag))
        if "data-col" in attrs and "aria-label" in attrs:
            cells.append((int(attrs["data-col"]), html_lib.unescape(attrs["aria-label"])))
    return cells


def _resolve(month_day: str, anchor: date) -> date:
    """Turn 'Jan 25' into the date closest to the anchor (the search departure date)."""
    candidates = []
    for year in (anchor.year - 1, anchor.year, anchor.year + 1):
        try:
            candidates.append(datetime.strptime(f"{month_day} {year}", "%b %d %Y").date())
        except ValueError:
            continue
    return min(candidates, key=lambda d: abs((d - anchor).days))


def _round_trip_pairs(cells: list[tuple[int, str]], depart: date) -> list[dict]:
    prices = []
    seen = set()
    for _, label in cells:
        match = _ROUND_TRIP_RE.match(label)
        if not match:
            continue
        dep = _resolve(match["dep"], depart)
        ret = _resolve(match["ret"], depart)
        if (dep, ret) in seen:
            continue
        seen.add((dep, ret))
        prices.append({
            "departure_date": dep.isoformat(),
            "return_date": ret.isoformat(),
            "price": int(match["price"].replace(",", "")),
            "price_level": _LEVELS.get(match["level"]),
            "selected": bool(match["selected"]),
        })
    return prices


def _one_way_prices(cells: list[tuple[int, str]], depart: date) -> list[dict]:
    matches = []
    for col, label in cells:
        match = _ONE_WAY_RE.match(label)
        if match:
            matches.append((col, match))
    selected = [col for col, match in matches if match["selected"]]
    if not selected:
        logger.warning("Date grid has no selected departure date; cannot place its prices")
        return []
    anchor = selected[0]
    return [
        {
            "departure_date": (depart + timedelta(days=col - anchor)).isoformat(),
            "price": int(match["price"].replace(",", "")),
            "price_level": _LEVELS.get(match["level"]),
            "selected": bool(match["selected"]),
        }
        for col, match in sorted(matches, key=lambda item: item[0])
    ]


def parse_date_grid(html: str, depart_date: date) -> list[dict]:
    """Return the priced dates in the date grid (one entry per departure/return pair for round trips)."""
    cells = _grid_cells(html)
    if any(_ROUND_TRIP_RE.match(label) for _, label in cells):
        return _round_trip_pairs(cells, depart_date)
    return _one_way_prices(cells, depart_date)
