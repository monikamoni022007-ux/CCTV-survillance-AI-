from __future__ import annotations

import argparse
import os
import sys
import time
from datetime import datetime
from pathlib import Path

import cv2
import numpy as np

try:
    from .alert_system import AlertSystem
    from .decision_engine import DecisionEngine
    from .detect import YOLO11Detector
    from .intrusion_detection import RestrictedAreaDetector
    from .logger import IncidentLogger
    from .loitering_detection import LoiteringDetector
    from .track import ByteTrackManager
    from .utils import ensure_dir, get_project_path
    from .violence_detection import ViolenceDetector
    from .abandoned_object import AbandonedObjectDetector
    from .crowd_detection import CrowdDetector
except ImportError:  # pragma: no cover
    from alert_system import AlertSystem
    from decision_engine import DecisionEngine
    from detect import YOLO11Detector
    from intrusion_detection import RestrictedAreaDetector
    from logger import IncidentLogger
    from loitering_detection import LoiteringDetector
    from track import ByteTrackManager
    from utils import ensure_dir, get_project_path
    from violence_detection import ViolenceDetector
    from abandoned_object import AbandonedObjectDetector
    from crowd_detection import CrowdDetector


class SurveillanceSystem:
    def __init__(self, video_path: str | None = None, output_dir: str | None = None, config: dict | None = None) -> None:
        self.video_path = video_path or str(get_project_path("videos", "test.mp4.mp4"))
        self.output_dir = ensure_dir(output_dir or get_project_path("outputs"))
        self.screenshot_dir = ensure_dir(get_project_path("screenshots"))
        self.config = config or {}
        self.detector = YOLO11Detector(confidence=float(self.config.get("confidence", 0.35)))
        self.tracker = ByteTrackManager(self.detector)
        self.intrusion_detector = RestrictedAreaDetector()
        self.loitering_detector = LoiteringDetector(threshold_seconds=float(self.config.get("loitering_seconds", 10)))
        self.violence_detector = ViolenceDetector()
        self.abandoned_detector = AbandonedObjectDetector(threshold_seconds=float(self.config.get("abandoned_seconds", 15)))
        self.crowd_detector = CrowdDetector(threshold=int(self.config.get("crowd_threshold", 6)))
        self.decision_engine = DecisionEngine()
        self.alert_system = AlertSystem(self.config)
        self.logger = IncidentLogger(self.config.get("log_dir") or str(get_project_path("logs")))
        self.last_frame = None

    def _save_screenshot(self, frame: np.ndarray, event: str, person_id: int | None = None) -> str:
        safe_name = datetime.now().strftime("%Y%m%d_%H%M%S")
        if person_id is not None:
            safe_name += f"_{person_id}"
        path = self.screenshot_dir / f"{safe_name}_{event}.png"
        cv2.imwrite(str(path), frame)
        return str(path)

    def _handle_event(self, event: str, frame: np.ndarray, person_id: int | None = None, details: dict | None = None) -> None:
        decision = self.decision_engine.handle_event(event, person_id=person_id, details=details or {})
        screenshot_path = self._save_screenshot(frame, event, person_id)
        self.logger.log_incident({
            "event": event,
            "threat_level": decision["threat_level"],
            "person_id": person_id,
            "details": details or {},
            "screenshot_path": screenshot_path,
        })
        self.alert_system.emit_alert(event, decision["threat_level"], person_id, screenshot_path)

    def _resolve_source(self, source: str | None = None) -> tuple[object, object]:
        requested = str(source or self.video_path).strip()
        if not requested:
            requested = self.video_path

        candidates: list[object] = []
        if requested.isdigit():
            candidates.append(int(requested))
        else:
            candidates.append(requested)

        candidates.append(self.video_path)

        for candidate in candidates:
            if isinstance(candidate, int):
                cap = cv2.VideoCapture(candidate)
            else:
                candidate_path = Path(candidate)
                if candidate_path.exists():
                    cap = cv2.VideoCapture(str(candidate_path))
                else:
                    cap = cv2.VideoCapture(str(candidate))
            if cap.isOpened():
                return cap, candidate
        return None, None

    def run(self, source: str | None = None) -> None:
        cap, used_source = self._resolve_source(source)
        if cap is None:
            print(f"Unable to open any video source. Tried: {source or self.video_path}")
            return

        while True:
            ret, frame = cap.read()
            if not ret:
                break

            detections = self.tracker.process_frame(frame)
            annotated = self.detector.draw(frame, detections)
            annotated = self.intrusion_detector.draw(annotated)

            intrusions = self.intrusion_detector.update(detections)
            if intrusions:
                for intrusion in intrusions:
                    self._handle_event("restricted_area_intrusion", annotated, person_id=intrusion["person_id"], details={"location": "restricted_area"})

            loitering_events = self.loitering_detector.update(intrusions)
            for loitering in loitering_events:
                self._handle_event("loitering", annotated, person_id=loitering["person_id"], details={"seconds": loitering["seconds"]})

            violence_events = self.violence_detector.detect(detections)
            for violence in violence_events:
                self._handle_event("violence_detected", annotated, person_id=violence.get("person_id"), details={"event": violence["event"]})

            abandoned_events = self.abandoned_detector.update(detections)
            for abandoned in abandoned_events:
                self._handle_event("abandoned_object_detected", annotated, person_id=abandoned.get("person_id"), details={"seconds": abandoned["seconds"]})

            crowd_events = self.crowd_detector.update(detections)
            for crowd in crowd_events:
                self._handle_event("overcrowding", annotated, person_id=None, details={"people_count": crowd["people_count"]})

            if any(item.get("class_name", "").lower() in {"gun", "knife"} for item in detections):
                self._handle_event("weapon_detected", annotated, person_id=None, details={"weapon": True})

            cv2.putText(annotated, f"Threat: {self.decision_engine.current_threat_level.upper()}", (20, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
            cv2.putText(annotated, f"Action: {self.decision_engine.current_action.upper()}", (20, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 0, 0), 2)
            cv2.putText(annotated, f"People: {sum(1 for item in detections if item.get('class_name','').lower() == 'person')}", (20, 120), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

            cv2.imshow("AI Surveillance System", annotated)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

        cap.release()
        cv2.destroyAllWindows()


def main() -> None:
    parser = argparse.ArgumentParser(description="AI-Driven Real-Time Video Surveillance and Anomaly Detection System")
    parser.add_argument("--source", default=None, help="Video file or camera index")
    parser.add_argument("--confidence", default=0.35, type=float, help="Detection confidence")
    parser.add_argument("--crowd-threshold", default=6, type=int, help="Person count threshold for overcrowding")
    parser.add_argument("--loitering-seconds", default=10.0, type=float, help="Seconds before loitering alert")
    parser.add_argument("--abandoned-seconds", default=15.0, type=float, help="Seconds before abandoned object alert")
    args = parser.parse_args()

    config = {
        "confidence": args.confidence,
        "crowd_threshold": args.crowd_threshold,
        "loitering_seconds": args.loitering_seconds,
        "abandoned_seconds": args.abandoned_seconds,
    }
    system = SurveillanceSystem(video_path=args.source, config=config)
    system.run(args.source)


if __name__ == "__main__":
    main()
