"""Shared pure decision path for build, evaluation and HTTP.

Resolve opaque take_id -> local NPZ via manifest -> validate -> hands-v1
features -> centroid dot products -> decision.

No expected-label lookup during scoring. Returns decision fields
(status, label_id, score, reason). source_gloss is NOT included; the server
adds it after the decision (R2).
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DEMO_DIR = ROOT / "data" / "demo"

# import hands_v1
try:
    from pipeline.hands_v1 import extract_xyz_features, Rejected
except Exception:
    try:
        sys.path.insert(0, str(ROOT))
        from pipeline.hands_v1 import extract_xyz_features, Rejected  # type: ignore
    except Exception:
        try:
            sys.path.insert(0, str(ROOT / "pipeline"))
            from hands_v1 import extract_xyz_features, Rejected  # type: ignore
        except Exception:
            extract_xyz_features = None  # type: ignore
            class Rejected(Exception):  # type: ignore
                def __init__(self, reason, meta=None):
                    super().__init__(reason)
                    self.reason = reason
                    self.meta = meta or {}


def _demo_dir(demo_dir=None, root=None):
    if demo_dir is not None:
        return Path(demo_dir)
    if root is not None:
        return Path(root) / "data" / "demo"
    return DEMO_DIR


def _take_id(e: dict) -> str:
    return str(e.get("take_id") or e.get("id") or e.get("take") or "")


def load_manifest(demo_dir=None, root=None):
    dd = _demo_dir(demo_dir, root)
    path = dd / "manifest.json"
    if not path.is_file():
        return None, None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return None, None
    entries = None
    if isinstance(data, list):
        entries = data
    elif isinstance(data, dict):
        for key in ("entries", "takes", "items", "records", "tracks", "data"):
            v = data.get(key)
            if isinstance(v, list):
                entries = v
                break
        if entries is None:
            vals = [v for v in data.values() if isinstance(v, dict)]
            if vals and len(vals) == len(data):
                entries = vals
    return data, entries


def find_entry(take_id, manifest_entries=None, demo_dir=None, root=None):
    if manifest_entries is None:
        _, manifest_entries = load_manifest(demo_dir, root)
    if not manifest_entries:
        return None
    for e in manifest_entries:
        if isinstance(e, dict) and _take_id(e) == str(take_id):
            return e
    return None


def resolve_npz_path(take_id, entry=None, demo_dir=None, root=None):
    dd = _demo_dir(demo_dir, root)
    if entry:
        for key in ("file", "path", "npz", "track", "track_path", "array_file",
                    "filename", "npz_path", "npz_file"):
            v = entry.get(key)
            if isinstance(v, str) and v:
                cand = Path(v)
                if not cand.is_absolute():
                    cand = dd / v
                if cand.is_file():
                    try:
                        if not str(cand.resolve()).startswith(str(dd.resolve()) + os.sep):
                            continue
                    except Exception:
                        continue
                    return cand
    cand = dd / "tracks" / f"{take_id}.npz"
    if cand.is_file():
        return cand
    cand = dd / "tracks" / f"{take_id}.NPZ"
    if cand.is_file():
        return cand
    return None


def load_model(model_path=None, demo_dir=None, root=None):
    if model_path is not None:
        candidates = [Path(model_path)]
    else:
        dd = _demo_dir(demo_dir, root)
        candidates = [
            dd / "model.npz",
            dd / "models" / "model.npz",
            dd / "replay_model.npz",
            ROOT / "models" / "model.npz",
            ROOT / "models" / "demo_model.npz",
        ]
    for p in candidates:
        p = Path(p)
        if not p.is_file():
            continue
        try:
            with np.load(p, allow_pickle=False) as z:
                labels = None
                if "labels" in z.files:
                    raw = z["labels"]
                    try:
                        labels = [str(x) for x in list(raw.tolist() if hasattr(raw, "tolist") else raw)]
                    except Exception:
                        try:
                            labels = [str(x) for x in list(raw)]
                        except Exception:
                            labels = None
                centroids = None
                if "centroids" in z.files:
                    centroids = np.asarray(z["centroids"], dtype=float)
                a = None
                b = None
                if "a" in z.files:
                    a = float(np.asarray(z["a"]).reshape(-1)[0])
                if "b" in z.files:
                    b = float(np.asarray(z["b"]).reshape(-1)[0])
                build_id = None
                if "build_id" in z.files:
                    try:
                        v = z["build_id"]
                        if isinstance(v, np.ndarray):
                            v = v.item() if v.size == 1 else v.tolist()
                        build_id = str(v)
                    except Exception:
                        build_id = None
                if labels is None or centroids is None or a is None or b is None:
                    continue
                if centroids.ndim != 2 or centroids.shape[0] != len(labels):
                    continue
                return {
                    "path": p,
                    "labels": labels,
                    "centroids": centroids,
                    "a": a,
                    "b": b,
                    "build_id": build_id,
                }
        except Exception:
            continue
    return None


def decide_from_features(feat, labels, centroids, a, b):
    """Centroid decision. Returns (status, label_id, score, reason).

    accept iff best similarity s >= a and margin m >= b and m > 0.
    """
    f = np.asarray(feat, dtype=float).reshape(-1)
    labels = [str(x) for x in (labels if labels is not None else [])]
    C = np.asarray(centroids, dtype=float)
    if C.ndim == 1:
        C = C.reshape(1, -1)
    a = float(a)
    b = float(b)

    if C.shape[0] == 0 or C.shape[1] != f.shape[0]:
        # cannot score -> unsure (treat as low confidence)
        return "unsure", None, 0.0, "low_confidence"

    # normalize centroids rows (safety)
    norms = np.linalg.norm(C, axis=1)
    Cn = np.zeros_like(C)
    for i in range(C.shape[0]):
        if norms[i] > 0:
            Cn[i] = C[i] / norms[i]
        else:
            Cn[i] = C[i]

    sims = Cn @ f
    order = np.argsort(sims)[::-1]
    s = float(sims[order[0]])
    if sims.shape[0] >= 2:
        m = float(sims[order[0]] - sims[order[1]])
    else:
        m = 0.0
    label_id = labels[order[0]] if (labels and order[0] < len(labels)) else None

    if s >= a and m >= b and m > 0:
        return "candidate", label_id, m, "ok"
    return "unsure", None, m, "low_confidence"


def replay_take(take_id, demo_dir=None, root=None, model_path=None,
                manifest=None, manifest_data=None, manifest_entries=None,
                model=None):
    """Resolve take_id -> NPZ -> validate -> features -> centroid decision.

    Returns dict with keys status, label_id, score, reason (no source_gloss).
    """
    take_id = str(take_id).strip() if take_id is not None else ""
    dd = _demo_dir(demo_dir, root)

    # manifest
    if manifest_data is None or manifest_entries is None:
        if manifest is not None:
            # allow passing a manifest object/path
            try:
                if isinstance(manifest, (str, Path)):
                    p = Path(manifest)
                    if p.is_file():
                        manifest_data = json.loads(p.read_text(encoding="utf-8"))
                    else:
                        manifest_data = None
                elif isinstance(manifest, dict):
                    manifest_data = manifest
                else:
                    manifest_data = None
            except Exception:
                manifest_data = None
        if manifest_data is None or manifest_entries is None:
            md, me = load_manifest(dd, root)
            if manifest_data is None:
                manifest_data = md
            if manifest_entries is None:
                manifest_entries = me

    entry = None
    if manifest_entries:
        entry = find_entry(take_id, manifest_entries)

    # fault-no-hands synthetic all-zero take
    if take_id == "fault-no-hands":
        xyz = np.zeros((32, 2, 21, 3), dtype=np.float32)
    else:
        npz_path = resolve_npz_path(take_id, entry, dd, root)
        if npz_path is None:
            return {"status": "error", "label_id": None, "score": None,
                    "reason": "device_error"}
        try:
            with np.load(npz_path, allow_pickle=False) as z:
                if "xyz" not in z.files:
                    raise ValueError("missing xyz")
                xyz = np.asarray(z["xyz"])
        except Exception:
            return {"status": "error", "label_id": None, "score": None,
                    "reason": "device_error"}

    # features
    try:
        feat, _meta = extract_xyz_features(xyz)
    except Exception as e:
        reason = getattr(e, "reason", None)
        if reason is None:
            reason = str(e) if str(e) else "device_error"
        # map unknown to device_error? keep named gates
        if reason not in ("short_capture", "no_hands", "bad_shape",
                          "nonfinite", "zero_norm"):
            reason = "device_error"
        # bad_shape/nonfinite/zero_norm are validation errors -> device_error at HTTP
        if reason in ("bad_shape", "nonfinite", "zero_norm"):
            reason = "device_error"
        score = None
        label_id = None
        status = "unsure" if reason in ("short_capture", "no_hands") else "error"
        if status == "error":
            return {"status": "error", "label_id": None, "score": None,
                    "reason": "device_error"}
        return {"status": "unsure", "label_id": None, "score": None,
                "reason": reason}

    # model
    if model is None:
        model = load_model(model_path, dd, root)
    if not isinstance(model, dict):
        return {"status": "error", "label_id": None, "score": None,
                "reason": "device_error"}
    labels = model.get("labels")
    centroids = model.get("centroids")
    a = model.get("a")
    b = model.get("b")
    if labels is None or centroids is None or a is None or b is None:
        return {"status": "error", "label_id": None, "score": None,
                "reason": "device_error"}
    if len(labels) < 2:
        return {"status": "error", "label_id": None, "score": None,
                "reason": "device_error"}
    centroids = np.asarray(centroids, dtype=float)
    if centroids.ndim != 2 or centroids.shape[0] != len(labels) or centroids.shape[1] != np.asarray(feat).reshape(-1).shape[0]:
        return {"status": "error", "label_id": None, "score": None,
                "reason": "device_error"}

    status, label_id, score, reason = decide_from_features(feat, labels, centroids, a, b)
    return {"status": status, "label_id": label_id, "score": score,
            "reason": reason}

# Convenience aliases for callers (e.g. app.server._run_replay) that probe for
# common entrypoint names. All point at replay_take.
replay = replay_take
decide = replay_take
run = replay_take
predict = replay_take
score = replay_take
sign = replay_take
handle = replay_take
handle_take = replay_take
evaluate = replay_take
