# UPSC Daily Audio Email

Automated daily UPSC Prelims newspaper analysis:

1. Pull headlines from The Hindu, Indian Express, and PIB
2. Build a listenable Prelims-focused script
3. Convert it to MP3
4. Email the audio + text every morning

Built for working professionals who want a podcast-style current affairs workflow.

## What you get each morning

- Email subject: `UPSC Prelims Daily Audio | 21 Aug 2026`
- Attached MP3 (about 15 minutes by default)
- Full text script in the email body

## Quick start on your server

```bash
git clone <your-repo-url>
cd upsc-daily-audio
cp .env.example .env
nano .env
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m src.main
```

## Required `.env` values

```env
RECIPIENT_EMAIL=you@example.com
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your.sender@gmail.com
SMTP_PASSWORD=your-gmail-app-password
```

### Gmail setup

1. Enable 2-step verification on the sender Gmail account
2. Create an App Password: Google Account -> Security -> App passwords
3. Put that 16-character password in `SMTP_PASSWORD`

## Optional: better analysis with OpenAI

```env
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4o-mini
```

Without this key, the service still works using a rule-based Prelims script.

Audio generation tries, in order:

1. `edge-tts` (best free Indian English voice)
2. `gTTS` fallback
3. OpenAI TTS if `OPENAI_API_KEY` is set

## Schedule daily delivery

```bash
bash deploy/install.sh
```

Default cron time: **06:30 AM server local time**

For IST on a UTC server, use:

```cron
30 1 * * * cd /opt/upsc-daily-audio && /opt/upsc-daily-audio/.venv/bin/python -m src.main >> /opt/upsc-daily-audio/output/cron.log 2>&1
```

## Voices

- English: `en-IN-PrabhatNeural`
- Hindi: `hi-IN-MadhurNeural`

Set in `.env`:

```env
TTS_VOICE=en-IN-PrabhatNeural
LANGUAGE=en
```

## Notes

- This tool is for Prelims current affairs listening, not a replacement for MCQ practice.
- Keep a fixed 20-minute daily block for 30-50 Prelims MCQs.
- Sources are public RSS feeds; if one feed fails, others still run.
