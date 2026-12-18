"""
config.py — API key ve uygulama ayar yönetimi.
"""
import json
import os
from pathlib import Path

CONFIG_PATH = Path(__file__).parent / "config.json"

DEFAULTS = {
    "pexels_api_key": "",
    "pixabay_api_key": "",
    "youtube_client_secret": "client_secret.json",
    "edge_tts_voice": "tr-TR-EmelNeural",
    "whisper_model": "tiny",
    "output_dir": "output",
    "temp_dir": "temp",
}

def load() -> dict:
    if CONFIG_PATH.exists():
        try:
            with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
            # Merge with defaults so new keys always exist
            merged = {**DEFAULTS, **data}
            return merged
        except Exception:
            pass
    return dict(DEFAULTS)

def save(cfg: dict) -> None:
    with open(CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=2, ensure_ascii=False)

def get(key: str, fallback=None):
    return load().get(key, fallback)

def set_key(key: str, value) -> None:
    cfg = load()
    cfg[key] = value
    save(cfg)
