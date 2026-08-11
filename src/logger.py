import csv
import json
from datetime import datetime
from pathlib import Path
from typing import Any

from utils import ensure_dir, get_project_path


class IncidentLogger:
    def __init__(self, log_dir: str | None = None) -> None:
        self.log_dir = ensure_dir(log_dir or get_project_path("logs"))
        self.json_path = self.log_dir / "incidents.json"
        self.csv_path = self.log_dir / "incidents.csv"
        self._history: list[dict[str, Any]] = []
        self._load_history()

    def _load_history(self) -> None:
        if self.json_path.exists():
            try:
                self._history = json.loads(self.json_path.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                self._history = []

    def log_incident(self, incident: dict[str, Any]) -> dict[str, Any]:
        record = {
            "timestamp": incident.get("timestamp") or datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "event": incident.get("event", "unknown"),
            "threat_level": incident.get("threat_level", "low"),
            "person_id": incident.get("person_id"),
            "details": incident.get("details", {}),
            "screenshot_path": incident.get("screenshot_path"),
        }
        self._history.append(record)
        self.json_path.write_text(json.dumps(self._history, indent=2), encoding="utf-8")

        with self.csv_path.open("a", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=["timestamp", "event", "threat_level", "person_id", "details", "screenshot_path"])
            if self.csv_path.stat().st_size == 0:
                writer.writeheader()
            writer.writerow(record)

        return record

    def get_history(self) -> list[dict[str, Any]]:
        return list(self._history)
