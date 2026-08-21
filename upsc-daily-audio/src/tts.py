from __future__ import annotations

import asyncio
from pathlib import Path

import edge_tts
from gtts import gTTS
from openai import OpenAI


async def _edge_tts(text: str, voice: str, output_path: Path) -> None:
    communicate = edge_tts.Communicate(text=text, voice=voice)
    await communicate.save(str(output_path))


def _gtts(text: str, language: str, output_path: Path) -> None:
    lang = "hi" if language.lower().startswith("hi") else "en"
    gTTS(text=text, lang=lang).save(str(output_path))


def _openai_tts(text: str, api_key: str, model: str, output_path: Path) -> None:
    client = OpenAI(api_key=api_key)
    voice = "alloy"
    with client.audio.speech.with_streaming_response.create(
        model=model,
        voice=voice,
        input=text,
    ) as response:
        response.stream_to_file(str(output_path))


def text_to_speech(
    text: str,
    voice: str,
    output_path: Path,
    *,
    language: str = "en",
    openai_api_key: str | None = None,
    openai_tts_model: str = "tts-1",
) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    errors: list[str] = []

    try:
        asyncio.run(_edge_tts(text, voice, output_path))
        return output_path
    except Exception as exc:  # noqa: BLE001 - try next backend
        errors.append(f"edge-tts failed: {exc}")

    try:
        _gtts(text, language, output_path)
        return output_path
    except Exception as exc:  # noqa: BLE001 - try next backend
        errors.append(f"gTTS failed: {exc}")

    if openai_api_key:
        try:
            _openai_tts(text, openai_api_key, openai_tts_model, output_path)
            return output_path
        except Exception as exc:  # noqa: BLE001 - report all failures
            errors.append(f"OpenAI TTS failed: {exc}")

    joined = " | ".join(errors)
    raise RuntimeError(f"Could not generate audio. {joined}")
