import logging
import requests
import smtplib
from email.message import EmailMessage

try:
    import notify2
except Exception:
    notify2 = None

logger = logging.getLogger(__name__)

class Notifier:
    """Handles console, Slack, email, and desktop notifications."""

    def __init__(self, cfg):
        self.cfg = cfg
        # Slack
        self.slack_url = cfg.get("slack_webhook_url") if cfg.get("notify_slack") else None
        # Email
        self.email_cfg = cfg.get("email") if cfg.get("notify_email") else None
        # Desktop notifications
        if notify2 and cfg.get("notify_desktop", False):
            try:
                notify2.init("procmon")
            except Exception:
                pass

    def notify(self, title, body):
        """Send notifications via all enabled channels."""
        if self.cfg.get("notify_console", True):
            logger.info("%s - %s", title, body)
            print(f"[ALERT] {title}: {body}")
        if self.slack_url:
            self._notify_slack(title, body)
        if self.email_cfg:
            self._notify_email(title, body)
        if notify2 and self.cfg.get("notify_desktop", False):
            try:
                n = notify2.Notification(title, body)
                n.show()
            except Exception:
                logger.exception("desktop notify failed")

    def _notify_slack(self, title, body):
        try:
            payload = {"text": f"*{title}*\n{body}"}
            requests.post(self.slack_url, json=payload, timeout=5)
        except Exception:
            logger.exception("Slack notify failed")

    def _notify_email(self, title, body):
        try:
            msg = EmailMessage()
            msg["Subject"] = title
            msg["From"] = self.email_cfg.get("from")
            msg["To"] = ", ".join(self.email_cfg.get("to", []))
            msg.set_content(body)
            server = smtplib.SMTP(self.email_cfg.get("smtp_server"), self.email_cfg.get("smtp_port"))
            server.starttls()
            server.login(self.email_cfg.get("username"), self.email_cfg.get("password"))
            server.send_message(msg)
            server.quit()
        except Exception:
            logger.exception("Email notify failed")
