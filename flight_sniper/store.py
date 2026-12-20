"""Saves a parsed search (and its price insights, price history and date grid) to PostgreSQL."""
import logging
from datetime import datetime
from pathlib import Path

import psycopg
from psycopg.types.json import Jsonb

logger = logging.getLogger(__name__)

SCHEMA_PATH = Path(__file__).with_name("schema.sql")


def _timestamp(day: str | None, time: str | None) -> datetime | None:
    if not day or not time:
        return None
    return datetime.strptime(f"{day} {time}", "%Y-%m-%d %H:%M")


def _code(point: dict | None) -> str | None:
    return ((point or {}).get("airport") or {}).get("code")


def _insert_flight(cur, search_id: int, position: int, flight: dict) -> None:
    dep, arr = flight["departure"], flight["arrival"]
    emissions = flight.get("emissions") or {}
    cur.execute(
        """INSERT INTO flights (search_id, position, price, duration_minutes, stops,
               dep_airport, dep_at, arr_airport, arr_at, co2_kg, co2_typical_kg, co2_level)
           VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s) RETURNING id""",
        (search_id, position, flight.get("price"), flight.get("duration_minutes"), flight.get("stops"),
         _code(dep), _timestamp(dep.get("date"), dep.get("time")),
         _code(arr), _timestamp(arr.get("date"), arr.get("time")),
         emissions.get("co2_kg"), emissions.get("typical_for_route_co2_kg"), emissions.get("level")),
    )
    flight_id = cur.fetchone()[0]

    for seg_pos, seg in enumerate(flight.get("segments", [])):
        s_dep, s_arr = seg["departure"], seg["arrival"]
        flags = {k: seg.get(k) for k in ("is_overnight", "is_often_delayed", "is_canceled")}
        cur.execute(
            """INSERT INTO flight_segments (flight_id, position, flight_number, airline_code, operated_by,
                   dep_airport, dep_at, arr_airport, arr_at, duration_minutes, aircraft,
                   is_overnight, is_often_delayed, is_canceled)
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)""",
            (flight_id, seg_pos, seg.get("flight_number"), (seg.get("airline") or {}).get("code"),
             seg.get("operated_by"), _code(s_dep),
             _timestamp(s_dep.get("date"), s_dep.get("time")), _code(s_arr),
             _timestamp(s_arr.get("date"), s_arr.get("time")),
             seg.get("duration_minutes"), seg.get("aircraft"),
             flags["is_overnight"], flags["is_often_delayed"], flags["is_canceled"]),
        )

    for lay_pos, layover in enumerate(flight.get("layovers", [])):
        cur.execute(
            "INSERT INTO layovers (flight_id, position, airport, duration_minutes) VALUES (%s, %s, %s, %s)",
            (flight_id, lay_pos, _code(layover), layover.get("duration_minutes")),
        )


def _insert_price_insights(cur, search_id: int, insights: dict) -> None:
    price_range = insights.get("typical_price_range") or {}
    cur.execute(
        """INSERT INTO price_insights (search_id, lowest_price, price_level, typical_price,
               typical_low, typical_high, difference_from_typical)
           VALUES (%s, %s, %s, %s, %s, %s, %s)""",
        (search_id, insights.get("lowest_price"), insights.get("price_level"), insights.get("typical_price"),
         price_range.get("low"), price_range.get("high"), insights.get("difference_from_typical")),
    )


def save_search(database_url: str, search: dict, results: dict) -> int:
    """Store one search and its parsed results in a single transaction. Returns the new search id.

    search holds the route/date/options of the run: trip_type, origin, destination, depart_date,
    return_date (None for one-way), currency, search_url and options (a dict).
    """
    flights = results.get("best_flights", []) + results.get("other_flights", [])
    with psycopg.connect(database_url) as conn:
        with conn.transaction(), conn.cursor() as cur:
            cur.execute(SCHEMA_PATH.read_text(encoding="utf-8"))
            cur.execute(
                """INSERT INTO searches (trip_type, origin, destination, depart_date, return_date,
                       currency, search_url, options)
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s) RETURNING id""",
                (search["trip_type"], search["origin"], search["destination"], search["depart_date"],
                 search["return_date"], search["currency"], search["search_url"],
                 Jsonb(search["options"])),
            )
            search_id = cur.fetchone()[0]

            for position, flight in enumerate(flights):
                _insert_flight(cur, search_id, position, flight)

            if results.get("price_insights"):
                _insert_price_insights(cur, search_id, results["price_insights"])
                history = results["price_insights"].get("price_history", [])
                cur.executemany(
                    """INSERT INTO price_history (origin, destination, depart_date, return_date,
                           observed_date, price)
                       VALUES (%s, %s, %s, %s, %s, %s)
                       ON CONFLICT (origin, destination, depart_date, return_date, observed_date)
                       DO UPDATE SET price = EXCLUDED.price""",
                    [(search["origin"], search["destination"], search["depart_date"], search["return_date"],
                      point["date"], point["price"]) for point in history],
                )

            cur.executemany(
                """INSERT INTO date_grid_prices (search_id, departure_date, return_date, price, price_level)
                   VALUES (%s, %s, %s, %s, %s)""",
                [(search_id, cell["departure_date"], cell.get("return_date"), cell.get("price"),
                  cell.get("price_level")) for cell in results.get("date_grid", [])],
            )

    logger.info(f"✓ Saved search {search_id}: {len(flights)} flights, "
                f"{len(results.get('date_grid', []))} date grid prices")
    return search_id
