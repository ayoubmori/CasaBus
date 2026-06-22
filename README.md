# Casabus Casablanca Scraper 🚌🇲🇦

A Python package and command-line tool for scraping, normalizing, and exporting public transit data for the Casabus (Alsa) network in Casablanca, Morocco.

This project interacts directly with the public APIs to fetch route details, geographic polylines, stops, and schedules, converting raw data into a stable, highly readable JSON format suitable for downstream applications, data analysis, or mapping.

## Features

* **Comprehensive Route Extraction:** Fetches all known Casablanca bus route details from the public API.
* **Data Normalization:** Converts raw API responses into a standardized, easy-to-use JSON schema.
* **Geographic Polylines:** Encodes route geometry to accurately map bus paths.
* **Smart Stop Deduplication:** Automatically deduplicates and orders bus stops by their official sequence.
* **Trip Reconstruction:** Builds accurate trip schedules using a dual-strategy approach:
  * Attempts to fetch grouped timetables from the legacy schedule endpoint.
  * Gracefully falls back to inferring start and end times from raw stop data if the schedule API is unavailable.
* **CLI & Package Interface:** Run scraping jobs directly from your terminal or import the modules into your own Python applications.

## Output Schema

The scraper exports a clean snapshot of the transit network in the following format:

```json
{
  "lines": {
    "city": {
      "L005": {
        "route_name": "L005",
        "polyline": "...",
        "stops": [
          {
            "name": "TERMINUS ABOUAB AL OULFA",
            "lat": 33.5475154,
            "lon": -7.7040305
          }
        ],
        "trips": [
          {
            "trip_id": "20260508-V909-48629-7562",
            "startTime": "15:43:00",
            "endTime": "16:37:00",
            "startAddress": "TERMINUS ABOUAB AL OULFA",
            "endAddress": "TERMINUS CASA PORT"
          }
        ]
      }
    }
  }
}

```

## Installation

**1. Clone the repository and navigate to the directory:**

```bash
git clone [https://github.com/yourusername/casabus-casablanca-scraper.git](https://github.com/yourusername/casabus-casablanca-scraper.git)
cd casabus-casablanca-scraper

```

**2. Create and activate a virtual environment:**

```bash
python -m venv .venv
source .venv/bin/activate  # On Windows use: .venv\Scripts\activate

```

**3. Install the package and dependencies:**

```bash
pip install -r requirements.txt
# Or install in editable mode:
# pip install -e .

```

## Configuration

The project uses environment variables for configuration. Copy `.env.example` to `.env` to customize your settings.

| Variable | Default | Description |
| --- | --- | --- |
| `CASABUS_BASE_URL` | `https://api.alsaalbaida.ma/api` | Base API URL |
| `CASABUS_ROUTE_DETAIL_ENDPOINT` | `Routes/routedetail` | Endpoint for route details |
| `CASABUS_SCHEDULE_ENDPOINT` | `Horaires/getGroupedHoraireCalendar` | Endpoint for schedule retrieval |
| `CASABUS_TIMEOUT_SECONDS` | `20` | HTTP request timeout |
| `CASABUS_REQUEST_DELAY_SECONDS` | `0.2` | Rate-limiting delay between requests |
| `CASABUS_OUTPUT_DIR` | `data/output` | Default directory for JSON exports |
| `CASABUS_INCLUDE_SCHEDULES` | `true` | Try schedule endpoint before using fallback |
| `CASABUS_LOG_LEVEL` | `INFO` | Console logging level |

## Usage (CLI)

The package comes with a built-in Command Line Interface for quick execution.

**Fetch all Casablanca routes (Default behavior):**

```bash
python -m casabus_casablanca.cli fetch-all

```

**Fetch all routes and export to a specific custom path:**

```bash
python -m casabus_casablanca.cli fetch-all --output data/output/casablanca_bus_lines.json

```

**Disable legacy schedule lookup (use route-detail fallback only):**

```bash
python -m casabus_casablanca.cli fetch-all --no-schedules

```

**Fetch a single specific route by ID:**

```bash
python -m casabus_casablanca.cli fetch-route --route-id 5

```

**Build normalized JSON from a locally saved raw API response (useful for testing):**

```bash
python -m casabus_casablanca.cli build-from-fixture \
  --input tests/fixtures/route_detail_l005.json \
  --output data/output/l005.json

```

## Development & Testing

This project uses `pytest` for testing. To run the test suite:

```bash
pytest

```

Sample data is included in `data/examples/` and test fixtures can be found in `tests/fixtures/` to help you understand the API response structures without hitting the live endpoints.


---

*Disclaimer: This tool is intended for educational and research purposes. Please ensure your usage complies with the terms of service of the target APIs.*

