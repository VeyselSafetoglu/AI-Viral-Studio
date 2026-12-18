"""
voice.py — Free, high-quality neural text-to-speech powered by Microsoft Edge-TTS.
No local XTTS model required. Requires an internet connection only during synthesis.
"""
import asyncio
from pathlib import Path
from typing import Callable, Optional

# Available neural voice presets
EN_VOICES = {
    "Jenny (English Female)":  "en-US-JennyNeural",
    "Guy (English Male)":      "en-US-GuyNeural",
    "Aria (English Female)":   "en-US-AriaNeural",
}

TR_VOICES = {
    "Emel (Turkish Female)":   "tr-TR-EmelNeural",
    "Ahmet (Turkish Male)":    "tr-TR-AhmetNeural",
}

ALL_VOICES = {**EN_VOICES, **TR_VOICES}


async def _generate_async(text: str, output_path: str, voice: str) -> str:
    import edge_tts
    communicate = edge_tts.Communicate(text, voice)
    await communicate.save(output_path)
    return output_path


def generate(
    text: str,
    output_path: str,
    voice: str = "en-US-JennyNeural",
    log: Optional[Callable] = None,
) -> str:
    """
    Converts text to speech and saves it to output_path.
    Typically takes 2-5 seconds.
    """
    if log: log(f"[TTS] Generating speech with Edge-TTS... ({voice})")
    try:
        asyncio.run(_generate_async(text, output_path, voice))
    except RuntimeError:
        # Handle environments where an event loop is already running
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(_generate_async(text, output_path, voice))
        loop.close()
    if log: log(f"[TTS] Audio ready: {Path(output_path).name}")
    return output_path


def list_voices() -> dict:
    return dict(ALL_VOICES)
