from __future__ import annotations

from typing import Any

import cv2
import numpy as np
from ultralytics import YOLO

try:
    from .utils import get_project_path
except ImportError:  # pragma: no cover
    from utils import get_project_path


class YOLO11Detector:
    def __init__(self, weights: str | None = None, confidence: float = 0.35) -> None:
        self.confidence = confidence
        self.weights = weights or str(get_project_path("yolo11n.pt"))
        self.model = YOLO(self.weights)
        self.target_classes = {0, 1, 2, 3, 5, 6, 7, 15, 16, 27, 33}

    def detect(self, frame: np.ndarray) -> list[dict[str, Any]]:
        if frame is None:
            return []
        results = self.model(frame, conf=self.confidence, stream=False, imgsz=640, classes=list(self.target_classes))
        detections: list[dict[str, Any]] = []
        if not results:
            return detections

        result = results[0]
        boxes = getattr(result, "boxes", None)
        if boxes is None:
            return detections

        for idx, box in enumerate(boxes.xyxy):
            x1, y1, x2, y2 = map(float, box[:4])
            cls_id = int(boxes.cls[idx]) if len(boxes.cls) > idx else -1
            conf = float(boxes.conf[idx]) if len(boxes.conf) > idx else 0.0
            class_name = self.model.names.get(cls_id, "unknown") if hasattr(self.model, "names") else "unknown"
            detections.append(
                {
                    "class_id": cls_id,
                    "class_name": class_name,
                    "confidence": conf,
                    "bbox": (x1, y1, x2, y2),
                    "centroid": ((x1 + x2) / 2.0, (y1 + y2) / 2.0),
                    "track_id": None,
                }
            )
        return detections

    def track_frame(self, frame: np.ndarray) -> list[dict[str, Any]]:
        if frame is None:
            return []
        results = self.model.track(
            frame,
            conf=self.confidence,
            persist=True,
            tracker="bytetrack.yaml",
            stream=False,
            imgsz=640,
            classes=list(self.target_classes),
        )
        detections: list[dict[str, Any]] = []
        if not results:
            return detections

        result = results[0]
        boxes = getattr(result, "boxes", None)
        if boxes is None:
            return detections

        for idx, box in enumerate(boxes.xyxy):
            x1, y1, x2, y2 = map(float, box[:4])
            cls_id = int(boxes.cls[idx]) if len(boxes.cls) > idx else -1
            conf = float(boxes.conf[idx]) if len(boxes.conf) > idx else 0.0
            track_id = int(boxes.id[idx]) if boxes.id is not None and len(boxes.id) > idx else None
            class_name = self.model.names.get(cls_id, "unknown") if hasattr(self.model, "names") else "unknown"
            detections.append(
                {
                    "class_id": cls_id,
                    "class_name": class_name,
                    "confidence": conf,
                    "bbox": (x1, y1, x2, y2),
                    "centroid": ((x1 + x2) / 2.0, (y1 + y2) / 2.0),
                    "track_id": track_id,
                }
            )
        return detections

    def draw(self, frame: np.ndarray, detections: list[dict[str, Any]]) -> np.ndarray:
        annotated = frame.copy()
        for detection in detections:
            x1, y1, x2, y2 = detection["bbox"]
            label = f"{detection['class_name']}"
            if detection.get("track_id") is not None:
                label += f" #{detection['track_id']}"
            cv2.rectangle(annotated, (int(x1), int(y1)), (int(x2), int(y2)), (0, 255, 0), 2)
            cv2.putText(annotated, label, (int(x1), max(10, int(y1) - 5)), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
        return annotated