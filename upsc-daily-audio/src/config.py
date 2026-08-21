from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    recipient_email: str
    smtp_host: str
    smtp_port: int
    smtp_user: str
    smtp_password: str
    smtp_from: str
    openai_api_key: str | None
    openai_model: str
    tts_voice: str
    target_minutes: int
    language: str
    timezone: str
    output_dir: Path


def get_settings() -> Settings:
    missing = [
        key
        for key, value in {
            "RECIPIENT_EMAIL": os.getenv("RECIPIENT_EMAIL"),
            "SMTP_HOST": os.getenv("SMTP_HOST"),
            "SMTP_USER": os.getenv("SMTP_USER"),
            "SMTP_PASSWORD": os.getenv("SMTP_PASSWORD"),
        }.items()
        if not value
    ]
    if missing:
        raise ValueError(f"Missing required environment variables: {', '.join(missing)}")

    smtp_from = os.getenv("SMTP_FROM") or os.getenv("SMTP_USER", "")
    return Settings(
        recipient_email=os.environ["RECIPIENT_EMAIL"],
        smtp_host=os.environ["SMTP_HOST"],
        smtp_port=int(os.getenv("SMTP_PORT", "587")),
        smtp_user=os.environ["SMTP_USER"],
        smtp_password=os.environ["SMTP_PASSWORD"],
        smtp_from=smtp_from,
        openai_api_key=os.getenv("OPENAI_API_KEY") or None,
        openai_model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        tts_voice=os.getenv("TTS_VOICE", "en-IN-PrabhatNeural"),
        target_minutes=int(os.getenv("TARGET_MINUTES", "15")),
        language=os.getenv("LANGUAGE", "en"),
        timezone=os.getenv("TIMEZONE", "Asia/Kolkata"),
        output_dir=Path(os.getenv("OUTPUT_DIR", "output")),
    )
