"""Flight Sniper CLI - Build a Google Flights search URL (via go-flights) and scrape it."""
import os
import sys
import logging
import argparse

from datetime import datetime

from .scraper import scrape_flights
from .parser import FlightParser
from .date_grid import parse_date_grid
from .store import save_search
from .util import validate_iata

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def parse_results(search_html: str, grid_html: str | None, depart_date: str) -> dict | None:
    """Parse the scraped search page (and its date grid, if scraped). Returns None if nothing parsed."""
    results = FlightParser().parse_html(search_html)
    if not results:
        logger.error("No flight results could be parsed")
        return None

    if grid_html is not None:
        depart = datetime.strptime(depart_date, "%Y-%m-%d").date()
        results["date_grid"] = parse_date_grid(grid_html, depart)
        logger.info(f"Date grid: {len(results['date_grid'])} priced date pairs")
    logger.info(f"Parsed {len(results['best_flights'])} best and {len(results['other_flights'])} other flights")
    return results


def main():
    parser = argparse.ArgumentParser(
        description="Flight Sniper CLI - Build a Google Flights search URL (via go-flights) and scrape it",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # One-way search
  python -m flight_sniper --from DFW --to MIA --date 2026-09-03

  # Scrape, parse, and store in Postgres (DATABASE_URL)
  python -m flight_sniper --from DFW --to MIA --date 2026-09-03

  # Round-trip search
  python -m flight_sniper --from DFW --to MIA --date 2026-09-03 --return 2026-09-08

  # Round trip plus the date grid (prices for nearby departure/return dates) stored with the search
  python -m flight_sniper --from DFW --to MIA --date 2026-09-03 --return 2026-09-08 --date-grid

  # Only flights departing 6 AM - 8 PM, cheapest tab, sorted by price
  python -m flight_sniper --from DFW --to MIA --date 2026-09-03 --depart-from 6 --depart-to 20 --mode cheapest --sort price
        """
    )

    parser.add_argument('--from', dest='from_airport', required=True,
                       help='Departure IATA code, e.g. DFW')
    parser.add_argument('--to', dest='to_airport', required=True,
                       help='Arrival IATA code, e.g. MIA')
    parser.add_argument('--date', dest='depart_date', required=True,
                       help='Departure date (YYYY-MM-DD)')
    parser.add_argument('--return', dest='return_date',
                       help='Return date (YYYY-MM-DD); implies round-trip')
    parser.add_argument('--trip', choices=['one-way', 'round-trip'],
                       help='Trip type (default: one-way, or round-trip when --return is set)')
    parser.add_argument('--adults', type=int, default=1, help='Number of adults')
    parser.add_argument('--children', type=int, default=0, help='Number of children')
    parser.add_argument('--infants-in-seat', type=int, default=0, help='Number of infants in seat')
    parser.add_argument('--infants-on-lap', type=int, default=0, help='Number of infants on lap')
    parser.add_argument('--class', dest='cabin_class', default='economy',
                       help='Cabin class: economy, premium-economy, business, first')
    parser.add_argument('--currency', default='USD', help='ISO 4217 currency code, e.g. USD')
    parser.add_argument('--lang', default='en', help='Language tag, e.g. en, es')
    parser.add_argument('--max-stops', type=int, default=3, help='Maximum number of stops')
    parser.add_argument('--airlines', help='Comma-separated airline codes, e.g. AA,DL')
    parser.add_argument('--depart-from', type=int, help='Earliest departure hour, 0-23, e.g. 6 for 6 AM')
    parser.add_argument('--depart-to', type=int, help='Latest departure hour, 1-24, e.g. 20 for 8 PM')
    parser.add_argument('--arrive-from', type=int, help='Earliest arrival hour, 0-23, e.g. 8 for 8 AM')
    parser.add_argument('--arrive-to', type=int, help='Latest arrival hour, 1-24, e.g. 22 for 10 PM')
    parser.add_argument('--mode', choices=['best', 'cheapest'],
                       help='Result tab: best or cheapest (default: Google\'s default tab)')
    parser.add_argument('--sort', choices=['top-flights', 'price', 'departure', 'arrival', 'duration', 'emissions'],
                       help='Result order (default: Google\'s order)')

    parser.add_argument('--date-grid', action='store_true',
                       help='Also click "Date grid" and store its prices with the search')

    args = parser.parse_args()

    logger.info("-" * 40)
    logger.info("Flight Sniper CLI Runner")
    logger.info("-" * 40)

    if not validate_iata(args.from_airport) or not validate_iata(args.to_airport):
        logger.error("Invalid IATA airport code(s) supplied")
        return 1

    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        logger.error("DATABASE_URL environment variable is not set")
        return 1

    from_airport = args.from_airport.upper()
    to_airport = args.to_airport.upper()

    trip = args.trip or ('round-trip' if args.return_date else 'one-way')
    return_date = args.return_date if trip == 'round-trip' else None
    logger.info(f"Trip Type: {trip}")
    logger.info(f"Route: {from_airport} -> {to_airport}")
    logger.info(f"Date: {args.depart_date}" + (f" (return {return_date})" if return_date else ""))

    try:
        search_html, grid_html, url = scrape_flights(
            from_airport,
            to_airport,
            args.depart_date,
            return_date=return_date,
            trip=args.trip,
            adults=args.adults,
            children=args.children,
            infants_in_seat=args.infants_in_seat,
            infants_on_lap=args.infants_on_lap,
            cabin_class=args.cabin_class,
            currency=args.currency,
            lang=args.lang,
            max_stops=args.max_stops,
            airlines=args.airlines,
            depart_from=args.depart_from,
            depart_to=args.depart_to,
            arrive_from=args.arrive_from,
            arrive_to=args.arrive_to,
            mode=args.mode,
            sort=args.sort,
            date_grid=args.date_grid,
        )

        results = parse_results(search_html, grid_html, args.depart_date)
        if results is None:
            return 1

        search = {
            "trip_type": trip.replace('-', '_'),
            "origin": from_airport,
            "destination": to_airport,
            "depart_date": args.depart_date,
            "return_date": return_date,
            "currency": args.currency,
            "search_url": url,
            "options": {
                "adults": args.adults,
                "children": args.children,
                "infants_in_seat": args.infants_in_seat,
                "infants_on_lap": args.infants_on_lap,
                "cabin_class": args.cabin_class,
                "lang": args.lang,
                "max_stops": args.max_stops,
                "airlines": args.airlines,
                "depart_from": args.depart_from,
                "depart_to": args.depart_to,
                "arrive_from": args.arrive_from,
                "arrive_to": args.arrive_to,
                "mode": args.mode,
                "sort": args.sort,
            },
        }
        search_id = save_search(database_url, search, results)
        logger.info(f"✓ Stored search {search_id}")

    except Exception as e:
        logger.error(f"Error: {e}", exc_info=True)
        return 1

    logger.info("-" * 40)
    logger.info("Completed successfully!")
    logger.info("-" * 40)
    return 0


if __name__ == "__main__":
    sys.exit(main())
