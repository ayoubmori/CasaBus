from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(slots=True)
class BusStop:
    name: str
    lat: float
    lon: float

    def to_dict(self) -> dict[str, Any]:
        return {"name": self.name, "lat": self.lat, "lon": self.lon}


@dataclass(slots=True)
class Trip:
    trip_id: str
    start_time: str | None
    end_time: str | None
    start_address: str | None
    end_address: str | None

    def to_dict(self) -> dict[str, Any]:
        return {
            "trip_id": self.trip_id,
            "startTime": self.start_time,
            "endTime": self.end_time,
            "startAddress": self.start_address,
            "endAddress": self.end_address,
        }


@dataclass(slots=True)
class BusLine:
    route_name: str
    polyline: str
    stops: list[BusStop] = field(default_factory=list)
    trips: list[Trip] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "route_name": self.route_name,
            "polyline": self.polyline,
            "stops": [stop.to_dict() for stop in self.stops],
            "trips": [trip.to_dict() for trip in self.trips],
        }
