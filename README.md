# AI-Driven Real-Time Video Surveillance and Anomaly Detection System

This project implements a modular Python surveillance system using YOLOv11, OpenCV, ByteTrack, and a rule-based decision engine.

## Features
- Person and vehicle detection using YOLOv11
- ByteTrack-based object tracking with unique IDs
- Restricted-area intrusion detection with a polygon zone
- Loitering detection
- Violence detection hooks
- Abandoned object detection
- Overcrowding detection
- Weapon detection support
- Threat-level-based decision making
- Email alerts through SMTP
- Screenshot capture and incident logging

## Structure
- src/main.py: the main application entry point
- src/detect.py: YOLOv11 detection layer
- src/track.py: ByteTrack wrapper
- src/intrusion_detection.py: restricted-area detection
- src/loitering_detection.py: loitering logic
- src/violence_detection.py: violence event hooks
- src/abandoned_object.py: unattended-object logic
- src/crowd_detection.py: overcrowding logic
- src/decision_engine.py: rule-based AI decision engine
- src/alert_system.py: SMTP alerting
- src/logger.py: incident logging

## Installation
1. Create and activate a Python 3.12+ virtual environment.
2. Install dependencies: `pip install -r requirements.txt`
3. Place a YOLOv11 weights file at the project root as `yolo11n.pt`.
4. Run the system: `python src/main.py --source videos/test.mp4.mp4`

## Notes
The repository includes a lightweight regression test for the decision engine.
