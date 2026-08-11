from __future__ import annotations

from typing import Any


class ViolenceDetector:
    def __init__(self) -> None:
        self.events: list[dict[str, Any]] = []

    def detect(self, detections: list[dict[str, Any]]) -> list[dict[str, Any]]:
        violence_events: list[dict[str, Any]] = []
        for detection in detections:
            name = detection.get("class_name", "").lower()
            if "fight" in name or "violence" in name or "assault" in name or "gun" in name or "knife" in name:
                violence_events.append({"event": "violence_detected", "person_id": detection.get("track_id")})
        return violence_events
