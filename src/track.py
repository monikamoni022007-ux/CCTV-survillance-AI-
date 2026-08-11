from __future__ import annotations

from typing import Any

import numpy as np

try:
    from .detect import YOLO11Detector
except ImportError:  # pragma: no cover
    from detect import YOLO11Detector


class ByteTrackManager:
    def __init__(self, detector: YOLO11Detector | None = None) -> None:
        self.detector = detector or YOLO11Detector()

    def process_frame(self, frame: np.ndarray) -> list[dict[str, Any]]:
        return self.detector.track_frame(frame)