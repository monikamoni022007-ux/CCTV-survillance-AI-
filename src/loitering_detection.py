from __future__ import annotations

import time
from typing import Any


class LoiteringDetector:
    def __init__(self, threshold_seconds: float = 10.0) -> None:
        self.threshold_seconds = threshold_seconds
        self.active_people: dict[int, float] = {}
        self.loitering_events: list[dict[str, Any]] = []

    def update(self, intrusions: list[dict[str, Any]]) -> list[dict[str, Any]]:
        events: list[dict[str, Any]] = []
        now = time.time()
        for intrusion in intrusions:
            person_id = intrusion["person_id"]
            if person_id not in self.active_people:
                self.active_people[person_id] = now
            else:
                duration = now - self.active_people[person_id]
                if duration >= self.threshold_seconds:
                    events.append({"person_id": person_id, "seconds": round(duration, 1), "event": "loitering"})
                    self.loitering_events.append({"person_id": person_id, "seconds": round(duration, 1)})
        return events
