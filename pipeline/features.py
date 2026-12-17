"""96-D fixed-length landmark features (Astra spec, 2026-12-17).

Contract
--------
Input frames are 300-D Holistic keypoints exactly as our extractors store them:

    pose 33*4 (x, y, z, visibility) | left_hand 21*4 | right_hand 21*4
    hand rows are all-zero with conf 0.0 when that hand was not detected.

Pipeline (shared by live capture and offline replay):

 1. pixel aspect fix: x *= width, y *= height
 2. center on shoulder midpoint; divide by the median valid shoulder span
 3. fill only gaps <= 2 frames; longer gaps stay masked (zeroed after scaling)
 4. resample by time to 32 steps (masks take the nearest sample)
 5. 96-D per step:
       nose, elbows, wrists xy (10)
       each hand: points 1..20 relative to the wrist, divided by the median
                  valid wrist-to-middle-MCP span (2 x 20 x 2 = 80)
       wrist first differences (4)
       hand presence masks (2)

Rejections (ValueError with `.reason`): <20 usable frames, shoulders visible on
<80 % of frames, neither hand usable on >=70 % of frames, degenerate span.
"""
from __future__ import annotations

import numpy as np

STEPS = 32
FEATURE_DIM = 96
N_POSE, N_HAND = 33, 21

# landmark indices (MediaPipe Holistic)
L_SHOULDER, R_SHOULDER = 11, 12
NOSE = 0
L_ELBOW, R_ELBOW = 13, 14
L_WRIST, R_WRIST = 15, 16
HAND_WRIST = 0
HAND_MIDDLE_MCP = 9


class Rejected(ValueError):
    def __init__(self, reason: str):
        super().__init__(reason)
        self.reason = reason


def _fill_gaps(vals: np.ndarray, ok: np.ndarray, max_gap: int = 2):
    """Linear-fill missing runs of length <= max_gap; longer gaps stay invalid (zeroed)."""
    vals = vals.astype(np.float32, copy=True)
    ok = ok.astype(bool, copy=True)
    T = len(ok)
    i = 0
    while i < T:
        if ok[i]:
            i += 1
            continue
        j = i
        while j < T and not ok[j]:
            j += 1
        if j - i <= max_gap and i > 0 and j < T:
            a = (np.arange(i, j) - (i - 1)) / float(j - (i - 1))
            a = a[:, None]
            vals[i:j] = vals[i - 1] * (1 - a) + vals[j] * a
            ok[i:j] = True
        i = j
    vals[~ok] = 0.0
    return vals, ok


def _resample(vals: np.ndarray, ok: np.ndarray, steps: int):
    """Resample rows by time to `steps`; masks follow the nearest sample."""
    T = len(vals)
    t = np.linspace(0, T - 1, steps)
    idx = np.round(t).astype(int)
    mask = ok[idx].copy()
    out = np.zeros((steps, vals.shape[1]), dtype=np.float32)
    vi = np.where(ok)[0]
    if len(vi) == 0:
        return out, mask
    for d in range(vals.shape[1]):
        out[:, d] = np.interp(t, vi, vals[vi, d])
    out[~mask] = 0.0
    return out, mask


def features_from_frames(frames, width: float = 1.0, height: float = 1.0,
                         steps: int = STEPS) -> np.ndarray:
    """(T, 300) keypoints -> (steps, 96) float32. Raises Rejected on bad clips."""
    arr = np.asarray(frames, dtype=np.float32)
    if arr.ndim != 2 or arr.shape[1] != 300:
        raise Rejected("bad_shape")
    T = len(arr)
    if T < 20:
        raise Rejected("too_few_frames")

    pose = arr[:, :132].reshape(T, N_POSE, 4)
    lh = arr[:, 132:216].reshape(T, N_HAND, 4)
    rh = arr[:, 216:300].reshape(T, N_HAND, 4)

    scale_xy = np.array([width, height], dtype=np.float32)
    pxy = pose[..., :2] * scale_xy
    lxy = lh[..., :2] * scale_xy
    rxy = rh[..., :2] * scale_xy
    pvis = pose[..., 3]
    l_valid = lh[..., 3] > 0.5
    r_valid = rh[..., 3] > 0.5

    sh_ok = (pvis[:, L_SHOULDER] > 0.5) & (pvis[:, R_SHOULDER] > 0.5)
    if sh_ok.mean() < 0.8:
        raise Rejected("shoulders_missing")

    # usable-hand rule: neither hand usable on >=70 % of frames -> reject
    any_hand = (l_valid | r_valid) & sh_ok[:, None]
    any_hand = any_hand.any(axis=1)
    if (~any_hand).mean() >= 0.70:
        raise Rejected("no_hands")

    mid = (pxy[:, L_SHOULDER] + pxy[:, R_SHOULDER]) / 2.0
    span = np.linalg.norm(pxy[:, L_SHOULDER] - pxy[:, R_SHOULDER], axis=1)
    span_ok = span[sh_ok]
    scale = float(np.median(span_ok)) if len(span_ok) else 0.0
    if scale < 1e-3:
        raise Rejected("degenerate_span")

    pxy = (pxy - mid[:, None, :]) / scale
    lxy = (lxy - mid[:, None, :]) / scale
    rxy = (rxy - mid[:, None, :]) / scale

    # ---- pose subset: nose, elbows, wrists --------------------------------
    pts = [NOSE, L_ELBOW, R_ELBOW, L_WRIST, R_WRIST]
    torso = np.zeros((T, 10), dtype=np.float32)
    torso_ok = np.zeros((T, 5), dtype=bool)
    for k, p in enumerate(pts):
        ok = (pvis[:, p] > 0.5) & sh_ok
        v, ok2 = _fill_gaps(pxy[:, p], ok)
        torso[:, 2 * k:2 * k + 2] = v
        torso_ok[:, k] = ok2

    # ---- hands: points 1..20 relative to wrist / wrist-MCP span ----------
    def hand_block(xy, valid):
        v = valid & sh_ok[:, None]
        wrist = xy[:, HAND_WRIST]
        spans = np.linalg.norm(xy[:, HAND_MIDDLE_MCP] - wrist, axis=1)[v.any(axis=1)]
        hscale = float(np.median(spans)) if spans.size else 0.0
        if hscale < 1e-6:
            hscale = 1.0
        rel = (xy[:, 1:, :] - wrist[:, None, :]) / hscale
        ok_frame = v.any(axis=1)
        rel2 = np.zeros((T, 40), dtype=np.float32)
        for d in range(40):
            col = rel[:, d // 2, d % 2]
            vv, ok2 = _fill_gaps(col[:, None], ok_frame)
            rel2[:, d] = vv[:, 0]
        return rel2, ok2

    lrel, l_ok = hand_block(lxy, l_valid)
    rrel, r_ok = hand_block(rxy, r_valid)

    # ---- resample ----------------------------------------------------------
    torso_r, torso_mask = _resample(torso, torso_ok.any(axis=1), steps)
    # per-point masks: nearest-sample validity for the 5 torso points
    idx = np.round(np.linspace(0, T - 1, steps)).astype(int)
    torso_pt_mask = torso_ok[idx]                                  # (steps, 5)
    torso_r = torso_r.reshape(steps, 5, 2)
    torso_r[~torso_pt_mask] = 0.0
    torso_r = torso_r.reshape(steps, 10)

    l_y_r, l_mask = _resample(lrel, l_ok, steps)
    r_y_r, r_mask = _resample(rrel, r_ok, steps)

    wrist_r, _ = _resample(
        np.concatenate([torso_r[:, 6:8], torso_r[:, 8:10]], axis=1),
        torso_pt_mask[:, 3] & torso_pt_mask[:, 4], steps)
    wmask = torso_pt_mask[:, 3] & torso_pt_mask[:, 4]

    diffs = np.zeros((steps, 4), dtype=np.float32)
    diffs[1:] = np.diff(wrist_r, axis=0)
    good_pair = np.zeros(steps, dtype=bool)
    good_pair[1:] = wmask[1:] & wmask[:-1]
    diffs[~good_pair] = 0.0

    feat = np.concatenate([
        torso_r.reshape(steps, 10),
        l_y_r,
        r_y_r,
        diffs,
        l_mask.astype(np.float32)[:, None],
        r_mask.astype(np.float32)[:, None],
    ], axis=1).astype(np.float32)

    if feat.shape != (steps, FEATURE_DIM):
        raise Rejected("bad_feature_shape")
    return feat
