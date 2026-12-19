"""Parsers for Google Flights search-results payloads (positional JSON arrays).

Adapted from omkarcloud/google-flights-scraper (MIT License, Copyright (c) 2026
Chetan Jain): google_flights/parsers.py and google_flights/shared.py. Only the
search-results parts are kept; booking, calendar and RPC code is not included.

Every accessor is defensive: a missing index or a changed type yields None
instead of raising.
"""
from datetime import datetime, timezone


def at(value, *path):
    """value[p0][p1]... or None when any step is missing or not indexable."""
    for key in path:
        if value is None:
            return None
        try:
            value = value[key]
        except (IndexError, KeyError, TypeError):
            return None
    return value


def _as_list(value):
    return value if isinstance(value, list) else []


def _as_str(value):
    if value is None or isinstance(value, (bool, list, dict)):
        return None
    text = str(value).strip()
    return text or None


def _as_int(value):
    return value if isinstance(value, int) and not isinstance(value, bool) else None


def _compact(items):
    return [i for i in items if i is not None]


def _price(value):
    """[null, 249] (Google's Money: [currency?, units]) -> 249."""
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return value
    if isinstance(value, list):
        if len(value) >= 2 and isinstance(value[1], (int, float)) and not isinstance(value[1], bool):
            return value[1]
        if value and isinstance(value[0], list):
            return _price(value[0])
    return None


def _date(value):
    """[2027, 1, 3] -> '2027-01-03'."""
    if isinstance(value, list) and len(value) >= 3 and all(isinstance(v, int) for v in value[:3]):
        try:
            return datetime(value[0], value[1], value[2]).date().isoformat()
        except ValueError:
            return None
    return None


def _time(value):
    """[15, 8] -> '15:08'; [] (midnight) -> '00:00'."""
    if not isinstance(value, list):
        return None
    hour = value[0] if len(value) > 0 and isinstance(value[0], int) else 0
    minute = value[1] if len(value) > 1 and isinstance(value[1], int) else 0
    return f"{hour:02d}:{minute:02d}"


def _epoch_ms_date(value):
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        return None
    try:
        return datetime.fromtimestamp(value / 1000, tz=timezone.utc).date().isoformat()
    except (OverflowError, OSError, ValueError):
        return None


WIFI = {1: "available", 2: "free", 3: "for_a_fee"}
SEAT_TYPES = {1: "average_legroom", 2: "below_average_legroom", 3: "above_average_legroom",
              4: "extra_reclining_seat", 5: "lie_flat_seat", 6: "individual_suite",
              8: "standard_recliner_seat", 9: "angled_flat_seat"}
CONTRAIL = {1: "low", 2: "medium", 3: "high"}
EMISSION_LEVELS = {1: "lower", 2: "typical", 3: "higher"}
PRICE_LEVELS = {1: "low", 2: "typical", 3: "typical", 4: "typical", 5: "high"}
TRANSPORT = {2: "train", 3: "bus"}


def _measure(text):
    """'31 in' -> {'value': 31, 'unit': 'in'}."""
    text = _as_str(text)
    if not text:
        return None
    parts = text.replace(",", "").split()
    if len(parts) != 2:
        return None
    try:
        value = float(parts[0])
    except ValueError:
        return None
    return {"value": int(value) if value.is_integer() else value, "unit": parts[1]}


def _airport_directory(response):
    """{code: airport} from the response's airport lists."""
    out = {}

    def add(entry):
        code = at(entry, 0, 0)
        if not isinstance(code, str) or code in out:
            return
        lat, lng = at(entry, 3, 0), at(entry, 3, 1)
        out[code] = {
            "code": code,
            "name": _as_str(at(entry, 1)),
            "city": _as_str(at(entry, 2, 1)),
            "country_code": _as_str(at(entry, 4)),
            "coordinates": {"latitude": lat, "longitude": lng} if lat is not None and lng is not None else None,
        }

    for entry in _as_list(at(response, 17)):
        add(entry)
    for side in _as_list(at(response, 1)):
        for group in _as_list(side):
            for entry in _as_list(group):
                add(entry)
    return out


def _airport(code, name, directory):
    info = (directory or {}).get(code) or {}
    return {"code": code, "name": name or info.get("name"), "city": info.get("city")}


def _amenities(raw):
    if not isinstance(raw, list):
        return None
    flag = lambda i: bool(at(raw, i))
    power = "in_seat" if (flag(1) or flag(3)) else "some_seats" if (flag(2) or flag(4)) else None
    usb = "in_seat" if (flag(1) or flag(5)) else "some_seats" if (flag(2) or flag(6)) else None
    entertainment = _compact([
        "personal_video_screen" if flag(7) else None,
        "live_tv" if flag(8) else None,
        "on_demand_video" if flag(9) else None,
        "stream_media_to_device" if flag(10) else None,
    ])
    return {"wifi": WIFI.get(at(raw, 11)), "power_outlet": power, "usb_outlet": usb, "entertainment": entertainment}


def _segment(seg, directory):
    airline_code = _as_str(at(seg, 22, 0))
    number = _as_str(at(seg, 22, 1))
    legroom = _as_str(at(seg, 14))
    flags = at(seg, 18)
    co2_grams = at(seg, 31)
    return {
        "flight_number": f"{airline_code} {number}" if airline_code and number else None,
        "airline": {"code": airline_code, "name": _as_str(at(seg, 22, 3))},
        "operated_by": _as_str(at(seg, 2)),
        "transport": TRANSPORT.get(at(seg, 25), "flight"),
        "departure": {
            "airport": _airport(_as_str(at(seg, 3)), _as_str(at(seg, 4)), directory),
            "date": _date(at(seg, 20)),
            "time": _time(at(seg, 8)),
        },
        "arrival": {
            "airport": _airport(_as_str(at(seg, 6)), _as_str(at(seg, 5)), directory),
            "date": _date(at(seg, 21)),
            "time": _time(at(seg, 10)),
        },
        "duration_minutes": _as_int(at(seg, 11)),
        "aircraft": _as_str(at(seg, 17)),
        "seat": {"type": SEAT_TYPES.get(at(seg, 13)), "legroom": _measure(legroom)},
        "amenities": _amenities(at(seg, 12)),
        "co2_kg": round(co2_grams / 1000) if isinstance(co2_grams, (int, float)) else None,
        "contrail_warming_potential": CONTRAIL.get(at(seg, 32)),
        "is_overnight": bool(at(flags, 0)),
        "is_often_delayed": bool(at(flags, 1)),
        "is_canceled": at(seg, 24, 0) == 1,
    }


def _layover(raw, directory):
    arrival_code, departure_code = _as_str(at(raw, 1)), _as_str(at(raw, 2))
    flags = _as_list(at(raw, 3))
    change = bool(arrival_code and departure_code and arrival_code != departure_code) or 2 in flags
    return {
        "duration_minutes": _as_int(at(raw, 0)),
        "airport": _airport(arrival_code, _as_str(at(raw, 4)), directory),
        "city": _as_str(at(raw, 5)),
        "is_airport_change": change,
        "is_long": 3 in flags,
        "departure_airport": _airport(departure_code, _as_str(at(raw, 6)), directory) if change else None,
    }


def _emissions(raw):
    if not isinstance(raw, list):
        return None
    grams, typical = at(raw, 7), at(raw, 8)
    kg = lambda g: round(g / 1000) if isinstance(g, (int, float)) else None
    return {
        "co2_kg": kg(grams),
        "typical_for_route_co2_kg": kg(typical),
        "difference_percent": _as_int(at(raw, 3)),
        "level": EMISSION_LEVELS.get(at(raw, 2)),
    }


def _itinerary(it, directory):
    """One result row: a price plus its flight segments and layovers."""
    head = at(it, 0) or []
    segments = [_segment(s, directory) for s in _as_list(at(head, 2))]
    layovers = [_layover(l, directory) for l in _as_list(at(head, 13))]
    airlines, seen = [], set()
    for seg in segments:
        code = seg["airline"]["code"]
        if code and code not in seen:
            seen.add(code)
            airlines.append(dict(seg["airline"]))
    first = segments[0] if segments else None
    last = segments[-1] if segments else None
    return {
        "price": _price(at(it, 1, 0)),
        "airlines": airlines,
        "departure": {
            "airport": _airport(_as_str(at(head, 3)), first and first["departure"]["airport"]["name"], directory),
            "date": _date(at(head, 4)),
            "time": _time(at(head, 5)),
        },
        "arrival": {
            "airport": _airport(_as_str(at(head, 6)), last and last["arrival"]["airport"]["name"], directory),
            "date": _date(at(head, 7)),
            "time": _time(at(head, 8)),
        },
        "duration_minutes": _as_int(at(head, 9)),
        "stops": max(len(segments) - 1, 0),
        "segments": segments,
        "layovers": layovers,
        "emissions": _emissions(at(head, 22)),
    }


def _price_insights(raw):
    if not isinstance(raw, list):
        return None
    history = []
    for point in _as_list(at(raw, 10, 0)):
        day, price = _epoch_ms_date(at(point, 0)), at(point, 1)
        if day and isinstance(price, (int, float)):
            history.append({"date": day, "price": price})
    lowest, typical = _price(at(raw, 1)), _price(at(raw, 2))
    low, high = _price(at(raw, 4)), _price(at(raw, 5))
    return {
        "lowest_price": lowest,
        "price_level": PRICE_LEVELS.get(at(raw, 0)),
        "typical_price": typical,
        "typical_price_range": {"low": low, "high": high} if low is not None or high is not None else None,
        "difference_from_typical": (lowest - typical) if isinstance(lowest, (int, float))
        and isinstance(typical, (int, float)) else None,
        "price_history": history,
    }


def parse_search_results(response):
    """The search page's results payload (ds:1) -> a JSON-ready dict."""
    directory = _airport_directory(response)
    return {
        "best_flights": [_itinerary(it, directory) for it in _as_list(at(response, 2, 0))],
        "other_flights": [_itinerary(it, directory) for it in _as_list(at(response, 3, 0))],
        "price_insights": _price_insights(at(response, 5)),
        "airports": directory,
    }
