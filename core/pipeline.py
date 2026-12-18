"""
pipeline.py — Main video production orchestrator.
Each step is delegated to an independent module under core/.
"""
import shutil
import tempfile
from pathlib import Path
from typing import Optional, Callable

from core.voice import generate as tts_generate
from core.transcriber import transcribe, extract_audio
from core.subtitler import segments_to_ass, burn_subtitles
from core.reframe import crop_9_16, apply_ken_burns, sharpen


def run(
    video_path: str,
    voice_text: str,
    output_path: str,
    voice: str = "en-US-JennyNeural",
    bgm_path: Optional[str] = None,
    use_face_crop: bool = True,
    use_zoom: bool = True,
    use_subtitles: bool = True,
    use_sharpen: bool = True,
    whisper_model: str = "tiny",
    log: Optional[Callable] = None,
) -> str:
    """
    Runs the full production pipeline:
    1. Edge-TTS neural voiceover
    2. Smart 9:16 crop (optional face tracking)
    3. Ken Burns zoom
    4. Background music mixing (ducking)
    5. Whisper transcription
    6. Hormozi-style subtitle burn-in
    7. Sharpening + HD export

    Returns: output_path
    """
    from moviepy.editor import VideoFileClip, AudioFileClip, CompositeAudioClip

    tmp = Path(tempfile.mkdtemp())
    video_id = Path(video_path).stem

    def _log(msg, tag=""):
        if log:
            log(msg, tag)

    try:
        # ── 1. Voiceover ─────────────────────────────────────────────────
        _log("[1/6] Generating Edge-TTS voiceover...", "info")
        voice_audio = str(tmp / f"voice_{video_id}.mp3")
        tts_generate(voice_text, voice_audio, voice=voice, log=log)

        # ── 2. Video + Audio Alignment ───────────────────────────────────
        _log("[2/6] Aligning video and audio...", "info")
        with VideoFileClip(video_path) as vc, AudioFileClip(voice_audio) as ac:
            dur = min(vc.duration, ac.duration, 60.0)  # Max 60s Shorts limit
            v_clip = vc.subclip(0, dur)

            # ── 3. Smart 9:16 Crop ───────────────────────────────────────
            _log("[3/6] Smart 9:16 reframing...", "info")
            v_clip = crop_9_16(v_clip, use_face_tracking=use_face_crop, log=log)

            # ── 4. Ken Burns Zoom ────────────────────────────────────────
            if use_zoom:
                v_clip = apply_ken_burns(v_clip, scale_end=1.08, log=log)

            # ── 5. Audio Mixing (Ducking) ────────────────────────────────
            _log("[4/6] Mixing audio...", "info")
            voice_clip = ac.subclip(0, dur)
            if bgm_path and Path(bgm_path).exists():
                with AudioFileClip(bgm_path) as bgm:
                    bgm_loop = bgm.audio_loop(duration=dur) if bgm.duration < dur else bgm.subclip(0, dur)
                    bgm_quiet = bgm_loop.volumex(0.12)
                    mixed = CompositeAudioClip([voice_clip, bgm_quiet])
                    v_clip = v_clip.set_audio(mixed)
            else:
                v_clip = v_clip.set_audio(voice_clip)

            # ── 6. Sharpening ────────────────────────────────────────────
            if use_sharpen:
                v_clip = sharpen(v_clip, log=log)

            # ── Export ───────────────────────────────────────────────────
            raw_out = str(tmp / f"raw_{video_id}.mp4")
            _log("[5/6] Exporting video (HD)...", "info")
            v_clip.write_videofile(
                raw_out,
                fps=30,
                codec="libx264",
                audio_codec="aac",
                bitrate="8000k",
                preset="fast",
                threads=4,
                logger=None,
            )

        # ── 7. Subtitles ─────────────────────────────────────────────────
        final = raw_out
        if use_subtitles:
            _log("[6/6] Building Hormozi-style subtitles...", "info")
            wav_path = str(tmp / "voice_for_stt.wav")
            extract_audio(voice_audio, wav_path, log=log)
            segments = transcribe(wav_path, model_size=whisper_model, log=log)

            if segments:
                ass_path = str(tmp / f"subs_{video_id}.ass")
                segments_to_ass(segments, ass_path, log=log)
                subbed = str(tmp / f"subbed_{video_id}.mp4")
                burn_subtitles(raw_out, ass_path, subbed, log=log)
                final = subbed

        # ── Move final output to destination ─────────────────────────────
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(final, output_path)
        _log(f"Video ready: {Path(output_path).name}", "ok")
        return output_path

    finally:
        # Clean up temporary workspace
        shutil.rmtree(tmp, ignore_errors=True)
