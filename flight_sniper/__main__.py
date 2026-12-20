"""Flight Sniper CLI - Build a Google Flights search URL (via go-flights) and scrape it."""
import sys
import json
import logging
import argparse
from pathlib import Path

from datetime import datetime

from .scraper import scrape_flights, grid_path_for
from .parser import FlightParser
from .date_grid import parse_date_grid
from .util import validate_iata

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def parse_and_save(html_path: str, depart_date: str) -> None:
    """Parse the scraped HTML file (and its date grid, if scraped) and save the results as JSON next to it."""
    if not html_path or not Path(html_path).exists():
        logger.error(f"HTML file not found: {html_path}")
        return

    logger.info(f"Parsing HTML: {html_path}")
    results = FlightParser().parse_from_file(html_path)
    if not results:
        logger.error("No flight results could be parsed")
        return

    grid_path = Path(grid_path_for(html_path))
    if grid_path.exists():
        logger.info(f"Parsing date grid: {grid_path}")
        depart = datetime.strptime(depart_date, "%Y-%m-%d").date()
        results["date_grid"] = parse_date_grid(grid_path.read_text(encoding="utf-8"), depart)
        logger.info(f"Date grid: {len(results['date_grid'])} priced date pairs")

    json_path = Path(html_path).with_suffix(".json")
    json_path.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    logger.info(f"Parsed {len(results['best_flights'])} best and {len(results['other_flights'])} other flights")
    logger.info(f"✓ JSON saved: {json_path}")


def main():
    parser = argparse.ArgumentParser(
        description="Flight Sniper CLI - Build a Google Flights search URL (via go-flights) and scrape it",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # One-way search
  python -m flight_sniper --from DFW --to MIA --date 2026-09-03

  # Round-trip search
  python -m flight_sniper --from DFW --to MIA --date 2026-09-03 --return 2026-09-08

  # Scrape and parse immediately
  python -m flight_sniper --from DFW --to MIA --date 2026-09-03 --parse

  # Round trip plus the date grid (prices for nearby departure/return dates) in the JSON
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
                       help='Also click "Date grid", save it next to the search HTML, '
                            'and add its prices to the JSON (implies --parse)')
    parser.add_argument('--parse', action='store_true',
                       help='Parse the scraped HTML and save the results as JSON next to it')

    args = parser.parse_args()

    logger.info("-" * 40)
    logger.info("Flight Sniper CLI Runner")
    logger.info("-" * 40)

    if not validate_iata(args.from_airport) or not validate_iata(args.to_airport):
        logger.error("Invalid IATA airport code(s) supplied")
        return 1

    from_airport = args.from_airport.upper()
    to_airport = args.to_airport.upper()

    logger.info(f"Trip Type: {args.trip or ('round-trip' if args.return_date else 'one-way')}")
    logger.info(f"Route: {from_airport} -> {to_airport}")
    logger.info(f"Date: {args.depart_date}" + (f" (return {args.return_date})" if args.return_date else ""))

    try:
        html_path = scrape_flights(
            from_airport,
            to_airport,
            args.depart_date,
            return_date=args.return_date,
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

        if html_path:
            logger.info(f"✓ Successfully scraped: {html_path}")

            if args.parse or args.date_grid:
                parse_and_save(html_path, args.depart_date)
        else:
            logger.error("Failed to scrape flights")
            return 1

    except Exception as e:
        logger.error(f"Error: {e}", exc_info=True)
        return 1

    logger.info("-" * 40)
    logger.info("Completed successfully!")
    logger.info("-" * 40)
    return 0


if __name__ == "__main__":
    sys.exit(main())
