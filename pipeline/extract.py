"""Shared live/offline landmark extraction (M2).

One code path for capture and replay:
  RGB frame → MediaPipe HolisticLandmarker → 300-D row (pose33 | lh21 | rh21)
            → pipeline.features.features_from_frames → (32, 96) float32

The 300-D row layout is identical to the offline dataset extractors
(csltr_extract_fast.py / isl40_extract_fast.py), so pose caches can be reused
directly. Params pinned in config/extract.json.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
CFG = ROOT / "config" / "extract.json"

DEFAULTS = {
    "schema": "landmarks.v1",
    "fps": 10,
    "window_s": 3.0,
    "max_frames": 30,
    "steps": 32,
    "feature_dim": 96,
    "source_frame_max_side": 512,
}


def load() -> dict:
    cfg = dict(DEFAULTS)
    if CFG.exists():
        cfg.update(json.loads(CFG.read_text()))
    return cfg


# --------------------------------------------------------------------------
# 300-D rows
# --------------------------------------------------------------------------
def landmarks_to_row(result):
    """HolisticLandmarkerResult -> list[300] or None when the pose is incomplete."""
    pose = result.pose_landmarks or []
    if len(pose) != 33:
        return None
    row = [0.0] * 300
    for i, q in enumerate(pose):
        row[4 * i:4 * i + 3] = (float(q.x), float(q.y), float(q.z))
        row[4 * i + 3] = float(getattr(q, "visibility", 0.0) or 0.0)
    lh = result.left_hand_landmarks or []
    rh = result.right_hand_landmarks or []
    for hand, off in ((lh, 132), (rh, 216)):
        if len(hand) == 21:
            for i, q in enumerate(hand):
                row[off + 4 * i:off + 4 * i + 3] = (float(q.x), float(q.y), float(q.z))
                row[off + 4 * i + 3] = 1.0
    return row


def resize_max_side(frame_bgr, max_side: int = 512):
    """Same resize rule the dataset extractors used (keeps aspect ratio)."""
    import cv2

    h, w = frame_bgr.shape[:2]
    if max(h, w) <= max_side:
        return frame_bgr, w, h
    s = max_side / float(max(h, w))
    return cv2.resize(frame_bgr, (int(w * s), int(h * s))), int(w * s), int(h * s)


class HolisticExtractor:
    """MediaPipe HolisticLandmarker wrapper (IMAGE mode, deterministic per frame)."""

    def __init__(self, model_path: str | None = None, max_side: int | None = None):
        import mediapipe as mp
        from mediapipe.tasks import python as mpp
        from mediapipe.tasks.python import vision

        cfg = load()
        self._mp = mp
        self.max_side = int(max_side or cfg.get("source_frame_max_side", 512))
        if model_path is None:
            model_path = str(ROOT / "models" / "holistic_landmarker.task")
        opts = vision.HolisticLandmarkerOptions(
            base_options=mpp.BaseOptions(model_asset_path=model_path),
            running_mode=vision.RunningMode.IMAGE,
            output_segmentation_mask=False,
        )
        self._lm = vision.HolisticLandmarker.create_from_options(opts)

    def row_from_bgr(self, frame_bgr):
        """BGR frame -> (300-D row or None, (width, height) used)."""
        import cv2

        fr, w, h = resize_max_side(frame_bgr, self.max_side)
        rgb = cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)
        img = self._mp.Image(image_format=self._mp.ImageFormat.SRGB, data=rgb)
        res = self._lm.detect(img)
        return landmarks_to_row(res), (w, h)


def extract_video_rows(video_path: str, extractor: HolisticExtractor | None = None,
                       max_side: int | None = None):
    """Offline replay: mp4 -> (rows (T,300) float32, (w,h), fps); frames without a pose skipped."""
    import cv2

    cap = cv2.VideoCapture(str(video_path))
    fps_meta = cap.get(cv2.CAP_PROP_FPS) or 25.0
    ex = extractor or HolisticExtractor(max_side=max_side)
    rows, wh = [], (1, 1)
    while True:
        ok, fr = cap.read()
        if not ok:
            break
        row, wh = ex.row_from_bgr(fr)
        if row is not None:
            rows.append(row)
    cap.release()
    return np.asarray(rows, dtype=np.float32), wh, float(fps_meta)


# --------------------------------------------------------------------------
# 96-D features (shared entry point: live capture and replay both call this)
# --------------------------------------------------------------------------
def extract_track(rows, width: float = 1.0, height: float = 1.0, steps: int | None = None):
    """(T,300) rows -> (steps,96) float32; raises pipeline.features.Rejected."""
    from pipeline.features import features_from_frames

    cfg = load()
    return features_from_frames(rows, width, height, steps=int(steps or cfg["steps"]))


if __name__ == "__main__":
    out = load()
    print(json.dumps(out, indent=2))
