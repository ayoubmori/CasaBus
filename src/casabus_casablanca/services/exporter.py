from __future__ import annotations

from pathlib import Path
from typing import Any
import json

from casabus_casablanca.utils.files import ensure_parent_dir


def write_json(path: str | Path, payload: dict[str, Any]) -> Path:
    file_path = Path(path)
    ensure_parent_dir(file_path)
    file_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return file_path
