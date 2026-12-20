# Flight Sniper

Scrapes Google Flights search results. Google Flights search URLs are generated
by the [go-flights](#go-flights-cli) CLI binary (vendored in [bin/go-flights](bin/go-flights)),
then the resulting page is loaded and scraped with SeleniumBase.

## Project Structure

```
flight_sniper/        # Application code (CLI, scraper, go-flights wrapper, parser)
bin/                   # Vendored go-flights binary (Linux amd64), used to build search URLs
vendor/seleniumbase/   # Vendored SeleniumBase library source, used only to build the Docker base image
tests/                 # Tests for flight_sniper
output/                # Scraped HTML output (organized by year/month/day)
Dockerfile, docker-compose.yml, docker-entrypoint.sh
```

The vendored SeleniumBase source under `vendor/seleniumbase/` is kept separate from the
`flight_sniper/` application code: the former is only used to build the SeleniumBase
Docker base image, while the latter is the code that actually uses that image to scrape.

## go-flights CLI

`bin/go-flights` is a small CLI that builds a Google Flights search URL and prints it
(it does not scrape anything itself). `flight_sniper/go_flights.py` shells out to it.

```bash
go-flights -from DFW -to MIA -date 2027-01-01 [flags]
```

Flags:
- `-from` / `-to` - departure/arrival IATA code (required)
- `-date` - departure date as YYYY-MM-DD (required)
- `-return` - return date as YYYY-MM-DD; adds a return leg and implies round-trip
- `-trip` - one-way or round-trip (default one-way, or round-trip when `-return` is set)
- `-adults`, `-children`, `-infants-in-seat`, `-infants-on-lap` - passenger counts
- `-class` - cabin class: economy, premium-economy, business, first
- `-currency` - ISO 4217 currency code, e.g. USD
- `-lang` - language tag, e.g. en, es
- `-max-stops` - maximum number of stops
- `-airlines` - comma-separated airline codes, e.g. AA,DL
- `-depart-from` / `-depart-to` - departure hour window, 0-23 / 1-24, e.g. 6 and 20
- `-arrive-from` / `-arrive-to` - arrival hour window, 0-23 / 1-24, e.g. 8 and 22
- `-mode` - result tab: best or cheapest
- `-sort` - result order: top-flights, price, departure, arrival, duration, emissions

## Usage

```bash
# One-way search
python -m flight_sniper --from DFW --to MIA --date 2026-09-03

# Round-trip search
python -m flight_sniper --from DFW --to MIA --date 2026-09-03 --return 2026-09-08

# Scrape and parse immediately; --parse saves the results as JSON next to the HTML file
python -m flight_sniper --from DFW --to MIA --date 2026-09-03 --parse

# Price grid: clicks "Date grid", saves <name>_date_grid.html, and adds the priced dates to the
# JSON as "date_grid" (departure/return pairs for round trips, departure dates for one-way; implies --parse)
python -m flight_sniper --from DFW --to MIA --date 2026-09-03 --date-grid
python -m flight_sniper --from DFW --to MIA --date 2026-09-03 --return 2026-09-08 --date-grid

# Run in the container (the image's entrypoint is the CLI, so pass only the flags)
docker run --rm -it -e FLIGHT_SNIPER_OUTPUT_DIR=/output -v ${PWD}/output:/output flight-sniper --from DFW --to MIA --date 2026-12-30 --parse
# Or w/ docker compose
docker compose run --rm flight-sniper --from DFW --to MIA --date 2027-01-25 --sort price --max-stops 0 --parse 

# Extract with price grid for one day
docker compose run --build --rm flight-sniper --from DFW --to MIA --date 2027-01-25 --sort price --max-stops 0 --date-grid

# Extract with price grid for both ways
docker compose run --build --rm flight-sniper --from DFW --to MIA --date 2027-01-25 --sort price --max-stops 0 --return 2027-01-27 --date-grid
```

## Build and Run
```bash
# Remove old image
docker rmi flight-sniper

# Build new image
docker build -t flight-sniper .

# --rm removes the container once it exits
# -i keeps stdin open, -t allocates a pseudo-terminal
# --name gives the container a specific name (use ${PWD}/output for Windows)
docker run --rm -it --name flight-sniper -v ${PWD}/output:/output flight-sniper --from DFW --to MIA --date 2026-09-03

# Or
docker compose build
docker compose run --rm flight-sniper --from DFW --to MIA --date 2026-09-03
```

## Install Deps
```bash
python -m venv .venv
pip install -r requirements.txt
```

## Stealthy Guides
YT: https://www.youtube.com/watch?v=DMKlh_-gdGs

SeleniumBase on GitHub: https://github.com/seleniumbase/SeleniumBase

Dockerfile: https://github.com/seleniumbase/SeleniumBase/blob/master/Dockerfile

Docker instructions: https://github.com/seleniumbase/SeleniumBase/blob/master/integrations/docker/ReadMe.md

CDP Mode: https://github.com/seleniumbase/SeleniumBase/blob/master/examples/cdp_mode/ReadMe.md

Stealthy Playwright Mode: https://github.com/seleniumbase/SeleniumBase/blob/master/examples/cdp_mode/playwright/ReadMe.md
