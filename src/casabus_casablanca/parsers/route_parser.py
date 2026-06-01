from __future__ import annotations

from collections import defaultdict
from typing import Any

import polyline

from casabus_casablanca.exceptions import DataParsingError
from casabus_casablanca.models import BusLine, BusStop, Trip


class RouteParser:
    @staticmethod
    def parse_line(route_data: dict[str, Any]) -> BusLine:
        route_name = route_data.get("routeShortName")
        if not route_name:
            raise DataParsingError("Missing routeShortName in route payload")

        stop_infos = route_data.get("stopInfos", [])
        stops = RouteParser.extract_unique_stops(stop_infos)
        encoded_polyline = RouteParser.build_polyline(stops)
        trips = RouteParser.reconstruct_trips_from_stop_infos(stop_infos)

        return BusLine(
            route_name=route_name,
            polyline=encoded_polyline,
            stops=stops,
            trips=trips,
        )

    @staticmethod
    def extract_unique_stops(stop_infos: list[dict[str, Any]]) -> list[BusStop]:
        deduped: dict[str, dict[str, Any]] = {}
        for stop in stop_infos:
            stop_id = str(stop.get("stopId") or stop.get("stopName") or "")
            if not stop_id:
                continue
            if stop_id not in deduped:
                deduped[stop_id] = stop

        ordered_stops = sorted(deduped.values(), key=lambda item: RouteParser._safe_int(item.get("stopSequence")))

        parsed_stops: list[BusStop] = []
        for stop in ordered_stops:
            lat = RouteParser._safe_float(stop.get("stopLat"))
            lon = RouteParser._safe_float(stop.get("stopLon"))
            if lat is None or lon is None:
                continue
            parsed_stops.append(BusStop(name=str(stop.get("stopName", "")).strip(), lat=lat, lon=lon))
        return parsed_stops

    @staticmethod
    def build_polyline(stops: list[BusStop]) -> str:
        coordinates = [(stop.lat, stop.lon) for stop in stops]
        if not coordinates:
            return ""
        return polyline.encode(coordinates, precision=5)

    @staticmethod
    def reconstruct_trips_from_stop_infos(stop_infos: list[dict[str, Any]]) -> list[Trip]:
        grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for stop in stop_infos:
            trip_id = stop.get("tripId")
            if trip_id:
                grouped[str(trip_id)].append(stop)

        trips: list[Trip] = []
        for trip_id, trip_stops in grouped.items():
            ordered = sorted(trip_stops, key=lambda item: RouteParser._safe_int(item.get("stopSequence")))
            if len(ordered) < 2:
                continue

            first_stop = ordered[0]
            last_stop = ordered[-1]
            trips.append(
                Trip(
                    trip_id=trip_id,
                    start_time=first_stop.get("departureTime"),
                    end_time=last_stop.get("departureTime"),
                    start_address=first_stop.get("stopName"),
                    end_address=last_stop.get("stopName"),
                )
            )

        return sorted(trips, key=lambda trip: (trip.start_time or "", trip.trip_id))

    @staticmethod
    def parse_grouped_schedule(
        schedule_data: list[dict[str, Any]] | None,
        *,
        route_name: str,
        start_address: str | None,
        end_address: str | None,
        direction: int,
    ) -> list[Trip]:
        if not schedule_data:
            return []

        trips: list[Trip] = []
        for hour_group in schedule_data:
            for timesheet in hour_group.get("timesheetList", []):
                hh = int(timesheet.get("hh", 0))
                mm = int(timesheet.get("mm", 0))
                trip_id = str(timesheet.get("tripId") or f"{route_name}_{direction}_{hh:02d}_{mm:02d}")
                trips.append(
                    Trip(
                        trip_id=trip_id,
                        start_time=f"{hh:02d}:{mm:02d}:00",
                        end_time=None,
                        start_address=start_address,
                        end_address=end_address,
                    )
                )

        unique: dict[tuple[str | None, str | None, str | None], Trip] = {}
        for trip in trips:
            key = (trip.start_time, trip.start_address, trip.end_address)
            unique[key] = trip
        return sorted(unique.values(), key=lambda trip: (trip.start_time or "", trip.trip_id))

    @staticmethod
    def _safe_int(value: Any) -> int:
        try:
            return int(value)
        except (TypeError, ValueError):
            return 0

    @staticmethod
    def _safe_float(value: Any) -> float | None:
        try:
            return float(value)
        except (TypeError, ValueError):
            return None
