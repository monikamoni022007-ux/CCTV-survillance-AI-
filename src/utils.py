import json
import os
import sys
from pathlib import Path
from typing import Any

import cv2
import numpy as np

ROOT_DIR = Path(__file__).resolve().parents[1]


def ensure_dir(path: str | os.PathLike) -> Path:
    path = Path(path)
    path.mkdir(parents=True, exist_ok=True)
    return path


def load_config(path: str | os.PathLike | None = None) -> dict[str, Any]:
    default_path = ROOT_DIR / "config" / "default_settings.json"
    config_path = Path(path) if path else default_path
    if not config_path.exists():
        return {}
    with config_path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def get_project_path(*parts: str) -> Path:
    return ROOT_DIR.joinpath(*parts)


def point_in_polygon(point: tuple[float, float], polygon: np.ndarray) -> bool:
    if polygon is None or len(polygon) == 0:
        return False
    return cv2.pointPolygonTest(polygon, point, False) >= 0


def format_time(now: float | None = None) -> str:
    from datetime import datetime

    dt = datetime.fromtimestamp(now or datetime.now().timestamp())
    return dt.strftime("%Y-%m-%d %H:%M:%S")


def clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def add_workspace_to_path() -> None:
    src_path = str(Path(__file__).resolve().parent)
    if src_path not in sys.path:
        sys.path.insert(0, src_path)
