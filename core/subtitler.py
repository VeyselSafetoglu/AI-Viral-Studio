"""
subtitler.py — Hormozi stili ASS altyazı üretimi ve yakma.
"""
import subprocess
import re
from pathlib import Path
from typing import List, Dict, Optional, Callable


# ─── ASS Renk Formatı ─────────────────────────────────────────────────────
def _bgr(r, g, b) -> str:
    return f"&H00{b:02X}{g:02X}{r:02X}"

WHITE   = _bgr(255, 255, 255)
YELLOW  = _bgr(255, 220, 0)
ORANGE  = _bgr(255, 140, 0)

# ─── Zaman Biçimlendirme ───────────────────────────────────────────────────
def _ts(sec: float) -> str:
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = sec % 60
    return f"{h}:{m:02d}:{s:06.3f}".replace(".", ",")[:11]

# ─── Hormozi ASS Üretici ───────────────────────────────────────────────────
def segments_to_ass(
    segments: List[Dict],
    output_path: str,
    font_name: str = "Impact",
    font_size: int = 24,
    log: Optional[Callable] = None,
) -> str:
    """
    Segmentleri Hormozi stili ASS altyazı dosyasına dönüştürür.
    Her kelime ayrı ayrı, büyük harf, sarı vurgu.
    """
    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 1

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Hormozi,{font_name},{font_size},{WHITE},&H000000FF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,3,1,2,30,30,120,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = [header]

    for seg in segments:
        raw_text = seg["text"].strip()
        if not raw_text:
            continue

        words = raw_text.split()
        if not words:
            continue

        seg_dur  = seg["end"] - seg["start"]
        word_dur = seg_dur / len(words)

        for i, word in enumerate(words):
            w_start = seg["start"] + i * word_dur
            w_end   = w_start + word_dur
            upper   = word.upper()

            # Build line: previous words dim, current word YELLOW, next words dim
            parts = []
            for j, w in enumerate(words):
                wu = w.upper()
                if j < i:
                    parts.append(f"{{\\c{WHITE}\\alpha&H99&}}{wu}{{\\r}}")
                elif j == i:
                    parts.append(f"{{\\c{YELLOW}\\3c&H000000&\\3a&H00&}}{wu}{{\\r}}")
                else:
                    parts.append(f"{{\\c{WHITE}\\alpha&H99&}}{wu}{{\\r}}")

            text_line = " ".join(parts)
            line = f"Dialogue: 0,{_ts(w_start)},{_ts(w_end)},Hormozi,,0,0,0,,{text_line}"
            lines.append(line)

    content = "\n".join(lines)
    with open(output_path, "w", encoding="utf-8-sig") as f:
        f.write(content)

    if log: log(f"[SUB] ASS altyazı oluşturuldu: {Path(output_path).name}")
    return output_path


def burn_subtitles(
    video_path: str,
    ass_path: str,
    output_path: str,
    log: Optional[Callable] = None,
) -> str:
    """FFmpeg ile ASS altyazısını videoya gömer."""
    if log: log(f"[SUB] Altyazı yakılıyor...")
    ass_escaped = ass_path.replace("\\", "/").replace(":", "\\:")
    cmd = [
        "ffmpeg", "-y", "-i", video_path,
        "-vf", f"ass={ass_escaped}",
        "-c:v", "libx264", "-crf", "18", "-preset", "fast",
        "-c:a", "copy", output_path, "-loglevel", "error"
    ]
    result = subprocess.run(cmd, capture_output=True)
    if result.returncode != 0:
        raise RuntimeError(f"FFmpeg altyazı hatası: {result.stderr.decode(errors='replace')}")
    if log: log(f"[SUB] Altyazı yüklendi: {Path(output_path).name}")
    return output_path
