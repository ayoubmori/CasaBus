# Casabus Casablanca Scraper

A clean, structured, and maintainable Python project for scraping **Casablanca bus line data** from the Casabus / Alsa Casablanca APIs.

This refactor focuses only on the **Casablanca** network and turns the original collection of exploratory scripts into a small production-ready package with:

- clear package structure
- reusable API client layer
- parsing and transformation services
- configurable settings
- CLI entry points
- tests and fixtures
- sample data and output directories

---

## Features

- Fetch all known Casablanca route details from the public API
- Normalize route data into a stable JSON schema
- Deduplicate and order stops by stop sequence
- Encode route geometry as a polyline
- Reconstruct trips from `stopInfos` when available
- Optionally try the legacy grouped schedule endpoint and gracefully fall back if unavailable
- Export clean JSON snapshots for downstream apps
- Run from a CLI or import as a Python package

---

## Project structure

```text
casabus-casablanca-refactor/
├── README.md
├── pyproject.toml
├── requirements.txt
├── .env.example
├── .gitignore
├── Makefile
├── data/
│   ├── examples/
│   │   ├── casablanca_bus_snapshot.json
│   │   └── gare_casa_port_schedule.json
│   └── output/
├── scripts/
│   ├── fetch_all_routes.py
│   └── build_from_fixture.py
├── src/
│   └── casabus_casablanca/
│       ├── __init__.py
│       ├── cli.py
│       ├── config.py
│       ├── constants.py
│       ├── exceptions.py
│       ├── logging_config.py
│       ├── models.py
│       ├── clients/
│       │   ├── __init__.py
│       │   └── casabus_api.py
│       ├── parsers/
│       │   ├── __init__.py
│       │   └── route_parser.py
│       ├── services/
│       │   ├── __init__.py
│       │   ├── exporter.py
│       │   └── scraper.py
│       └── utils/
│           ├── __init__.py
│           └── files.py
└── tests/
    ├── fixtures/
    │   └── route_detail_l005.json
    ├── conftest.py
    ├── test_route_parser.py
    └── test_scraper_service.py
```

---

## Output schema

The project exports data in this format:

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

---

## Installation

### 1. Create a virtual environment

```bash
python -m venv .venv
source .venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

Or:

```bash
pip install -e .
```

---

## Configuration

Copy `.env.example` if you want to manage environment variables externally.

Available settings:

| Variable | Default | Description |
|---|---:|---|
| `CASABUS_BASE_URL` | `https://api.alsaalbaida.ma/api` | Base API URL |
| `CASABUS_ROUTE_DETAIL_ENDPOINT` | `Routes/routedetail` | Route detail endpoint |
| `CASABUS_SCHEDULE_ENDPOINT` | `Horaires/getGroupedHoraireCalendar` | Legacy grouped schedule endpoint |
| `CASABUS_TIMEOUT_SECONDS` | `20` | HTTP timeout |
| `CASABUS_REQUEST_DELAY_SECONDS` | `0.2` | Delay between route requests |
| `CASABUS_OUTPUT_DIR` | `data/output` | Output directory |
| `CASABUS_INCLUDE_SCHEDULES` | `true` | Try schedule endpoint before fallback |
| `CASABUS_LOG_LEVEL` | `INFO` | Logging level |

---

## Usage

### Fetch all Casablanca routes

```bash
python -m casabus_casablanca.cli fetch-all
```

Custom output path:

```bash
python -m casabus_casablanca.cli fetch-all \
  --output data/output/casablanca_bus_lines.json
```

Disable legacy schedule lookup and use route-detail fallback only:

```bash
python -m casabus_casablanca.cli fetch-all --no-schedules
```

### Fetch a single route

```bash
python -m casabus_casablanca.cli fetch-route --route-id 5
```

### Build normalized output from a saved raw route-details file

```bash
python -m casabus_casablanca.cli build-from-fixture \
  --input tests/fixtures/route_detail_l005.json \
  --output data/output/l005.json
```

---

## Design notes

### Why this refactor is better

The original repository mixed:

- exploratory scripts
- one-off converters
- hard-coded paths
- duplicated request logic
- network code tightly coupled to export logic

This refactor separates concerns into layers:

- **client layer** for API communication
- **parser layer** for normalization and transformation
- **service layer** for orchestration
- **CLI layer** for execution
- **tests** for confidence and future changes

### Schedule strategy

The project supports two trip-building strategies:

1. **Legacy schedule endpoint**: attempts grouped timetable retrieval when available
2. **Fallback reconstruction**: groups `stopInfos` by `tripId` and infers trip start/end from the first and last stop

This makes the scraper more resilient if the older schedule endpoint changes or becomes unavailable.

---

## Development

Run tests:

```bash
pytest
```

Format and lint are intentionally not enforced by extra tooling here to keep the project lightweight, but the codebase is structured to easily add:

- `ruff`
- `black`
- `mypy`
- GitHub Actions CI

---

## Sample data included

- `data/examples/casablanca_bus_snapshot.json`: snapshot based on your current exported Casablanca data
- `data/examples/gare_casa_port_schedule.json`: example station schedule file from your original project
- `tests/fixtures/route_detail_l005.json`: route detail fixture for tests

---

## Suggested next improvements

If you want to extend this project later, the next best steps are:

1. add automatic route discovery instead of relying on the known route ID list
2. add retry / backoff policies with circuit breaking
3. add structured logging to JSON for jobs or pipelines
4. expose a FastAPI service for downstream apps
5. add CI and release automation
6. store snapshots with timestamps for historical comparison

---

## License

Use the license that matches your intended distribution model. No license file was added automatically because that decision should come from you.
