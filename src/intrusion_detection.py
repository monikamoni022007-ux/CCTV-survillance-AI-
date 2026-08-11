from __future__ import annotations

from typing import Any

import cv2
import numpy as np

try:
    from .utils import point_in_polygon
except ImportError:  # pragma: no cover
    from utils import point_in_polygon


class RestrictedAreaDetector:
    def __init__(self, polygon: np.ndarray | None = None) -> None:
        self.polygon = polygon or np.array([[250, 350], [650, 350], [650, 650], [250, 650]], dtype=np.int32)
        self.active_intrusions: dict[int, dict[str, Any]] = {}
        self.history: list[dict[str, Any]] = []

    def update(self, detections: list[dict[str, Any]], frame_shape: tuple[int, int] | None = None) -> list[dict[str, Any]]:
        intrusions: list[dict[str, Any]] = []
        for detection in detections:
            if detection.get("class_name", "").lower() != "person":
                continue
            track_id = detection.get("track_id")
            if track_id is None:
                continue
            x1, y1, x2, y2 = detection["bbox"]
            bottom_center = ((x1 + x2) / 2.0, y2)
            if point_in_polygon(bottom_center, self.polygon.reshape((-1, 1, 2))):
                if track_id not in self.active_intrusions:
                    self.active_intrusions[track_id] = {"entered_at": None, "last_seen": None}
                self.active_intrusions[track_id]["last_seen"] = bottom_center
                if self.active_intrusions[track_id]["entered_at"] is None:
                    self.active_intrusions[track_id]["entered_at"] = bottom_center
                    intrusions.append({"person_id": track_id, "point": bottom_center})
        return intrusions

    def draw(self, frame: np.ndarray) -> np.ndarray:
        annotated = frame.copy()
        cv2.polylines(annotated, [self.polygon.reshape((-1, 1, 2))], True, (0, 0, 255), 3)
        cv2.putText(annotated, "Restricted Area", (20, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
        return annotated 