"""
finder.py — yt-dlp ile viral YouTube Shorts arama ve indirme.
"""
import os
from pathlib import Path
from typing import List, Dict, Optional, Callable


def search_viral(
    query: str,
    max_results: int = 6,
    log: Optional[Callable] = None,
) -> List[Dict]:
    """
    YouTube'da konuya göre en popüler Shorts videolarını arar.
    Returns: [{"id", "title", "url", "thumbnail", "duration", "views"}, ...]
    """
    import yt_dlp
    if log: log(f"[FINDER] YouTube'da aranıyor: '{query}' (shorts)")

    ydl_opts = {
        "quiet": True,
        "no_warnings": True,
        "extract_flat": True,
    }

    results = []
    search_q = f"ytsearch{max_results * 3}:{query} shorts"

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(search_q, download=False)
        entries = info.get("entries", []) if info else []

        for e in entries:
            if not e:
                continue
            vid_id = e.get("id", "")
            if not vid_id:
                continue
            results.append({
                "id":        vid_id,
                "title":     e.get("title", "Başlıksız"),
                "url":       f"https://www.youtube.com/watch?v={vid_id}",
                "thumbnail": f"https://img.youtube.com/vi/{vid_id}/mqdefault.jpg",
                "duration":  e.get("duration") or 0,
                "views":     e.get("view_count") or 0,
                "source":    "youtube"
            })
            if len(results) >= max_results:
                break

    # En çok izlenene göre sırala
    results.sort(key=lambda x: x["views"], reverse=True)
    if log: log(f"[FINDER] {len(results)} viral video bulundu.")
    return results


def download_audio_only(
    url: str,
    output_path: str,
    log: Optional[Callable] = None,
) -> str:
    """
    Sadece sesi indirir (klonlama için). WAV olarak kaydeder.
    """
    import yt_dlp
    if log: log(f"[FINDER] Ses indiriliyor: {url}")

    base = output_path.replace(".wav", "")
    ydl_opts = {
        "format": "bestaudio/best",
        "outtmpl": base,
        "postprocessors": [{
            "key": "FFmpegExtractAudio",
            "preferredcodec": "wav",
        }],
        "quiet": True,
        "no_warnings": True,
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])

    # yt-dlp bazen .wav ekler, bazen eklemez
    candidates = [output_path, base + ".wav", base + ".wav.wav"]
    for c in candidates:
        if os.path.exists(c):
            if log: log(f"[FINDER] Ses indirildi: {Path(c).name}")
            return c

    raise FileNotFoundError(f"İndirilen ses dosyası bulunamadı: {candidates}")


def download_video(
    url: str,
    output_dir: str,
    log: Optional[Callable] = None,
) -> str:
    """Video olarak indirir."""
    import yt_dlp
    if log: log(f"[FINDER] Video indiriliyor: {url}")

    ydl_opts = {
        "format": "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best",
        "outtmpl": str(Path(output_dir) / "%(title)s.%(ext)s"),
        "quiet": True,
        "no_warnings": True,
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        filename = ydl.prepare_filename(info)

    if log: log(f"[FINDER] Video indirildi: {Path(filename).name}")
    return filename

def search_stock(query: str, source: str, max_results: int, api_key: str, log: Optional[Callable] = None) -> List[Dict]:
    """Pexels veya Pixabay'da stok video arar."""
    import requests
    if log: log(f"[FINDER] {source.capitalize()}'da aranıyor: '{query}'")
    results = []
    try:
        if source == "pexels":
            url = f"https://api.pexels.com/videos/search?query={query}&per_page={max_results}&orientation=portrait"
            headers = {"Authorization": api_key}
            res = requests.get(url, headers=headers, timeout=10)
            if res.status_code == 200:
                data = res.json()
                for v in data.get("videos", []):
                    # Pexels video files: find best HD quality
                    files = v.get("video_files", [])
                    files.sort(key=lambda x: x.get("width", 0)*x.get("height", 0), reverse=True)
                    best_url = files[0]["link"] if files else ""
                    if not best_url: continue
                    img = v.get("image", "")
                    results.append({
                        "id": str(v.get("id")),
                        "title": f"Pexels Video {v.get('id')}",
                        "url": best_url,
                        "thumbnail": img,
                        "duration": v.get("duration", 0),
                        "views": 0,
                        "source": "pexels"
                    })
        elif source == "pixabay":
            url = f"https://pixabay.com/api/videos/?key={api_key}&q={query}&per_page={max_results}&video_type=film"
            res = requests.get(url, timeout=10)
            if res.status_code == 200:
                data = res.json()
                for v in data.get("hits", []):
                    vid_url = v.get("videos", {}).get("large", {}).get("url", "")
                    if not vid_url:
                        vid_url = v.get("videos", {}).get("medium", {}).get("url", "")
                    if not vid_url: continue
                    pic_id = v.get("picture_id", "")
                    img = f"https://i.vimeocdn.com/video/{pic_id}_295x166.jpg" if pic_id else ""
                    results.append({
                        "id": str(v.get("id")),
                        "title": f"Pixabay Video {v.get('id')}",
                        "url": vid_url,
                        "thumbnail": img,
                        "duration": v.get("duration", 0),
                        "views": v.get("views", 0),
                        "source": "pixabay"
                    })
    except Exception as e:
        if log: log(f"[FINDER] Stok arama hatası: {e}", "err")
    
    if log: log(f"[FINDER] {len(results)} stok video bulundu.")
    return results

def download_stock_video(url: str, output_dir: str, log: Optional[Callable] = None) -> str:
    """Stok videoları doğrudan indirir."""
    import requests
    import time
    if log: log(f"[FINDER] Stok video indiriliyor...")
    try:
        res = requests.get(url, stream=True, timeout=20)
        res.raise_for_status()
        filename = f"stock_{int(time.time())}.mp4"
        out_path = os.path.join(output_dir, filename)
        with open(out_path, "wb") as f:
            for chunk in res.iter_content(chunk_size=8192):
                f.write(chunk)
        if log: log(f"[FINDER] Video indirildi: {filename}", "ok")
        return out_path
    except Exception as e:
        if log: log(f"[FINDER] İndirme hatası: {e}", "err")
        raise
