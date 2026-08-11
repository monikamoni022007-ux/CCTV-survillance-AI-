from __future__ import annotations

from typing import Any


class DecisionEngine:
    def __init__(self) -> None:
        self.current_threat_level = "low"
        self.current_action = "ignore"
        self.incidents: list[dict[str, Any]] = []
        self._severity_rank = {"low": 1, "medium": 2, "high": 3, "critical": 4}

    def _update_threat(self, threat_level: str) -> None:
        if self._severity_rank[threat_level] > self._severity_rank[self.current_threat_level]:
            self.current_threat_level = threat_level

    def _action_for_threat(self, threat_level: str) -> str:
        mapping = {
            "low": "monitor",
            "medium": "warn",
            "high": "send_alert",
            "critical": "emergency",
        }
        return mapping[threat_level]

    def handle_event(self, event_type: str, person_id: int | None = None, details: dict[str, Any] | None = None, **kwargs: Any) -> dict[str, Any]:
        details = details or {}
        details = {**details, **kwargs}
        threat_level = self.current_threat_level
        action = self.current_action

        if event_type == "restricted_area_intrusion":
            threat_level = "medium"
        elif event_type in {"loitering", "abandoned_object_detected", "overcrowding"}:
            threat_level = "high"
        elif event_type in {"weapon_detected", "violence_detected"}:
            threat_level = "critical"
        elif event_type == "multiple_intrusions":
            threat_level = "high"

        self._update_threat(threat_level)
        action = self._action_for_threat(self.current_threat_level)
        self.current_action = action

        decision = {
            "event": event_type,
            "threat_level": self.current_threat_level,
            "action": action,
            "person_id": person_id,
            "details": details,
        }
        self.incidents.append(decision)
        return decision

    def get_summary(self) -> dict[str, Any]:
        return {
            "current_threat_level": self.current_threat_level,
            "current_action": self.current_action,
            "incident_count": len(self.incidents),
        }
