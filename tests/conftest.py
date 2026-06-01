import json
from pathlib import Path

import pytest


@pytest.fixture()
def route_detail_payload() -> dict:
    fixture_path = Path(__file__).parent / "fixtures" / "route_detail_l005.json"
    payload = json.loads(fixture_path.read_text(encoding="utf-8"))
    return payload["data"] if "data" in payload else payload
