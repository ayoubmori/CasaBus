from casabus_casablanca.services.scraper import CasablancaBusScraperService


class MockClient:
    def __init__(self, route_payload: dict):
        self.route_payload = route_payload

    def fetch_route_detail(self, route_id: str):
        assert route_id == "5"
        return self.route_payload

    def fetch_grouped_schedule(self, route_id: str, direction: int):
        return None


def test_scrape_route_falls_back_to_trip_reconstruction(route_detail_payload: dict) -> None:
    client = MockClient(route_detail_payload)
    service = CasablancaBusScraperService(client, request_delay_seconds=0)

    line, raw_payload = service.scrape_route("5", include_schedules=True)

    assert line is not None
    assert raw_payload is not None
    assert line.route_name == "L005"
    assert len(line.trips) >= 1
