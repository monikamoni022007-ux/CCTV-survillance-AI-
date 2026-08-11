import os
import smtplib
from email.mime.application import MIMEApplication
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path
from typing import Any

from utils import ensure_dir, get_project_path


class AlertSystem:
    def __init__(self, config: dict[str, Any] | None = None) -> None:
        self.config = config or {}
        self.sent_count = 0
        self.output_dir = ensure_dir(get_project_path("outputs"))

    def send_email(self, subject: str, body: str, screenshot_path: str | None = None) -> bool:
        smtp_host = self.config.get("smtp_host") or os.getenv("SMTP_HOST")
        smtp_port = int(self.config.get("smtp_port") or os.getenv("SMTP_PORT") or 587)
        sender = self.config.get("sender") or os.getenv("SMTP_SENDER")
        password = self.config.get("password") or os.getenv("SMTP_PASSWORD")
        recipient = self.config.get("recipient") or os.getenv("SMTP_RECIPIENT")

        if not all([smtp_host, sender, password, recipient]):
            return False

        message = MIMEMultipart()
        message["From"] = sender
        message["To"] = recipient
        message["Subject"] = subject
        message.attach(MIMEText(body, "plain"))

        if screenshot_path and Path(screenshot_path).exists():
            with open(screenshot_path, "rb") as handle:
                attachment = MIMEApplication(handle.read(), Name=Path(screenshot_path).name)
            attachment["Content-Disposition"] = f"attachment; filename={Path(screenshot_path).name}"
            message.attach(attachment)

        try:
            with smtplib.SMTP(smtp_host, smtp_port, timeout=10) as server:
                server.starttls()
                server.login(sender, password)
                server.sendmail(sender, recipient, message.as_string())
            self.sent_count += 1
            return True
        except Exception:
            return False

    def emit_alert(self, event: str, threat_level: str, person_id: int | None, screenshot_path: str | None = None) -> bool:
        subject = f"Surveillance Alert: {event.upper()}"
        body = f"Threat Level: {threat_level.upper()}\nPerson ID: {person_id or 'N/A'}\nEvent: {event}"
        return self.send_email(subject, body, screenshot_path)
