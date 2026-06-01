from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Sequence

from casabus_casablanca.clients.casabus_api import CasablancaBusAPIClient
from casabus_casablanca.config import Settings
from casabus_casablanca.constants import DEFAULT_OUTPUT_FILENAME, DEFAULT_RAW_OUTPUT_FILENAME
from casabus_casablanca.logging_config import setup_logging
from casabus_casablanca.parsers.route_parser import RouteParser
from casabus_casablanca.services.exporter import write_json
from casabus_casablanca.services.scraper import CasablancaBusScraperService


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Casablanca bus scraper CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)

    fetch_all = subparsers.add_parser("fetch-all", help="Fetch all known Casablanca routes")
    fetch_all.add_argument("--output", default=None, help="Output JSON file path")
    fetch_all.add_argument("--raw-output", default=None, help="Optional raw route-details JSON output path")
    fetch_all.add_argument("--no-schedules", action="store_true", help="Disable legacy schedule lookup")

    fetch_route = subparsers.add_parser("fetch-route", help="Fetch one route by route ID")
    fetch_route.add_argument("--route-id", required=True, help="Route ID, e.g. 5 or 900")
    fetch_route.add_argument("--output", default=None, help="Output JSON file path")
    fetch_route.add_argument("--no-schedules", action="store_true", help="Disable legacy schedule lookup")

    build_fixture = subparsers.add_parser(
        "build-from-fixture",
        help="Build normalized output from a raw route-detail JSON fixture",
    )
    build_fixture.add_argument("--input", required=True, help="Input raw route-detail JSON file")
    build_fixture.add_argument("--output", required=True, help="Output normalized JSON file")

    return parser


def cmd_fetch_all(args: argparse.Namespace) -> int:
    settings = Settings.from_env()
    setup_logging(settings.log_level)
    client = CasablancaBusAPIClient(settings)
    service = CasablancaBusScraperService(client, request_delay_seconds=settings.request_delay_seconds)

    output_path = Path(args.output or settings.output_dir / DEFAULT_OUTPUT_FILENAME)
    raw_output_path = Path(args.raw_output or settings.output_dir / DEFAULT_RAW_OUTPUT_FILENAME)
    include_schedules = not args.no_schedules and settings.include_schedules

    try:
        compiled, raw_payloads = service.scrape_all(
            include_schedules=include_schedules,
            save_raw=bool(args.raw_output),
        )
        write_json(output_path, compiled)
        print(f"Saved normalized data to: {output_path}")
        if args.raw_output and raw_payloads is not None:
            write_json(raw_output_path, raw_payloads)
            print(f"Saved raw route details to: {raw_output_path}")
        return 0
    finally:
        client.close()


def cmd_fetch_route(args: argparse.Namespace) -> int:
    settings = Settings.from_env()
    setup_logging(settings.log_level)
    client = CasablancaBusAPIClient(settings)
    service = CasablancaBusScraperService(client, request_delay_seconds=settings.request_delay_seconds)
    output_path = Path(args.output or settings.output_dir / f"route_{args.route_id}.json")

    try:
        line, _ = service.scrape_route(args.route_id, include_schedules=not args.no_schedules)
        if line is None:
            print(f"No data found for route {args.route_id}")
            return 1
        payload = {"lines": {"city": {line.route_name: line.to_dict()}}}
        write_json(output_path, payload)
        print(f"Saved route {args.route_id} to: {output_path}")
        return 0
    finally:
        client.close()


def cmd_build_from_fixture(args: argparse.Namespace) -> int:
    input_path = Path(args.input)
    output_path = Path(args.output)
    route_data = json.loads(input_path.read_text(encoding="utf-8"))
    if "data" in route_data and isinstance(route_data["data"], dict):
        route_data = route_data["data"]

    line = RouteParser.parse_line(route_data)
    payload = {"lines": {"city": {line.route_name: line.to_dict()}}}
    write_json(output_path, payload)
    print(f"Built fixture output at: {output_path}")
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "fetch-all":
        return cmd_fetch_all(args)
    if args.command == "fetch-route":
        return cmd_fetch_route(args)
    if args.command == "build-from-fixture":
        return cmd_build_from_fixture(args)

    parser.error("Unknown command")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
