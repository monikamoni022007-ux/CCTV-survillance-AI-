from __future__ import annotations

from typing import Any


class CrowdDetector:
    def __init__(self, threshold: int = 6) -> None:
        self.threshold = threshold
        self.alerts: list[dict[str, Any]] = []

    def update(self, detections: list[dict[str, Any]]) -> list[dict[str, Any]]:
        people_count = sum(1 for detection in detections if detection.get("class_name", "").lower() == "person")
        if people_count >= self.threshold:
            return [{"event": "overcrowding", "people_count": people_count}]
        return []
