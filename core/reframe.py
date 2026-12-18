"""
reframe.py — Smart 9:16 vertical crop (face tracking) + Ken Burns zoom effect.
"""
import cv2
import numpy as np
from typing import Optional, Callable

TARGET_W = 1080
TARGET_H = 1920
FACE_CASCADE = None


def _get_cascade():
    global FACE_CASCADE
    if FACE_CASCADE is None:
        FACE_CASCADE = cv2.CascadeClassifier(
            cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
        )
    return FACE_CASCADE


def _detect_face_cx(frame: np.ndarray) -> Optional[int]:
    """Returns the horizontal center of the largest detected face, or None."""
    gray = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY)
    cascade = _get_cascade()
    faces = cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(40, 40))
    if len(faces) == 0:
        return None
    # Largest detected face
    x, y, w, h = max(faces, key=lambda f: f[2] * f[3])
    return x + w // 2


def _crop_frame(frame: np.ndarray, cx: int) -> np.ndarray:
    """Crops the frame to 9:16 around the given horizontal center."""
    h, w = frame.shape[:2]
    crop_w = int(h * TARGET_W / TARGET_H)
    crop_w = min(crop_w, w)

    half = crop_w // 2
    x1 = max(0, cx - half)
    x2 = x1 + crop_w
    if x2 > w:
        x2 = w
        x1 = max(0, w - crop_w)

    cropped = frame[:, x1:x2]
    return cv2.resize(cropped, (TARGET_W, TARGET_H), interpolation=cv2.INTER_LANCZOS4)


def crop_9_16(clip, use_face_tracking: bool = True, log: Optional[Callable] = None):
    """
    Crops a MoviePy clip to vertical 9:16 format.
    Tracks the largest face when use_face_tracking=True; otherwise center-crops.
    """
    if log: log("[REFRAME] Starting 9:16 crop...")

    orig_w, orig_h = clip.size
    crop_w_center = orig_w // 2  # Fallback center

    # Sample frames for face tracking
    face_positions = {}
    if use_face_tracking:
        sample_times = np.linspace(0, clip.duration - 0.1, min(20, max(1, int(clip.duration * 2))))
        for t in sample_times:
            frame = clip.get_frame(t)
            cx = _detect_face_cx(frame)
            face_positions[t] = cx if cx is not None else crop_w_center

    def _process_frame(get_frame, t):
        frame = get_frame(t)
        if use_face_tracking and face_positions:
            # Nearest sampled timestamp
            closest_t = min(face_positions.keys(), key=lambda k: abs(k - t))
            cx = face_positions[closest_t]
        else:
            cx = frame.shape[1] // 2
        return _crop_frame(frame, cx)

    result = clip.fl(_process_frame, apply_to=["mask"])
    result = result.set_duration(clip.duration)
    if log: log("[REFRAME] Crop completed.")
    return result


def apply_ken_burns(clip, scale_end: float = 1.12, log: Optional[Callable] = None):
    """
    Applies a subtle slow zoom-in effect (Ken Burns).
    scale_end: Target zoom scale at the end of the clip (1.0 = no zoom).
    """
    if log: log("[ZOOM] Applying Ken Burns effect...")
    dur = clip.duration
    w, h = clip.size

    def _zoom_frame(get_frame, t):
        frame = get_frame(t)
        scale = 1.0 + (scale_end - 1.0) * (t / dur)
        new_w = int(w * scale)
        new_h = int(h * scale)
        resized = cv2.resize(frame, (new_w, new_h), interpolation=cv2.INTER_LINEAR)
        # Keep center crop
        x1 = (new_w - w) // 2
        y1 = (new_h - h) // 2
        return resized[y1:y1 + h, x1:x1 + w]

    result = clip.fl(_zoom_frame)
    if log: log("[ZOOM] Completed.")
    return result


def sharpen(clip, strength: float = 1.5, log: Optional[Callable] = None):
    """Applies an unsharp-style convolution sharpening filter."""
    if log: log("[SHARPEN] Applying sharpening filter...")
    kernel = np.array([
        [0, -1, 0],
        [-1, 4 + (1 / strength), -1],
        [0, -1, 0],
    ], dtype=np.float32) * strength

    def _sharpen_frame(frame):
        return np.clip(cv2.filter2D(frame, -1, kernel), 0, 255).astype(np.uint8)

    return clip.fl_image(_sharpen_frame)
