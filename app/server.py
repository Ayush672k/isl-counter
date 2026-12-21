"""Stdlib HTTP server for the ISL counter demo.

Run: python3 -m app.server [--host 127.0.0.1] [--port 8765]
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import re
import stat
import subprocess
import sys
import time
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
APP_DIR = ROOT / "app"
UI_DIR = APP_DIR / "ui"
CLIPS_DIR = APP_DIR / "assets" / "clips"
DEMO_DIR = ROOT / "data" / "demo"
MANIFEST_JSON = DEMO_DIR / "manifest.json"
RESULTS_JSON = DEMO_DIR / "results.json"
DEV_PREDS_CSV = DEMO_DIR / "dev_preds.csv"

# Build identity: B6 hashes the manifest bytes + these settings + code files.
# The manifest itself does not embed its own hash, so the server recomputes it
# to verify the bundle before enabling replay (matching results.json/model.npz).
BUILD_SETTINGS = {
    "feature": "hands-v1",
    "steps": 32,
    "feature_dim": 4224,
    "min_frames": 20,
    "max_neither_fraction": 0.70,
    "min_span": 1e-6,
    "centroid": "l2-normalized mean of valid training vectors",
    "min_users_per_class": 2,
    "min_classes": 2,
    "decision": "dot; accept iff s>=a and m>=b and m>0",
    "grid_a": [0, 0.25, 0.5, 0.75, 1],
    "grid_b": [0, 0.025, 0.05, 0.1, 0.2, 2.1],
    "threshold_selection": "dev only; maximize known macro-F1 subject to zero UNKNOWN accepts; tie-break correct, b, a",
    "splits": {"train": "001-009", "dev": "010-012", "comparison": "013-015"},
    "unknown_label": "UNKNOWN",
}
BUILD_CODE_FILES = ("pipeline/hands_v1.py", "app/replay.py", "pipeline/metrics.py", "scripts/build_demo.py")

MAX_BODY = 4096

# try numpy
try:
    import numpy as np  # type: ignore
except Exception:
    np = None

# speech_path import (best effort)
speech_path = None
try:
    from . import speech_path as speech_path  # type: ignore
except Exception:
    try:
        sys.path.insert(0, str(ROOT))
        import speech_path as speech_path  # type: ignore
    except Exception:
        try:
            sys.path.insert(0, str(APP_DIR))
            import speech_path as speech_path  # type: ignore
        except Exception:
            speech_path = None

# replay import (best effort, B5 not yet present)
_replay_mod = None
_replay_loaded = False


def _load_replay_module():
    global _replay_mod, _replay_loaded
    if _replay_loaded:
        return _replay_mod
    _replay_loaded = True
    try:
        from . import replay as m  # type: ignore
        _replay_mod = m
        return m
    except Exception:
        pass
    try:
        sys.path.insert(0, str(ROOT))
        import app.replay as m  # type: ignore
        _replay_mod = m
        return m
    except Exception:
        pass
    try:
        sys.path.insert(0, str(APP_DIR))
        import replay as m  # type: ignore
        _replay_mod = m
        return m
    except Exception:
        _replay_mod = None
        return None


def safe_clip_id(clip_id) -> bool:
    if speech_path is not None and hasattr(speech_path, "safe_clip_id"):
        try:
            return bool(speech_path.safe_clip_id(clip_id))
        except Exception:
            pass
    if not isinstance(clip_id, str) or not clip_id:
        return False
    if clip_id != clip_id.strip():
        return False
    if "/" in clip_id or "\\" in clip_id or ".." in clip_id:
        return False
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", clip_id):
        return False
    return True


def _intents() -> list[dict]:
    p = ROOT / "config" / "intents.json"
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return []
    if isinstance(data, dict):
        return list(data.get("intents") or [])
    if isinstance(data, list):
        return data
    return []


def _load_manifest():
    if not MANIFEST_JSON.is_file():
        return None, None
    try:
        data = json.loads(MANIFEST_JSON.read_text(encoding="utf-8"))
    except Exception:
        return None, None
    entries = None
    if isinstance(data, list):
        entries = data
    elif isinstance(data, dict):
        for key in ("takes", "entries", "items", "records", "tracks", "data"):
            v = data.get(key)
            if isinstance(v, list):
                entries = v
                break
        if entries is None:
            # maybe dict of id->entry
            vals = [v for v in data.values() if isinstance(v, dict)]
            if vals and len(vals) == len(data):
                entries = vals
    return data, entries


def _model_candidates() -> list[Path]:
    return [
        DEMO_DIR / "model.npz",
        DEMO_DIR / "models" / "model.npz",
        DEMO_DIR / "replay_model.npz",
        ROOT / "models" / "model.npz",
        ROOT / "models" / "demo_model.npz",
    ]


def _load_model():
    if np is None:
        return None
    for p in _model_candidates():
        if not p.is_file():
            continue
        try:
            with np.load(p, allow_pickle=False) as z:
                labels = []
                if "labels" in z.files:
                    try:
                        labels = [str(x) for x in list(z["labels"].tolist() if hasattr(z["labels"], "tolist") else z["labels"])]
                    except Exception:
                        try:
                            labels = [str(x) for x in list(z["labels"])]
                        except Exception:
                            labels = []
                build_id = None
                if "build_id" in z.files:
                    try:
                        v = z["build_id"]
                        if isinstance(v, np.ndarray):
                            v = v.item() if v.size == 1 else v.tolist()
                        build_id = str(v)
                    except Exception:
                        build_id = None
                return {"path": p, "labels": labels, "build_id": build_id}
        except Exception:
            continue
    return None


def _load_results():
    if not RESULTS_JSON.is_file():
        return None
    try:
        return json.loads(RESULTS_JSON.read_text(encoding="utf-8"))
    except Exception:
        return None


def _git_head():
    try:
        return subprocess.check_output(
            ["git", "-C", str(ROOT), "rev-parse", "HEAD"], text=True
        ).strip()
    except Exception:
        return "unknown"


_manifest_bid_cache = None


def _manifest_build_id(manifest_data):
    """Manifest build identity: explicit field, else recompute per B6 hashing."""
    if isinstance(manifest_data, dict):
        bid = manifest_data.get("build_id")
        if isinstance(bid, str) and bid:
            return bid
    global _manifest_bid_cache
    if _manifest_bid_cache is not None:
        return _manifest_bid_cache
    if not MANIFEST_JSON.is_file():
        return None
    try:
        h = hashlib.sha256()
        h.update(MANIFEST_JSON.read_bytes())
        settings = dict(BUILD_SETTINGS)
        settings["code_git_head"] = _git_head()
        h.update(json.dumps(settings, sort_keys=True).encode())
        for rel in BUILD_CODE_FILES:
            p = ROOT / rel
            if p.is_file():
                h.update(p.read_bytes())
        _manifest_bid_cache = h.hexdigest()
        return _manifest_bid_cache
    except Exception:
        return None


def _build_id_manifest(manifest_data):
    return _manifest_build_id(manifest_data)


def _build_id_results(results):
    if isinstance(results, dict):
        return results.get("build_id")
    return None


def _replay_available() -> bool:
    return _load_replay_module() is not None


def _is_dev_entry(e: dict) -> bool:
    if not isinstance(e, dict):
        return False
    tid = str(e.get("take_id") or e.get("id") or e.get("take") or "")
    if tid == "fault-no-hands":
        return True
    split = str(e.get("split") or e.get("partition") or "").lower()
    if split in ("dev", "validation", "val", "dev_set"):
        return True
    kind = str(e.get("kind") or "").lower()
    if kind in ("dev", "fault"):
        return True
    return False


def _is_fault_entry(e: dict) -> bool:
    if not isinstance(e, dict):
        return False
    tid = str(e.get("take_id") or e.get("id") or e.get("take") or "")
    if tid == "fault-no-hands":
        return True
    kind = str(e.get("kind") or "").lower()
    if kind == "fault":
        return True
    return False


def _take_id(e: dict) -> str:
    return str(e.get("take_id") or e.get("id") or e.get("take") or "")


def _pick_example_id(manifest_entries, takes):
    """Design: first correct accepted known dev take (prefer HELP); else first dev take."""
    dev_entries = [
        e for e in (manifest_entries or [])
        if isinstance(e, dict) and _is_dev_entry(e) and not _is_fault_entry(e)
    ]
    dev_ids = {_take_id(e) for e in dev_entries}
    rows = []
    try:
        with DEV_PREDS_CSV.open(newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
    except Exception:
        rows = []
    first_correct = None
    first_help = None
    if rows and dev_entries and len(rows) >= len(dev_entries):
        for e, r in zip(dev_entries, rows):
            tid = _take_id(e)
            if tid not in dev_ids:
                continue
            lab = r.get("label_id")
            if r.get("pred_status") == "candidate" and lab not in (None, "", "UNKNOWN") and r.get("pred_label") == lab:
                if first_correct is None:
                    first_correct = tid
                if lab == "HELP" and first_help is None:
                    first_help = tid
    if first_help:
        return first_help
    if first_correct:
        return first_correct
    for t in takes or []:
        if t.get("kind") == "dev":
            return t["take_id"]
    if dev_entries:
        return _take_id(dev_entries[0])
    return takes[0]["take_id"] if takes else None


def _ready() -> bool:
    manifest_data, manifest_entries = _load_manifest()
    model = _load_model()
    results = _load_results()
    if manifest_data is None or manifest_entries is None:
        return False
    if model is None or results is None:
        return False
    if not _replay_available():
        return False
    mid = _build_id_manifest(manifest_data)
    rid = _build_id_results(results)
    moid = model.get("build_id")
    if not mid or not rid or not moid:
        return False
    if not (mid == rid == moid):
        return False
    return True


def _take_entry(take_id: str):
    manifest_data, entries = _load_manifest()
    if entries:
        for e in entries:
            if isinstance(e, dict) and _take_id(e) == take_id:
                return e, manifest_data
    return None, manifest_data


def _npz_path_for(take_id: str, entry: dict | None):
    # try entry fields
    if entry:
        for key in ("file", "path", "npz", "track", "track_path", "array_file", "filename", "npz_path"):
            v = entry.get(key)
            if isinstance(v, str) and v:
                # resolve relative to DEMO_DIR
                cand = Path(v)
                if not cand.is_absolute():
                    cand = DEMO_DIR / v
                if cand.is_file():
                    try:
                        if not str(cand.resolve()).startswith(str(DEMO_DIR.resolve()) + os.sep):
                            continue
                    except Exception:
                        continue
                    return cand
    # fallback
    cand = DEMO_DIR / "tracks" / f"{take_id}.npz"
    if cand.is_file():
        return cand
    cand = DEMO_DIR / "tracks" / f"{take_id}.NPZ"
    if cand.is_file():
        return cand
    return None


def _slot_present(slot) -> bool:
    try:
        a = np.asarray(slot, dtype=float)
    except Exception:
        return False
    if a.shape != (21, 3):
        return False
    if not np.all(np.isfinite(a)):
        return False
    if not np.any(a):
        return False
    span = float(np.linalg.norm(a[9] - a[0]))
    if span <= 1e-6:
        return False
    return True


def _npz_to_frames(path: Path):
    if np is None:
        raise ValueError("numpy unavailable")
    with np.load(path, allow_pickle=False) as z:
        if "xyz" not in z.files:
            raise ValueError("missing xyz")
        arr = np.asarray(z["xyz"])
    if arr.ndim != 4 or arr.shape[1:] != (2, 21, 3):
        raise ValueError("bad shape")
    T = arr.shape[0]
    if T == 0:
        raise ValueError("empty")
    idx = np.round(np.linspace(0, T - 1, 32)).astype(int)
    # collect bbox
    pts = []
    for i in idx:
        for s in range(2):
            slot = arr[i, s]
            if _slot_present(slot):
                pts.append(np.asarray(slot, dtype=float)[:, :2])
    if pts:
        allxy = np.concatenate(pts, axis=0)
        xmin = float(allxy[:, 0].min())
        ymin = float(allxy[:, 1].min())
        xmax = float(allxy[:, 0].max())
        ymax = float(allxy[:, 1].max())
        scale = max(xmax - xmin, ymax - ymin, 1e-9)
    else:
        xmin = 0.0
        ymin = 0.0
        scale = 1.0
    frames = []
    for i in idx:
        frame = []
        for s in range(2):
            slot = arr[i, s]
            if not _slot_present(slot):
                frame.append(None)
            else:
                a = np.asarray(slot, dtype=float)
                norm = [[(float(a[k, 0]) - xmin) / scale, (float(a[k, 1]) - ymin) / scale] for k in range(21)]
                frame.append(norm)
        frames.append(frame)
    return frames


def _run_replay(take_id: str) -> dict | None:
    m = _load_replay_module()
    if m is None:
        raise RuntimeError("replay unavailable")
    fn = None
    for name in ("decide", "replay", "run", "predict", "score", "sign", "handle", "handle_take", "evaluate"):
        cand = getattr(m, name, None)
        if callable(cand):
            fn = cand
            break
    if fn is None:
        for attr in ("Replay", "Model", "Engine", "Runner"):
            cls = getattr(m, attr, None)
            if isinstance(cls, type):
                try:
                    inst = cls()
                except Exception:
                    continue
                for meth in ("decide", "replay", "run", "predict", "score", "sign", "handle"):
                    cand = getattr(inst, meth, None)
                    if callable(cand):
                        fn = cand
                        break
                if fn:
                    break
    if fn is None:
        raise RuntimeError("no replay entrypoint")
    try:
        res = fn(take_id)
    except TypeError:
        res = fn(take_id=take_id)
    if not isinstance(res, dict):
        # try attribute access
        if hasattr(res, "__dict__"):
            res = dict(res.__dict__)
        else:
            raise RuntimeError("bad replay result")
    status = str(res.get("status", "unsure"))
    if status not in ("candidate", "unsure", "error"):
        status = "unsure"
    label_id = res.get("label_id", res.get("label", res.get("intent_id")))
    if label_id is not None:
        label_id = str(label_id)
    score = res.get("score", res.get("margin", res.get("similarity")))
    reason = str(res.get("reason", "ok" if status == "candidate" else "unsure"))
    source_gloss = res.get("source_gloss", res.get("gloss", res.get("source")))
    # enforce score null rules
    if reason in ("no_hands", "short_capture") or status == "error" or reason == "device_error":
        score = None
    if status == "error":
        reason = "device_error"
        label_id = None
        score = None
    # enrich source_gloss from manifest if missing
    if source_gloss is None:
        entry, _ = _take_entry(take_id)
        if entry and isinstance(entry, dict):
            source_gloss = entry.get("source_gloss", entry.get("gloss", entry.get("source")))
    return {
        "status": status,
        "label_id": label_id,
        "score": score,
        "reason": reason,
        "source_gloss": source_gloss,
    }


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def _start(self):
        return time.monotonic()

    def log_message(self, *args, **kwargs):
        return

    def _send(self, status, body_bytes, content_type, extra_headers=None, is_head=False):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        if not extra_headers or "Cache-Control" not in extra_headers:
            self.send_header("Cache-Control", "no-store")
        if extra_headers:
            for k, v in extra_headers.items():
                self.send_header(k, v)
        self.send_header("Content-Length", str(len(body_bytes)))
        self.end_headers()
        if not is_head:
            self.wfile.write(body_bytes)

    def _json(self, status, obj):
        data = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self._send(status, data, "application/json; charset=utf-8")

    def _html(self, status, text):
        data = text.encode("utf-8")
        self._send(status, data, "text/html; charset=utf-8", {"Content-Security-Policy": "default-src 'self'; connect-src 'self'; object-src 'none'"})

    def _bytes_file(self, path: Path, ctype: str):
        try:
            data = path.read_bytes()
        except Exception:
            self._json(404, {"error": "not found"})
            return
        self._send(200, data, ctype)

    def do_GET(self):
        start = time.monotonic()
        parsed = urllib.parse.urlsplit(self.path)
        path = urllib.parse.unquote(parsed.path)
        # reject traversal attempts broadly
        if ".." in path:
            self._json(404, {"error": "not found"})
            return
        if path.startswith("/talk/"):
            from app.conversation_assets import serve
            return serve(self, path[6:])
        if path == "/":
            from app.conversation_assets import UI
            policy = ("default-src 'self'; script-src 'self' 'wasm-unsafe-eval'; "
                      "connect-src 'self'; media-src 'self' blob:; object-src 'none'; "
                      "base-uri 'none'; form-action 'none'; frame-ancestors 'self'")
            self._send(200, (UI / "index.html").read_bytes(), "text/html; charset=utf-8", {
                "Content-Security-Policy": policy,
                "Permissions-Policy": "camera=(self), microphone=(self), geolocation=()",
                "X-Content-Type-Options": "nosniff", "Referrer-Policy": "no-referrer"})
            return
        if path in ("/lab", "/lab/"):
            idx = UI_DIR / "index.html"
            if idx.is_file():
                try:
                    self._html(200, idx.read_text(encoding="utf-8"))
                except Exception:
                    self._html(200, "<!DOCTYPE html><html><head><meta charset='utf-8'><title>ISL Counter</title></head><body><h1>ISL Counter</h1></body></html>")
            else:
                self._html(200, "<!DOCTYPE html><html><head><meta charset='utf-8'><title>ISL Counter</title></head><body><h1>ISL Counter</h1></body></html>")
            return
        if path == "/demo.js":
            f = UI_DIR / "demo.js"
            if f.is_file():
                self._bytes_file(f, "text/javascript; charset=utf-8")
            else:
                self._json(404, {"error": "not found"})
            return
        if path == "/demo.css":
            f = UI_DIR / "demo.css"
            if f.is_file():
                self._bytes_file(f, "text/css; charset=utf-8")
            else:
                self._json(404, {"error": "not found"})
            return
        if path == "/api/health":
            manifest_data, manifest_entries = _load_manifest()
            model = _load_model()
            results = _load_results()
            intents = _intents()
            approved = sum(1 for it in intents if it.get("approval") == "approved" and safe_clip_id(it.get("clip_id")))
            takes = []
            if manifest_entries:
                for e in manifest_entries:
                    if not isinstance(e, dict):
                        continue
                    if not _is_dev_entry(e):
                        continue
                    tid = _take_id(e)
                    if not tid:
                        continue
                    kind = "fault" if _is_fault_entry(e) else "dev"
                    takes.append({"take_id": tid, "kind": kind})
            # dedup preserving order
            seen = set()
            uniq = []
            for t in takes:
                if t["take_id"] in seen:
                    continue
                seen.add(t["take_id"])
                uniq.append(t)
            takes = uniq
            # DESIGN: takes = dev takes + synthetic fault-no-hands only.
            if not any(t["take_id"] == "fault-no-hands" for t in takes):
                takes.append({"take_id": "fault-no-hands", "kind": "fault"})
            example_id = _pick_example_id(manifest_entries, takes)
            supported = model["labels"] if model else []
            ready = _ready()
            warnings = []
            if not ready:
                warnings.append("model unavailable")
            obj = {
                "version": "demo-v1",
                "ready": ready,
                "mode": "typed-replay",
                "approved_clips": approved,
                "prompts": [{"id": it.get("id"), "text": it.get("text")} for it in intents],
                "supported": supported,
                "takes": takes,
                "example_id": example_id,
                "warnings": warnings,
            }
            self._json(200, obj)
            return
        if path == "/api/results":
            results = _load_results()
            manifest_data, _ = _load_manifest()
            model = _load_model()
            # consistency
            mid = _build_id_manifest(manifest_data)
            rid = _build_id_results(results)
            moid = model.get("build_id") if model else None
            consistent = (
                results is not None
                and manifest_data is not None
                and model is not None
                and mid is not None
                and rid is not None
                and moid is not None
                and mid == rid == moid
                and _replay_available()
            )
            base = {
                "version": "demo-v1",
                "build_id": None,
                "source": "ISL500",
                "split": "historical comparison",
                "supported": [],
                "train_n": None,
                "dev_n": None,
                "known_n": None,
                "correct": None,
                "unsure_n": None,
                "macro_f1": None,
                "unknown_n": None,
                "unknown_accepted": None,
                "idle_n": None,
                "margin_min": None,
                "similarity_min": None,
                "p95_ms": None,
                "warnings": ["not measured"],
            }
            if consistent and isinstance(results, dict):
                for k in base:
                    if k in ("warnings",):
                        continue
                    if k in results and results.get(k) is not None:
                        base[k] = results.get(k)
                # supported from model if present
                if model and model.get("labels"):
                    base["supported"] = model["labels"]
                # warnings
                w = results.get("warnings")
                if isinstance(w, list):
                    base["warnings"] = w
                else:
                    base["warnings"] = []
                if not base["warnings"]:
                    base["warnings"] = []
            else:
                base["warnings"] = ["not measured"]
            # supported fallback
            if base.get("supported") is None:
                base["supported"] = []
            self._json(200, base)
            return
        m = re.match(r"^/api/take/([^/]+)$", path)
        if m:
            take_id = m.group(1)
            if not take_id or ".." in take_id or "/" in take_id:
                self._json(404, {"error": "not found"})
                return
            # manifest-aware access control
            entry, manifest_data = _take_entry(take_id)
            if manifest_data is not None:
                # manifest exists: require entry and dev/fault
                if entry is None or not _is_dev_entry(entry):
                    self._json(404, {"error": "not found"})
                    return
            else:
                # no manifest: allow only if npz exists
                if _npz_path_for(take_id, None) is None and take_id != "fault-no-hands":
                    self._json(404, {"error": "not found"})
                    return
            # comparison check: if entry split comparison/test -> 404
            if entry is not None:
                split = str(entry.get("split") or "").lower()
                if split in ("comparison", "test", "train"):
                    # allow dev/validation/fault only
                    if not _is_dev_entry(entry):
                        self._json(404, {"error": "not found"})
                        return
            npz = _npz_path_for(take_id, entry)
            if npz is None:
                self._json(404, {"error": "not found"})
                return
            try:
                frames = _npz_to_frames(npz)
            except Exception:
                self._json(404, {"error": "not found"})
                return
            self._json(200, {"frames": frames, "take_id": take_id})
            return
        m = re.match(r"^/clips/([^/]+)$", path)
        if m:
            clip_id = m.group(1)
            # strip .mp4
            if not clip_id.endswith(".mp4"):
                self._json(404, {"error": "not found"})
                return
            cid = clip_id[:-4]
            if not safe_clip_id(cid):
                self._json(404, {"error": "not found"})
                return
            approved = approved_clip_ids() if False else None
            # check approved intents
            intents = _intents()
            approved_ids = {it.get("clip_id") for it in intents if it.get("approval") == "approved" and safe_clip_id(it.get("clip_id"))}
            if cid not in approved_ids:
                self._json(404, {"error": "not found"})
                return
            base = CLIPS_DIR.resolve()
            target = (CLIPS_DIR / f"{cid}.mp4").resolve()
            try:
                if not str(target).startswith(str(base) + os.sep):
                    self._json(404, {"error": "not found"})
                    return
            except Exception:
                self._json(404, {"error": "not found"})
                return
            if not target.is_file():
                self._json(404, {"error": "not found"})
                return
            st = target.stat()
            if not stat.S_ISREG(st.st_mode):
                self._json(404, {"error": "not found"})
                return
            try:
                data = target.read_bytes()
            except Exception:
                self._json(404, {"error": "not found"})
                return
            self._send(200, data, "video/mp4")
            return
        self._json(404, {"error": "not found"})

    def do_POST(self):
        start = time.monotonic()
        parsed = urllib.parse.urlsplit(self.path)
        path = urllib.parse.unquote(parsed.path)
        if ".." in path:
            self._json(404, {"error": "not found"})
            return
        length = 0
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except Exception:
            length = 0
        if length < 0:
            length = 0
        if length > MAX_BODY:
            self._json(413, {"error": "too large"})
            return
        raw = self.rfile.read(length) if length > 0 else b""
        if path == "/api/ask":
            # parse
            try:
                obj = json.loads(raw.decode("utf-8")) if raw else "{}"
            except Exception:
                obj = None
            turn_id = 0
            text = None
            valid = True
            if not isinstance(obj, dict):
                valid = False
            else:
                ti = obj.get("turn_id")
                if isinstance(ti, bool) or not isinstance(ti, int) or ti <= 0:
                    valid = False
                else:
                    turn_id = ti
                t = obj.get("text")
                if not isinstance(t, str):
                    valid = False
                else:
                    text = t.strip()
                    if not (1 <= len(text) <= 240):
                        valid = False
            if not valid:
                elapsed = int(round((time.monotonic() - start) * 1000))
                self._json(400, {
                    "turn_id": turn_id if turn_id > 0 else 0,
                    "status": "error",
                    "label_id": None,
                    "score": None,
                    "reason": "bad_request",
                    "elapsed_ms": elapsed,
                    "version": "speech-v0",
                })
                return
            # match
            if speech_path is not None:
                try:
                    res = speech_path.match_text(text)
                except Exception:
                    res = None
            else:
                res = None
            if not isinstance(res, dict):
                res = {
                    "status": "unsure",
                    "label_id": None,
                    "reason": "ambiguous_intent",
                    "caption": None,
                    "clip_url": None,
                    "score": None,
                }
            elapsed = int(round((time.monotonic() - start) * 1000))
            out = {
                "turn_id": turn_id,
                "status": res.get("status", "unsure"),
                "label_id": res.get("label_id"),
                "score": res.get("score", None),
                "reason": res.get("reason", "ambiguous_intent"),
                "elapsed_ms": elapsed,
                "version": "speech-v0",
                "caption": res.get("caption", None),
                "clip_url": res.get("clip_url", None),
            }
            self._json(200, out)
            return
        if path == "/api/sign":
            try:
                obj = json.loads(raw.decode("utf-8")) if raw else "{}"
            except Exception:
                obj = None
            turn_id = 0
            take_id = None
            valid = True
            if not isinstance(obj, dict):
                valid = False
            else:
                ti = obj.get("turn_id")
                if isinstance(ti, bool) or not isinstance(ti, int) or ti <= 0:
                    valid = False
                else:
                    turn_id = ti
                tk = obj.get("take_id")
                if not isinstance(tk, str) or not tk.strip():
                    valid = False
                else:
                    take_id = tk.strip()
            if not valid:
                elapsed = int(round((time.monotonic() - start) * 1000))
                self._json(400, {
                    "turn_id": turn_id if turn_id > 0 else 0,
                    "status": "error",
                    "label_id": None,
                    "score": None,
                    "reason": "bad_request",
                    "elapsed_ms": elapsed,
                    "version": "sign-v0",
                    "source_gloss": None,
                })
                return
            # known take check (fault-no-hands is a synthetic in-memory take)
            entry, manifest_data = _take_entry(take_id)
            if take_id != "fault-no-hands":
                # if manifest present, require entry dev/fault
                if manifest_data is not None:
                    if entry is None or not _is_dev_entry(entry):
                        elapsed = int(round((time.monotonic() - start) * 1000))
                        self._json(400, {
                            "turn_id": turn_id,
                            "status": "error",
                            "label_id": None,
                            "score": None,
                            "reason": "bad_request",
                            "elapsed_ms": elapsed,
                            "version": "sign-v0",
                            "source_gloss": None,
                        })
                        return
                else:
                    # no manifest: require npz exists
                    if _npz_path_for(take_id, None) is None and take_id != "fault-no-hands":
                        elapsed = int(round((time.monotonic() - start) * 1000))
                        self._json(400, {
                            "turn_id": turn_id,
                            "status": "error",
                            "label_id": None,
                            "score": None,
                            "reason": "bad_request",
                            "elapsed_ms": elapsed,
                            "version": "sign-v0",
                            "source_gloss": None,
                        })
                        return
            # comparison guard
            if entry is not None:
                split = str(entry.get("split") or "").lower()
                if split in ("comparison", "test", "train") and not _is_dev_entry(entry):
                    elapsed = int(round((time.monotonic() - start) * 1000))
                    self._json(400, {
                        "turn_id": turn_id,
                        "status": "error",
                        "label_id": None,
                        "score": None,
                        "reason": "bad_request",
                        "elapsed_ms": elapsed,
                        "version": "sign-v0",
                        "source_gloss": None,
                    })
                    return
            # run replay (bundle must be consistent: matching manifest/model/results)
            try:
                if not _ready():
                    raise RuntimeError("bundle not ready")
                r = _run_replay(take_id)
            except Exception:
                r = None
            elapsed = int(round((time.monotonic() - start) * 1000))
            if not isinstance(r, dict) or r.get("status") == "error" or r.get("reason") == "device_error":
                self._json(503, {
                    "turn_id": turn_id,
                    "status": "error",
                    "label_id": None,
                    "score": None,
                    "reason": "device_error",
                    "elapsed_ms": elapsed,
                    "version": "sign-v0",
                    "source_gloss": None,
                })
                return
            # enrich source_gloss already in r; fallback manifest
            sg = r.get("source_gloss")
            if sg is None and entry is not None:
                sg = entry.get("source_gloss", entry.get("gloss", entry.get("source")))
            out = {
                "turn_id": turn_id,
                "status": r.get("status", "unsure"),
                "label_id": r.get("label_id"),
                "score": r.get("score", None),
                "reason": r.get("reason", "ok"),
                "elapsed_ms": elapsed,
                "version": "sign-v0",
                "source_gloss": sg,
            }
            self._json(200, out)
            return
        self._json(404, {"error": "not found"})


def approved_clip_ids() -> set[str]:
    out = set()
    for it in _intents():
        if it.get("approval") == "approved":
            cid = it.get("clip_id")
            if safe_clip_id(cid):
                out.add(cid)
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    host = args.host
    # enforce localhost-only default safety: allow override but warn? keep as is.
    httpd = ThreadingHTTPServer((host, args.port), Handler)
    httpd.allow_reuse_address = True
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        httpd.server_close()


if __name__ == "__main__":
    main()
