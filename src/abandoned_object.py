from __future__ import annotations

import time
from typing import Any


class AbandonedObjectDetector:
    def __init__(self, threshold_seconds: float = 15.0) -> None:
        self.threshold_seconds = threshold_seconds
        self.active_objects: dict[int, float] = {}
        self.alerts: list[dict[str, Any]] = []

    def update(self, detections: list[dict[str, Any]]) -> list[dict[str, Any]]:
        events: list[dict[str, Any]] = []
        now = time.time()
        for detection in detections:
            name = detection.get("class_name", "").lower()
            if name not in {"bag", "suitcase"}:
                continue
            track_id = detection.get("track_id")
            if track_id is None:
                continue
            if track_id not in self.active_objects:
                self.active_objects[track_id] = now
            else:
                duration = now - self.active_objects[track_id]
                if duration >= self.threshold_seconds:
                    events.append({"event": "abandoned_object_detected", "person_id": track_id, "seconds": round(duration, 1)})
                    self.alerts.append({"person_id": track_id, "seconds": round(duration, 1)})
        return events
