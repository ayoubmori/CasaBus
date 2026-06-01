from casabus_casablanca.parsers.route_parser import RouteParser


def test_parse_line_builds_expected_core_fields(route_detail_payload: dict) -> None:
    line = RouteParser.parse_line(route_detail_payload)

    assert line.route_name == "L005"
    assert len(line.stops) >= 2
    assert line.polyline
    assert len(line.trips) >= 1
    assert line.trips[0].start_time is not None
    assert line.trips[0].end_time is not None


def test_parse_grouped_schedule_creates_trip_objects() -> None:
    schedule_data = [
        {
            "timesheetList": [
                {"hh": 5, "mm": 3},
                {"hh": 5, "mm": 13},
            ]
        }
    ]

    trips = RouteParser.parse_grouped_schedule(
        schedule_data,
        route_name="L005",
        start_address="TERMINUS ABOUAB AL OULFA",
        end_address="TERMINUS CASA PORT",
        direction=0,
    )

    assert len(trips) == 2
    assert trips[0].start_time == "05:03:00"
    assert trips[0].start_address == "TERMINUS ABOUAB AL OULFA"
    assert trips[0].end_address == "TERMINUS CASA PORT"
