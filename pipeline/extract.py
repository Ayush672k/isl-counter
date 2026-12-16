"""Landmark extraction contract (M2) — shape only until MediaPipe is installed.

Live and offline paths MUST share the same extractor: one function that turned frames
into the array the model was trained on. Params pinned in config/extract.json.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CFG = ROOT / "config" / "extract.json"

DEFAULTS = {
    "schema": "landmarks.v1",
    "fps": 15,
    "window_s": 3.0,
    "max_frames": 45,
    "upper_body": True,
    "landmark_sets": ["pose:0-10", "left_hand:21", "right_hand:21"],
    "feature_dim": 32,
    "missing_value": 0.0,
    "has_presence_mask": True,
    "normalize": "torso_scale_origin_shoulders",
    "python": "mediapipe pose + hand landmarkers (task or solutions API), pinned version in requirements.txt",
    "note": "Toy numbers here are placeholders; freeze real feature_dim and frame count on Day 8 before training.",
}


def load():
    if CFG.exists():
        return json.loads(CFG.read_text())
    return dict(DEFAULTS)


def extract_track(frames):  # pragma: no cover - depends on mediapipe
    """frames: iterable of RGB np.uint8 images → np.float32 (T, feature_dim)."""
    raise NotImplementedError("M2: implement with mediapipe; keep output shape from config/extract.json")


if __name__ == "__main__":
    import sys

    out = load()
    print(json.dumps(out, indent=2))
    print("frames:", out["max_frames"], "feature_dim:", out["feature_dim"], "file:", sys.argv[0])
