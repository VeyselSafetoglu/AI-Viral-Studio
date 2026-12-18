"""
voice.py — Microsoft Edge-TTS ile ücretsiz, yüksek kaliteli Türkçe seslendirme.
XTTS'e gerek yok. İnternet bağlantısı gerekir (sadece ses üretiminde).
"""
import asyncio
from pathlib import Path
from typing import Callable, Optional

# Türkçe ses seçenekleri (en kaliteliler)
TR_VOICES = {
    "Emel (Kadın) — Doğal":    "tr-TR-EmelNeural",
    "Ahmet (Erkek) — Doğal":   "tr-TR-AhmetNeural",
}

EN_VOICES = {
    "Jenny (Kadın)":  "en-US-JennyNeural",
    "Guy (Erkek)":    "en-US-GuyNeural",
    "Aria (Kadın)":   "en-US-AriaNeural",
}

ALL_VOICES = {**TR_VOICES, **EN_VOICES}


async def _generate_async(text: str, output_path: str, voice: str) -> str:
    import edge_tts
    communicate = edge_tts.Communicate(text, voice)
    await communicate.save(output_path)
    return output_path


def generate(
    text: str,
    output_path: str,
    voice: str = "tr-TR-EmelNeural",
    log: Optional[Callable] = None
) -> str:
    """
    Metni sese çevirir ve output_path'e kaydeder.
    Ortalama 2-5 saniye sürer.
    """
    if log: log(f"[TTS] Edge-TTS seslendiriyor... ({voice})")
    try:
        asyncio.run(_generate_async(text, output_path, voice))
    except RuntimeError:
        # Zaten çalışan event loop varsa (bazı ortamlar)
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(_generate_async(text, output_path, voice))
        loop.close()
    if log: log(f"[TTS] Ses hazır: {Path(output_path).name}")
    return output_path


def list_voices() -> dict:
    return dict(ALL_VOICES)
