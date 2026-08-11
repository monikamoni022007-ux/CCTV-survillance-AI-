import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from decision_engine import DecisionEngine


def test_threat_level_escalates_for_weapon_and_violence():
    engine = DecisionEngine()

    engine.handle_event("restricted_area_intrusion", person_id=7)
    assert engine.current_threat_level == "medium"

    engine.handle_event("loitering", person_id=7, seconds=15)
    assert engine.current_threat_level == "high"

    engine.handle_event("weapon_detected", person_id=99)
    assert engine.current_threat_level == "critical"

    engine.handle_event("violence_detected", person_id=99)
    assert engine.current_threat_level == "critical"
