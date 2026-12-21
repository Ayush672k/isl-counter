"""hands-v1 features for the ISL counter demo (4224-D = 32 x 132).

Pure NumPy implementation. Does NOT use pipeline.features (which expects
300-D body+hands and raises bad_shape on hand-only arrays).

Contract (DESIGN.md 128-136 + ruling R1):
  Input:  xyz array of shape (T, 2, 21, 3).
  - Validate: finite, correct shape; otherwise reject.
  - Slot valid iff nonzero and wrist-middle-MCP (points 0,9) XYZ span > 1e-6.
  - T < 20 -> short_capture.
  - >=70% frames with neither slot valid -> no_hands.
  - Crop to hand-active span (first..last frame with any valid hand), then
    resample the entire cropped clip at 32 rounded linspace indices.
  - Per slot: 21 wrist-relative XYZ vectors / median valid palm span;
    wrist XY displacement from first valid wrist / same span; presence bit.
    Missing slot -> all zeros.
  - Concatenate to 32x132, flatten, L2-normalize; zero norm refuses.
"""

from __future__ import annotations

import numpy as np

STEPS = 32
FEATURE_DIM = 132  # per frame
TOTAL_DIM = STEPS * FEATURE_DIM  # 4224
MIN_FRAMES = 20
MAX_NEITHER_FRACTION = 0.70
MIN_SPAN = 1e-6


class Rejected(ValueError):
    """Raised when a clip cannot be turned into hands-v1 features."""

    def __init__(self, reason: str, meta: dict | None = None):
        super().__init__(reason)
        self.reason = reason
        self.meta = dict(meta) if meta else {}


def _slot_valid(slot: np.ndarray) -> bool:
    arr = np.asarray(slot)
    if arr.shape != (21, 3):
        return False
    if not np.all(np.isfinite(arr)):
        return False
    if not np.any(arr):
        return False
    span = float(np.linalg.norm(arr[9] - arr[0]))
    return span > MIN_SPAN


def extract_xyz_features(xyz):
    """Validate + featurize a (T,2,21,3) array.

    Returns (feat, meta) where feat is a 1-D float32 array of length 4224
    (L2-normalized) and meta carries crop span, presence counts, etc.

    Raises Rejected(reason, meta) on validation/gate/normalization failure.
    """
    arr = np.asarray(xyz)
    # shape first
    if arr.ndim != 4 or arr.shape[1:] != (2, 21, 3):
        raise Rejected("bad_shape", {"shape": tuple(getattr(arr, "shape", ()))})
    if not np.all(np.isfinite(arr)):
        raise Rejected("nonfinite", {"shape": tuple(arr.shape)})
    T = int(arr.shape[0])
    if T < MIN_FRAMES:
        raise Rejected("short_capture", {"T": T})

    # slot validity
    slot_valid = np.zeros((T, 2), dtype=bool)
    for t in range(T):
        for s in range(2):
            slot_valid[t, s] = _slot_valid(arr[t, s])

    neither = ~slot_valid.any(axis=1)
    neither_frac = float(neither.mean()) if T > 0 else 1.0
    if neither_frac >= MAX_NEITHER_FRACTION:
        raise Rejected(
            "no_hands",
            {
                "T": T,
                "neither_fraction": neither_frac,
                "slot0_valid_frames": int(slot_valid[:, 0].sum()),
                "slot1_valid_frames": int(slot_valid[:, 1].sum()),
            },
        )

    # crop to hand-active span (first..last frame with any valid hand)
    any_hand = slot_valid.any(axis=1)
    first = int(np.argmax(any_hand))
    last = int(len(any_hand) - 1 - np.argmax(any_hand[::-1]))
    if last < first:
        # shouldn't happen after no_hands gate, but guard
        raise Rejected("no_hands", {"T": T, "neither_fraction": neither_frac})

    crop_xyz = np.asarray(arr[first : last + 1])
    crop_valid = slot_valid[first : last + 1]
    Tc = int(crop_xyz.shape[0])

    # resample indices (rounded linspace) over cropped clip
    if Tc <= 1:
        idx = np.zeros(STEPS, dtype=int)
    else:
        tlin = np.linspace(0, Tc - 1, STEPS)
        idx = np.round(tlin).astype(int)
    idx = np.clip(idx, 0, Tc - 1)

    # per-slot normalization stats over valid frames of the cropped clip
    median_span = [0.0, 0.0]
    first_valid_wrist_xy = [None, None]
    for s in range(2):
        valid_frames = np.where(crop_valid[:, s])[0]
        if valid_frames.size > 0:
            spans = np.array(
                [float(np.linalg.norm(crop_xyz[f, s, 9] - crop_xyz[f, s, 0])) for f in valid_frames],
                dtype=float,
            )
            med = float(np.median(spans))
            if not np.isfinite(med) or med <= 0:
                med = 1.0
            median_span[s] = med
            first_valid_wrist_xy[s] = np.asarray(crop_xyz[valid_frames[0], s, 0, :2], dtype=float).copy()

    slot_presence_counts = [0, 0]
    feat32 = np.zeros((STEPS, FEATURE_DIM), dtype=np.float64)

    for i, fi in enumerate(idx):
        for s in range(2):
            base = s * 66
            present = bool(crop_valid[fi, s])
            if not present:
                # presence bit stays 0; vectors/displacement stay 0
                feat32[i, base + 65] = 0.0
                continue
            slot_presence_counts[s] += 1
            span = median_span[s]
            if not np.isfinite(span) or span <= 0:
                span = 1.0
            wrist = np.asarray(crop_xyz[fi, s, 0], dtype=float)  # (3,)
            rel = (np.asarray(crop_xyz[fi, s], dtype=float) - wrist[None, :]) / span  # (21,3)
            feat32[i, base : base + 63] = rel.reshape(-1)
            if first_valid_wrist_xy[s] is not None:
                disp = (wrist[:2] - first_valid_wrist_xy[s]) / span
            else:
                disp = np.zeros(2, dtype=float)
            feat32[i, base + 63 : base + 65] = disp
            feat32[i, base + 65] = 1.0

    flat = feat32.reshape(-1)
    if not np.all(np.isfinite(flat)):
        raise Rejected("nonfinite", {"shape": (STEPS, FEATURE_DIM)})
    norm = float(np.linalg.norm(flat))
    meta = {
        "shape": (STEPS, FEATURE_DIM),
        "T": T,
        "crop_span": [int(first), int(last)],
        "T_cropped": Tc,
        "resample_indices": [int(x) for x in idx],
        "slot_valid_frames": [int(crop_valid[:, 0].sum()), int(crop_valid[:, 1].sum())],
        "slot_presence_counts": [int(slot_presence_counts[0]), int(slot_presence_counts[1])],
        "neither_fraction": neither_frac,
        "norm_before": norm,
    }
    if norm == 0.0:
        raise Rejected("zero_norm", meta)
    flat_n = (flat / norm).astype(np.float32)
    meta["norm_after"] = float(np.linalg.norm(flat_n))
    return flat_n, meta