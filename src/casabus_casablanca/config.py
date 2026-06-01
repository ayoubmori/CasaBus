from __future__ import annotations

from dataclasses import dataclass
import os
from pathlib import Path


@dataclass(slots=True)
class Settings:
    base_url: str = "https://api.alsaalbaida.ma/api"
    route_detail_endpoint: str = "Routes/routedetail"
    schedule_endpoint: str = "Horaires/getGroupedHoraireCalendar"
    timeout_seconds: int = 20
    request_delay_seconds: float = 0.2
    output_dir: Path = Path("data/output")
    include_schedules: bool = True
    log_level: str = "INFO"
    user_agent: str = "CasabusCasablancaScraper/0.1.0"

    @classmethod
    def from_env(cls) -> "Settings":
        defaults = cls()
        return cls(
            base_url=os.getenv("CASABUS_BASE_URL", defaults.base_url),
            route_detail_endpoint=os.getenv(
                "CASABUS_ROUTE_DETAIL_ENDPOINT", defaults.route_detail_endpoint
            ),
            schedule_endpoint=os.getenv("CASABUS_SCHEDULE_ENDPOINT", defaults.schedule_endpoint),
            timeout_seconds=int(
                os.getenv("CASABUS_TIMEOUT_SECONDS", str(defaults.timeout_seconds))
            ),
            request_delay_seconds=float(
                os.getenv(
                    "CASABUS_REQUEST_DELAY_SECONDS",
                    str(defaults.request_delay_seconds),
                )
            ),
            output_dir=Path(os.getenv("CASABUS_OUTPUT_DIR", str(defaults.output_dir))),
            include_schedules=os.getenv("CASABUS_INCLUDE_SCHEDULES", "true").strip().lower()
            in {"1", "true", "yes", "on"},
            log_level=os.getenv("CASABUS_LOG_LEVEL", defaults.log_level),
        )
