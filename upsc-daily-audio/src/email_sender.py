from __future__ import annotations

import mimetypes
import smtplib
from datetime import datetime
from email.message import EmailMessage
from pathlib import Path
from zoneinfo import ZoneInfo

from .config import Settings


def send_daily_email(
    settings: Settings,
    subject_date: str,
    script_text: str,
    audio_path: Path,
) -> None:
    message = EmailMessage()
    message["Subject"] = f"UPSC Prelims Daily Audio | {subject_date}"
    message["From"] = settings.smtp_from
    message["To"] = settings.recipient_email

    message.set_content(
        "\n".join(
            [
                "Your daily UPSC Prelims newspaper analysis audio is attached.",
                "",
                "Suggested workflow:",
                "1. Listen to the MP3 while working.",
                "2. Spend 20 minutes on 30-50 Prelims MCQs.",
                "3. Note 5 facts from today's episode into your revision notebook.",
                "",
                "Text version:",
                "----------------",
                script_text,
            ]
        )
    )

    mime_type, _ = mimetypes.guess_type(audio_path.name)
    maintype, subtype = (mime_type or "audio/mpeg").split("/", 1)
    message.add_attachment(
        audio_path.read_bytes(),
        maintype=maintype,
        subtype=subtype,
        filename=audio_path.name,
    )

    with smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=60) as server:
        server.starttls()
        server.login(settings.smtp_user, settings.smtp_password)
        server.send_message(message)


def subject_date_for_timezone(timezone_name: str) -> str:
    now = datetime.now(ZoneInfo(timezone_name))
    return now.strftime("%d %b %Y")
