"""
transcriber.py — faster-whisper ile hızlı ses-metin dönüşümü.
"""
import os
import subprocess
from pathlib import Path
from typing import List, Dict, Optional, Callable

def extract_audio(video_path: str, output_wav: str, log: Optional[Callable] = None) -> str:
    """FFmpeg ile videodan WAV ses dosyası çıkarır."""
    if log: log(f"[STT] Ses çıkarılıyor: {Path(video_path).name}")
    cmd = [
        "ffmpeg", "-y", "-i", video_path,
        "-vn", "-acodec", "pcm_s16le", "-ar", "16000", "-ac", "1",
        output_wav, "-loglevel", "error"
    ]
    result = subprocess.run(cmd, capture_output=True)
    if result.returncode != 0:
        raise RuntimeError(f"FFmpeg hatası: {result.stderr.decode(errors='replace')}")
    if log: log(f"[STT] Ses hazır: {Path(output_wav).name}")
    return output_wav


def transcribe(
    audio_path: str,
    model_size: str = "tiny",
    language: Optional[str] = None,
    log: Optional[Callable] = None
) -> List[Dict]:
    """
    faster-whisper ile transkripsiyon.
    Returns: [{"start": float, "end": float, "text": str}, ...]
    """
    from faster_whisper import WhisperModel
    if log: log(f"[STT] Whisper ({model_size}) dinliyor...")

    lang = None if language in (None, "auto", "") else language
    model = WhisperModel(model_size, device="cpu", compute_type="int8")
    segments_iter, info = model.transcribe(audio_path, language=lang, beam_size=1)

    segments = []
    for seg in segments_iter:
        segments.append({
            "start": round(seg.start, 3),
            "end":   round(seg.end,   3),
            "text":  seg.text.strip()
        })

    if log: log(f"[STT] {len(segments)} segment tespit edildi. Dil: {info.language}")
    return segments


def get_full_text(segments: List[Dict]) -> str:
    """Segment listesinden düz metin döndürür."""
    return " ".join(s["text"] for s in segments).strip()
