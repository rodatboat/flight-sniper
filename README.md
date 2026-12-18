# Flight Sniper

## Usage

```bash
# Daily one-way flights
python cli_runner.py --daily --from DFW --to MIA --date 2026-09-03

# Monthly with surrounding airports
python cli_runner.py --monthly --from DFWA --to MIAA --year 2026 --month 9

# Scrape and parse immediately
python cli_runner.py --daily --from DFW --to MIA --date 2026-09-03 --parse

# Round-trip (flag ready for future implementation)
python cli_runner.py --daily --from DFW --to MIA --date 2026-09-03 --roundtrip


# Override entrypoint with docker run
docker run --rm -it -e FLIGHT_SNIPER_OUTPUT_DIR=/output -v ${PWD}/output:/output --entrypoint python flight-sniper cli_runner.py --daily --from DFW --to MIA --date 2026-12-30 --parse 
# Override w/ docker compose
docker compose run --rm --entrypoint python flight-sniper cli_runner.py --monthly --from DFWA --to MIAA --year 2026 --month 9 --parse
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
docker run --rm -it --name flight-sniper -v ${PWD}/output:/output flight-sniper

# Override entrypoint with docker run
docker run --rm -it -e FLIGHT_SNIPER_OUTPUT_DIR=/output -v ${PWD}/output:/output --entrypoint python flight-sniper cli_runner.py --daily --from DFW --to MIA --date 2026-09-03 --parse 

# Or
docker compose up -d
# Override w/ docker compose
docker compose run --rm --entrypoint python flight-sniper cli_runner.py --monthly --from DFWA --to MIAA --year 2026 --month 9 --parse
```

## Install Deps
```bash
python -m venv .venv
pip install --no-cache-dir -r requirements.txt
python -m pip install -r ./requirements.txt
```

## Stealthy Guides
YT: https://www.youtube.com/watch?v=DMKlh_-gdGs

SeleniumBase on GitHub: https://github.com/seleniumbase/SeleniumBase

Dockerfile: https://github.com/seleniumbase/SeleniumBase/blob/master/Dockerfile

Docker instructions: https://github.com/seleniumbase/SeleniumBase/blob/master/integrations/docker/ReadMe.md

CDP Mode: https://github.com/seleniumbase/SeleniumBase/blob/master/examples/cdp_mode/ReadMe.md

Stealthy Playwright Mode: https://github.com/seleniumbase/SeleniumBase/blob/master/examples/cdp_mode/playwright/ReadMe.md



## Skyscanner Links

```bash
# One-way
# DFW -> WAS
## Daily-view
https://www.skyscanner.com/transport/flights/dfwa/wasa/260903/?adultsv2=1&cabinclass=economy&childrenv2=&ref=home&rtn=0&outboundaltsenabled=false&inboundaltsenabled=false&duration=360&layover-airports=!95673800,!95673643,!95673980,!95674227,!95673672,!95673391,!95673392,!95673906,!95673782,!95673705,!95673555,!104120241,!95674300,!95673753,!95674066,!95673412,!95673411,!95674097,!95673600,!95673788,!95673969,!95673821,!95673838,!128667334,!95673724,!95673750,!95565058,!95565057,!95673722,!95674009,!95673618,!95673938,!95673494,!95673694,!95673876&layover-duration=0-0&preferdirects=true
## Month-view
https://www.skyscanner.com/transport/flights/dfwa/wasa?adultsv2=1&cabinclass=economy&childrenv2=&inboundaltsenabled=false&iym=&outboundaltsenabled=false&oym=2609&preferdirects=true&rtn=0&selectedoday=01
# WAS -> DFW
https://www.skyscanner.com/transport/flights/wasa/dfwa/260903/?adultsv2=1&cabinclass=economy&childrenv2=&ref=home&rtn=0&outboundaltsenabled=false&inboundaltsenabled=false&duration=360&layover-airports=!95673800,!95673643,!95673980,!95673679,!95674227,!95673672,!95673391,!95673392,!95673906,!95673782,!95673621,!95673555,!104120241,!95674300,!95673753,!95673412,!95673411,!95673788,!95674077,!95674054,!95673821,!95673838,!128667334,!95673724,!95673750,!95565058,!95565057,!95673722,!95674009,!95673879,!95673618,!95673720,!95673938,!95673473,!95673694,!95673876,!95673870&layover-duration=0-0&preferdirects=true
https://www.skyscanner.com/transport/flights/wasa/dfwa/?adultsv2=1&cabinclass=economy&childrenv2=&ref=home&rtn=0&preferdirects=true&outboundaltsenabled=false&inboundaltsenabled=false&oym=2609&selectedoday=01

# DFW -> MIA
https://www.skyscanner.com/transport/flights/dfwa/miaa/260903/?adultsv2=1&cabinclass=economy&childrenv2=&ref=home&rtn=0&preferdirects=true&outboundaltsenabled=false&inboundaltsenabled=false&duration=360&layover-airports=!95673800,!95673643,!95673663,!95673672,!95673391,!95673392,!95673782,!95673705,!95673555,!95673412,!95673411,!95673600,!95673724,!95673750,!95565059,!95674009,!128667200,!95673446,!95673938,!95673694,!95673876,!95673870,!95673665&layover-duration=0-0
https://www.skyscanner.com/transport/flights/dfwa/miaa/?adultsv2=1&cabinclass=economy&childrenv2=&ref=home&rtn=0&preferdirects=true&outboundaltsenabled=false&inboundaltsenabled=false&oym=2609&selectedoday=01
# MIA -> DFW
https://www.skyscanner.com/transport/flights/miaa/dfwa/260903/?adultsv2=1&cabinclass=economy&childrenv2=&ref=home&rtn=0&outboundaltsenabled=false&inboundaltsenabled=false&duration=360&layover-airports=!95673800,!95673643,!95673663,!95673980,!95673672,!95673391,!95673392,!95673782,!95673705,!95673555,!95673412,!95673411,!95673600,!95673724,!95673750,!95565059,!95674009,!95673720,!95673938,!95673494,!95673694,!95673876,!95674105,!95673870,!95673665&layover-duration=0-0&preferdirects=true
https://www.skyscanner.com/transport/flights/miaa/dfwa/?adultsv2=1&cabinclass=economy&childrenv2=&ref=home&rtn=0&preferdirects=true&outboundaltsenabled=false&inboundaltsenabled=false&oym=2609&selectedoday=01


# Round-trip
# DFW <-> WAS
https://www.skyscanner.com/transport/flights/dfwa/wasa/260903/260908/?adultsv2=1&childrenv2=&cabinclass=economy&rtn=1&preferdirects=true&outboundaltsenabled=false&inboundaltsenabled=false&duration=360&layover-airports=!95673800,!95673643,!95673980,!95673672,!95673391,!95673392,!95673906,!95673782,!95673705,!95673555,!104120241,!95673412,!95673411,!95674097,!95673608,!95673788,!95673969,!95673651,!95673821,!95673838,!128667334,!95673724,!95673750,!95565058,!95565057,!95565059,!95673722,!95674009,!95673879,!95673618,!95673938,!95674062,!95673494,!95673876,!95673870&layover-duration=0-0
## Month-view
https://www.skyscanner.com/transport/flights/dfwa/wasa/?adultsv2=1&cabinclass=economy&childrenv2=&ref=home&rtn=1&preferdirects=true&outboundaltsenabled=false&inboundaltsenabled=false&oym=2609&iym=2609&selectedoday=01&selectediday=01
# DFW <-> MIA
https://www.skyscanner.com/transport/flights/dfwa/miaa/260903/260908/?adultsv2=1&cabinclass=economy&childrenv2=&ref=home&rtn=1&outboundaltsenabled=false&inboundaltsenabled=false&duration=360&layover-airports=!95673800,!95673643,!95673663,!95673672,!95673391,!95673392,!95673782,!95673705,!95673555,!95673412,!95673411,!95673600,!95673724,!95673750,!95565059,!95674009,!128667200,!95673446,!95673938,!95673694,!95673876,!95673870,!95673665&layover-duration=0-0&preferdirects=true
https://www.skyscanner.com/transport/flights/dfwa/miaa/?adultsv2=1&cabinclass=economy&childrenv2=&ref=home&rtn=1&preferdirects=true&outboundaltsenabled=false&inboundaltsenabled=false&oym=2609&iym=2609&selectedoday=01&selectediday=01

```