"""Flight Sniper - builds a Google Flights search URL via go-flights and scrapes it with SeleniumBase."""
import os
import logging
from datetime import datetime

from seleniumbase import sb_cdp

from .go_flights import build_flight_url

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

OUTPUT_DIR = os.getenv('FLIGHT_SNIPER_OUTPUT_DIR', './output')


def scrape_google_flights_page(url: str) -> str:
    """Navigate to a Google Flights URL and return beautified HTML."""
    logger.info(f"Scraping: {url}")
    sb = sb_cdp.Chrome(locale="en", undetectable=True)
    try:
        sb.goto(url)
        sb.sleep(2)

        logger.info("Checking for CAPTCHA...")
        sb.solve_captcha()
        sb.sleep(2)

        title = sb.get_title()
        logger.info(f"Page Title: {title}")
        logger.info(f"Page URL: {sb.get_current_url()}")

        soup = sb.get_beautiful_soup()
        logger.info(f"Page Content Length: {len(str(soup))}")

        return soup.prettify()
    finally:
        sb.quit()


def _save(html: str, output_path: str) -> None:
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html)
    logger.info(f"✓ Saved to {output_path} ({len(html)} bytes)")


def scrape_flights(from_airport: str, to_airport: str, depart_date: str, **flight_kwargs) -> str:
    """Build a Google Flights search URL for the given route/date and scrape the resulting page.

    Args:
        from_airport: Departure airport IATA code, e.g. DFW.
        to_airport: Arrival airport IATA code, e.g. MIA.
        depart_date: Departure date as YYYY-MM-DD.
        **flight_kwargs: Additional keyword args forwarded to build_flight_url
            (return_date, trip, adults, children, cabin_class, etc).

    Returns:
        Path to the saved HTML file.
    """
    url = build_flight_url(from_airport, to_airport, depart_date, **flight_kwargs)
    html = scrape_google_flights_page(url)

    flight_date = datetime.strptime(depart_date, "%Y-%m-%d").date()
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = os.path.join(
        OUTPUT_DIR,
        str(flight_date.year),
        f"{flight_date.month:02d}",
        f"{flight_date.day:02d}",
        f"{from_airport}_{to_airport}_{timestamp}.html",
    )
    _save(html, output_path)
    return output_path