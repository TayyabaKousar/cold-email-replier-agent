"""Email parsing and optional SMTP delivery helpers."""

import re
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText


def parse_email(content: str) -> tuple[str, str]:
    """Split generated content into subject and body."""
    subject = "Follow-up"
    body = content.strip()

    subject_match = re.match(r"^Subject:\s*(.+?)(?:\n|$)", body, re.IGNORECASE)
    if subject_match:
        subject = subject_match.group(1).strip()
        body = body[subject_match.end() :].strip()

    return subject, body


def send_email_smtp(
    *,
    smtp_host: str,
    smtp_port: int,
    smtp_user: str,
    smtp_password: str,
    from_email: str,
    to_email: str,
    subject: str,
    body: str,
    use_tls: bool = True,
) -> None:
    """Send an email via SMTP."""
    msg = MIMEMultipart()
    msg["From"] = from_email
    msg["To"] = to_email
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "plain"))

    with smtplib.SMTP(smtp_host, smtp_port, timeout=30) as server:
        if use_tls:
            server.starttls()
        server.login(smtp_user, smtp_password)
        server.sendmail(from_email, to_email, msg.as_string())
