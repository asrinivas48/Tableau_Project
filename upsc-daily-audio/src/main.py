from __future__ import annotations

import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from .analyzer import build_analysis_script
from .config import get_settings
from .email_sender import send_daily_email, subject_date_for_timezone
from .news_fetcher import fetch_news
from .tts import text_to_speech


def run() -> int:
    settings = get_settings()
    settings.output_dir.mkdir(parents=True, exist_ok=True)

    print("Fetching today's headlines...")
    items = fetch_news()
    print(f"Fetched {len(items)} unique headlines.")

    print("Building UPSC Prelims analysis script...")
    script = build_analysis_script(items, settings)

    date_slug = datetime.now(ZoneInfo(settings.timezone)).strftime("%Y-%m-%d")
    script_path = settings.output_dir / f"{date_slug}.txt"
    audio_path = settings.output_dir / f"upsc-daily-{date_slug}.mp3"
    script_path.write_text(script, encoding="utf-8")

    print(f"Generating audio with voice: {settings.tts_voice}")
    text_to_speech(
        script,
        settings.tts_voice,
        audio_path,
        language=settings.language,
        openai_api_key=settings.openai_api_key,
    )

    subject_date = subject_date_for_timezone(settings.timezone)
    print(f"Sending email to {settings.recipient_email}...")
    send_daily_email(settings, subject_date, script, audio_path)

    print("Done.")
    print(f"Script: {script_path}")
    print(f"Audio:  {audio_path}")
    return 0


def main() -> None:
    try:
        raise SystemExit(run())
    except Exception as exc:  # noqa: BLE001 - top-level CLI guard
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc


if __name__ == "__main__":
    main()
