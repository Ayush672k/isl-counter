#!/usr/bin/env python3
"""Stage ISL500 demo subset into data/demo.

Run with /usr/bin/python3.9 only (h5py available there):
    /usr/bin/python3.9 -m scripts.stage_demo --mode core --out data/demo
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
import re
import time
import urllib.error
import urllib.request
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

import h5py
import numpy as np

REVISION = "bf1fc5a65ce5ccccdd25eba01f55558db2ccbf32"
SOURCE = "ISL500/ISL-DATA"

WORD_MAP = {
    "Yes": "YES",
    "No": "NO",
    "Wait": "WAIT",
    "Help": "HELP",
    "Which": "WHICH",
    "Tomorrow": "TOMORROW",
    "Why": "WHY",
    "Thankyou": "THANK_YOU",
    "Today": "TODAY",
    "Where": "WHERE",
}

KNOWN_WORDS = [
    "Yes", "No", "Wait", "Help", "Which", "Tomorrow", "Why",
    "Thankyou", "Today", "Where",
]
UNKNOWN_DEV = ["Please", "Teacher"]
UNKNOWN_COMP = ["What", "Yesterday"]

PATH_RE = re.compile(
    r"ISL_DATA_USER(0[01][0-9])/([A-Za-z]+)__session([0-9]+)__clip([0-9]+)\.h5"
)


def split_for_user(n):
    if 1 <= n <= 9:
        return "train"
    if 10 <= n <= 12:
        return "dev"
    if 13 <= n <= 15:
        return "comparison"
    raise ValueError("user out of range: %d" % n)


def parse_retry_after(value):
    if not value:
        return None
    value = value.strip()
    try:
        return float(value)
    except ValueError:
        pass
    try:
        from email.utils import parsedate_to_datetime

        dt = parsedate_to_datetime(value)
        now = datetime.now(timezone.utc)
        delta = (dt - now).total_seconds()
        return max(0.0, delta)
    except Exception:
        return None


def fetch_bytes(url, cache_path, timeout=20, retries=2):
    cache_path = Path(cache_path)
    if cache_path.exists() and cache_path.stat().st_size > 0:
        return cache_path.read_bytes()
    last_exc = None
    for attempt in range(retries + 1):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "stage_demo/1.0"})
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                data = resp.read()
            cache_path.parent.mkdir(parents=True, exist_ok=True)
            tmp = cache_path.with_name(cache_path.name + ".tmp")
            tmp.write_bytes(data)
            os.replace(tmp, cache_path)
            return data
        except Exception as e:  # noqa: BLE001
            last_exc = e
            if attempt >= retries:
                break
            sleep_s = 1.0 * (attempt + 1)
            if isinstance(e, urllib.error.HTTPError):
                code = getattr(e, "code", None)
                if code in (429, 502, 503, 504):
                    ra = parse_retry_after(getattr(e, "headers", {}).get("Retry-After"))
                    if ra is not None:
                        sleep_s = min(ra, 60.0)
            time.sleep(sleep_s)
            continue
    raise last_exc


def fetch_csvs(out_dir):
    base = "https://huggingface.co/datasets/%s/resolve/%s/MappingFiles" % (SOURCE, REVISION)
    raw_dir = out_dir / "raw_cache"
    train_data = fetch_bytes(
        base + "/PersonDependentTrain.csv",
        raw_dir / "MappingFiles" / "PersonDependentTrain.csv",
    )
    test_data = fetch_bytes(
        base + "/PersonDependentTest.csv",
        raw_dir / "MappingFiles" / "PersonDependentTest.csv",
    )
    return train_data.decode("utf-8", "replace"), test_data.decode("utf-8", "replace")


def collect_candidate_paths(train_text, test_text):
    paths = set()
    for text in (train_text, test_text):
        for line in text.splitlines():
            line = line.strip()
            if not line:
                continue
            parts = line.split("/")
            if len(parts) < 2:
                continue
            last2 = "/".join(parts[-2:])
            m = PATH_RE.fullmatch(last2)
            if not m:
                continue
            n = int(m.group(1))
            if n < 1 or n > 15:
                continue
            paths.add(last2)
    by_cell = defaultdict(list)
    for p in paths:
        m = PATH_RE.fullmatch(p)
        by_cell[(m.group(1), m.group(2))].append(p)
    for key in by_cell:
        by_cell[key].sort(key=lambda p: hashlib.sha256(p.encode("utf-8")).hexdigest())
    return by_cell


def make_cells(mode):
    cells = []
    for u in range(1, 16):
        us = "%03d" % u
        sp = split_for_user(u)
        if mode == "core":
            words = ["Yes", "No", "Help"]
        else:
            words = list(KNOWN_WORDS)
        for w in words:
            target = 1 if mode == "core" else 2
            cells.append({"user": us, "word": w, "target": target, "split": sp})
        if mode == "core":
            if sp == "dev":
                cells.append({"user": us, "word": "Please", "target": 1, "split": sp})
            if sp == "comparison":
                cells.append({"user": us, "word": "What", "target": 1, "split": sp})
        else:
            if sp == "dev":
                for w in UNKNOWN_DEV:
                    cells.append({"user": us, "word": w, "target": 2, "split": sp})
            if sp == "comparison":
                for w in UNKNOWN_COMP:
                    cells.append({"user": us, "word": w, "target": 2, "split": sp})
    return cells


def hand_gate(arr):
    """Return (passed, stats_dict, crop_span)."""
    T = int(arr.shape[0])
    slot_valid = np.zeros((T, 2), dtype=bool)
    for t in range(T):
        for s in range(2):
            slot = arr[t, s]
            if not np.any(slot != 0):
                continue
            span = float(np.linalg.norm(slot[0] - slot[9]))
            if span > 1e-6:
                slot_valid[t, s] = True
    neither = int(np.sum((~slot_valid[:, 0]) & (~slot_valid[:, 1])))
    neither_frac = float(neither) / float(T) if T > 0 else 1.0
    any_valid = slot_valid[:, 0] | slot_valid[:, 1]
    if np.any(any_valid):
        first = int(np.argmax(any_valid))
        last = int(len(any_valid) - 1 - np.argmax(any_valid[::-1]))
    else:
        first = None
        last = None
    passed = (T >= 20) and (neither_frac < 0.70)
    stats = {
        "T": T,
        "neither_hand_frames": neither,
        "neither_hand_fraction": neither_frac,
        "slot0_valid_frames": int(slot_valid[:, 0].sum()),
        "slot1_valid_frames": int(slot_valid[:, 1].sum()),
        "passed": bool(passed),
        "thresholds": {"min_T": 20, "max_neither_fraction": 0.70, "min_span": 1e-6},
    }
    return passed, stats, (first, last) if first is not None else None


def run(mode, out_dir):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "tracks").mkdir(parents=True, exist_ok=True)
    (out_dir / "raw_cache").mkdir(parents=True, exist_ok=True)

    train_text, test_text = fetch_csvs(out_dir)
    by_cell = collect_candidate_paths(train_text, test_text)

    cells = make_cells(mode)
    planned = sum(c["target"] for c in cells)

    fetched_count = 0
    schema_ok_count = 0
    hand_pass_count = 0
    npz_count = 0
    total_npz_bytes = 0
    failures = []
    entries = []
    opaque_counter = [0]

    def url_for(rel):
        return "https://huggingface.co/datasets/%s/resolve/%s/Landmarks/MediaPipe/%s" % (
            SOURCE, REVISION, rel
        )

    with ThreadPoolExecutor(max_workers=2) as executor:
        for cell in cells:
            user = cell["user"]
            word = cell["word"]
            target = cell["target"]
            split = cell["split"]
            cell_label = "%s/%s" % (user, word)
            candidates = by_cell.get((user, word), [])
            if not candidates:
                failures.append({
                    "cell": cell_label, "path": None, "stage": "inventory",
                    "reason": "no_candidates",
                })
                continue
            collected = 0
            for p in candidates:
                if collected >= target:
                    break
                m = PATH_RE.fullmatch(p)
                url = url_for(p)
                cache_path = out_dir / "raw_cache" / p
                try:
                    fut = executor.submit(fetch_bytes, url, cache_path)
                    data = fut.result()
                except Exception as e:  # noqa: BLE001
                    failures.append({
                        "cell": cell_label, "path": p, "stage": "fetch",
                        "reason": repr(e),
                    })
                    continue
                fetched_count += 1
                # parse + schema check
                try:
                    with h5py.File(io.BytesIO(data), "r") as hf:
                        if "intermediate" not in hf:
                            raise ValueError("missing_intermediate")
                        ds = hf["intermediate"]
                        if not hasattr(ds, "shape"):
                            raise ValueError("not_a_dataset")
                        if ds.dtype.kind != "f":
                            raise ValueError("bad_dtype:%s" % str(ds.dtype))
                        if len(ds.shape) != 4 or ds.shape[1:] != (2, 21, 3):
                            raise ValueError("bad_shape:%s" % str(ds.shape))
                        arr = np.array(ds[()])
                except Exception as e:  # noqa: BLE001
                    failures.append({
                        "cell": cell_label, "path": p, "stage": "schema",
                        "reason": str(e),
                    })
                    continue
                schema_ok_count += 1
                if arr.size == 0 or not np.all(np.isfinite(arr)):
                    failures.append({
                        "cell": cell_label, "path": p, "stage": "hand_gate",
                        "reason": "nonfinite_or_empty",
                    })
                    continue
                passed, stats, crop = hand_gate(arr)
                if not passed:
                    failures.append({
                        "cell": cell_label, "path": p, "stage": "hand_gate",
                        "reason": "T=%d neither=%.4f" % (stats["T"], stats["neither_hand_fraction"]),
                        "stats": stats,
                    })
                    continue
                if crop is None:
                    failures.append({
                        "cell": cell_label, "path": p, "stage": "hand_gate",
                        "reason": "no_valid_hand_for_crop",
                    })
                    continue
                hand_pass_count += 1
                opaque_counter[0] += 1
                opaque_id = "r%03d" % opaque_counter[0]
                (out_dir / "tracks").mkdir(parents=True, exist_ok=True)
                npz_path = out_dir / "tracks" / (opaque_id + ".npz")
                arr32 = np.ascontiguousarray(arr, dtype=np.float32)
                np.savez(npz_path, xyz=arr32)
                npz_bytes = int(npz_path.stat().st_size)
                total_npz_bytes += npz_bytes
                arr_sha = hashlib.sha256(arr32.tobytes()).hexdigest()
                file_sha = hashlib.sha256(data).hexdigest()
                entry = {
                    "revision": REVISION,
                    "mode": mode,
                    "take_id": opaque_id,
                    "source_path": p,
                    "user": "User%s" % user,
                    "user_id": user,
                    "session_parent": "ISL_DATA_USER%s" % user,
                    "session": int(m.group(3)),
                    "clip": int(m.group(4)),
                    "split": split,
                    "source_gloss": word,
                    "label_id": WORD_MAP.get(word),
                    "file_sha256": file_sha,
                    "array_sha256": arr_sha,
                    "T": int(arr.shape[0]),
                    "crop_span": [int(crop[0]), int(crop[1])],
                    "hand_gate": stats,
                    "source_bytes": int(len(data)),
                    "bytes": npz_bytes,
                    "npz_bytes": npz_bytes,
                }
                entries.append(entry)
                npz_count += 1
                collected += 1

            if collected < target:
                failures.append({
                    "cell": cell_label, "path": None, "stage": "cell",
                    "reason": "insufficient_passing: got %d/%d" % (collected, target),
                })

    # collision checks
    sha_splits = defaultdict(set)
    user_splits = defaultdict(set)
    parent_splits = defaultdict(set)
    for e in entries:
        sha_splits[e["array_sha256"]].add(e["split"])
        user_splits[e["user"]].add(e["split"])
        parent_splits[e["session_parent"]].add(e["split"])
    for sha, splits in sha_splits.items():
        if len(splits) > 1:
            raise RuntimeError("cross-split array collision: %s in %s" % (sha, sorted(splits)))
    for u, splits in user_splits.items():
        if len(splits) > 1:
            raise RuntimeError("cross-split user collision: %s in %s" % (u, sorted(splits)))
    for parent, splits in parent_splits.items():
        if len(splits) > 1:
            raise RuntimeError("cross-split parent collision: %s in %s" % (parent, sorted(splits)))

    manifest = {
        "revision": REVISION,
        "mode": mode,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "source": SOURCE,
        "attribution": "ISL500/ISL-DATA on Hugging Face, revision %s" % REVISION,
        "licence_note": (
            "Closed academic demo use per docs/demo/CLEARANCE.md; "
            "data/demo/ and *.npz are gitignored; no redistribution."
        ),
        "word_map": WORD_MAP,
        "counts": {
            "planned": planned,
            "cells": len(cells),
            "fetched": fetched_count,
            "schema_ok": schema_ok_count,
            "hand_gate_pass": hand_pass_count,
            "usable_npz": npz_count,
            "failures": len(failures),
            "total_npz_bytes": total_npz_bytes,
        },
        "failures": failures,
        "entries": entries,
    }
    manifest_path = out_dir / "manifest.json"
    tmp = manifest_path.with_name(manifest_path.name + ".tmp")
    tmp.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(tmp, manifest_path)

    print(
        "stage_demo mode=%s planned=%d fetched=%d schema_ok=%d "
        "hand_gate_pass=%d usable_npz=%d bytes=%d failures=%d"
        % (mode, planned, fetched_count, schema_ok_count,
           hand_pass_count, npz_count, total_npz_bytes, len(failures)),
        flush=True,
    )
    stages = Counter(f.get("stage", "?") for f in failures)
    print("failure_stages=%s" % dict(stages), flush=True)


def main():
    parser = argparse.ArgumentParser(description="Stage ISL500 demo subset")
    parser.add_argument("--mode", choices=["core", "full"], required=True)
    parser.add_argument("--out", default="data/demo")
    args = parser.parse_args()
    out_dir = Path(args.out)
    if not out_dir.is_absolute():
        out_dir = Path.cwd() / out_dir
    run(args.mode, out_dir)


if __name__ == "__main__":
    main()
