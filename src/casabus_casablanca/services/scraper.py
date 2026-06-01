from __future__ import annotations

import logging
import time
from typing import Iterable, Any

from casabus_casablanca.clients.casabus_api import CasablancaBusAPIClient
from casabus_casablanca.constants import KNOWN_ROUTE_IDS
from casabus_casablanca.exceptions import APIRequestError, DataParsingError
from casabus_casablanca.models import BusLine, Trip
from casabus_casablanca.parsers.route_parser import RouteParser

logger = logging.getLogger(__name__)


class CasablancaBusScraperService:
    def __init__(self, client: CasablancaBusAPIClient, request_delay_seconds: float = 0.2) -> None:
        self.client = client
        self.request_delay_seconds = request_delay_seconds

    def scrape_all(
        self,
        route_ids: Iterable[str] | None = None,
        *,
        include_schedules: bool = True,
        save_raw: bool = False,
    ) -> tuple[dict[str, Any], dict[str, Any] | None]:
        route_ids = list(route_ids or KNOWN_ROUTE_IDS)
        compiled: dict[str, Any] = {"lines": {"city": {}}}
        raw_payloads: dict[str, Any] | None = {} if save_raw else None

        for index, route_id in enumerate(route_ids, start=1):
            logger.info("Processing route %s/%s: %s", index, len(route_ids), route_id)
            line, raw_payload = self.scrape_route(route_id, include_schedules=include_schedules)
            if line is None:
                continue

            compiled["lines"]["city"][line.route_name] = line.to_dict()
            if raw_payloads is not None and raw_payload is not None:
                raw_payloads[line.route_name] = raw_payload

            time.sleep(self.request_delay_seconds)

        return compiled, raw_payloads

    def scrape_route(
        self,
        route_id: str,
        *,
        include_schedules: bool = True,
    ) -> tuple[BusLine | None, dict[str, Any] | None]:
        try:
            route_data = self.client.fetch_route_detail(route_id)
        except APIRequestError as exc:
            logger.warning("Route detail request failed for %s: %s", route_id, exc)
            return None, None

        if not route_data:
            logger.warning("No route detail returned for route %s", route_id)
            return None, None

        try:
            line = RouteParser.parse_line(route_data)
        except DataParsingError as exc:
            logger.warning("Failed to parse route %s: %s", route_id, exc)
            return None, route_data

        if include_schedules:
            schedule_trips = self._load_schedule_trips(route_id, line)
            if schedule_trips:
                line.trips = schedule_trips

        return line, route_data

    def _load_schedule_trips(self, route_id: str, line: BusLine) -> list[Trip]:
        if not line.stops:
            return line.trips

        outbound_start = line.stops[0].name
        outbound_end = line.stops[-1].name
        inbound_start = line.stops[-1].name
        inbound_end = line.stops[0].name

        merged_trips: list[Trip] = []
        for direction, start_address, end_address in (
            (0, outbound_start, outbound_end),
            (1, inbound_start, inbound_end),
        ):
            try:
                schedule_data = self.client.fetch_grouped_schedule(route_id, direction)
            except APIRequestError as exc:
                logger.warning("Schedule request failed for route %s direction %s: %s", route_id, direction, exc)
                schedule_data = None

            parsed = RouteParser.parse_grouped_schedule(
                schedule_data,
                route_name=line.route_name,
                start_address=start_address,
                end_address=end_address,
                direction=direction,
            )
            merged_trips.extend(parsed)

        if not merged_trips:
            return line.trips

        unique: dict[tuple[str | None, str | None, str | None], Trip] = {}
        for trip in merged_trips:
            key = (trip.start_time, trip.start_address, trip.end_address)
            unique[key] = trip
        return sorted(unique.values(), key=lambda trip: (trip.start_time or "", trip.trip_id))
