from __future__ import annotations

import logging
from typing import Any

import requests

from casabus_casablanca.config import Settings
from casabus_casablanca.exceptions import APIRequestError

logger = logging.getLogger(__name__)


class CasablancaBusAPIClient:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.session = requests.Session()
        self.session.headers.update(
            {
                "Content-Type": "application/json",
                "User-Agent": settings.user_agent,
            }
        )

    def _build_url(self, endpoint: str) -> str:
        return f"{self.settings.base_url.rstrip('/')}/{endpoint.lstrip('/')}"

    def _post(self, endpoint: str, payload: dict[str, Any], *, allow_404: bool = False) -> dict[str, Any] | None:
        url = self._build_url(endpoint)
        try:
            response = self.session.post(url, json=payload, timeout=self.settings.timeout_seconds)
            if allow_404 and response.status_code == 404:
                logger.warning("Endpoint returned 404: %s", url)
                return None
            response.raise_for_status()
            return response.json()
        except requests.RequestException as exc:
            raise APIRequestError(f"Request failed for {url}: {exc}") from exc

    def fetch_route_detail(self, route_id: str) -> dict[str, Any] | None:
        payload = {"routeId": str(route_id)}
        response = self._post(self.settings.route_detail_endpoint, payload)
        if not response:
            return None
        return response.get("data")

    def fetch_grouped_schedule(self, route_id: str, direction: int) -> list[dict[str, Any]] | None:
        payload = {"routeId": str(route_id), "direction": int(direction)}
        response = self._post(self.settings.schedule_endpoint, payload, allow_404=True)
        if not response:
            return None
        return response.get("data")

    def close(self) -> None:
        self.session.close()
