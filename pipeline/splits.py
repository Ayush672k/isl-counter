"""Splits and manifest rules (E2 + L5).

One take = one labelled clip. Splits are by SIGNER, never by frame or random clip.
Validation may share a signer with train only in dev; test signers are unseen.

Run: uv run python pipeline/splits.py  (stdlib only)
"""
from __future__ import annotations

import csv
import hashlib
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LABELS_FILE = ROOT / "config" / "signs.json"
MANIFEST = ROOT / "data" / "processed" / "manifest.csv"

COLUMNS = [
    "take_id", "clip_id", "label_id", "is_negative", "signer_id", "session",
    "parent_recording", "split", "consent_status", "approved_by", "sha256", "notes",
]
NEEDED_SIGNERS = {"train": 4, "validation": 1, "test": 2}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def validate(rows: list[dict]) -> tuple[list[str], dict]:
    errs: list[str] = []
    labels = {l["id"] for l in json.loads(LABELS_FILE.read_text())["labels"]}
    signers = defaultdict(set)          # signer -> splits they appear in
    parents = defaultdict(set)          # parent_recording -> splits
    per_split_label = Counter()

    if not rows:
        return ["manifest is empty"], {}

    for r in rows:
        missing = [c for c in COLUMNS if c not in r]
        if missing:
            errs.append(f"{r.get('take_id', '?')}: missing columns {missing}")
            continue
        if r["split"] not in ("train", "validation", "test", "unassigned"):
            errs.append(f"{r['take_id']}: bad split {r['split']}")
        if r["consent_status"] not in ("cleared", "pending", "withdrawn"):
            errs.append(f"{r['take_id']}: bad consent_status {r['consent_status']}")
        if r["consent_status"] != "cleared" and r["split"] != "unassigned":
            errs.append(f"{r['take_id']}: non-cleared clip assigned to {r['split']}")
        if r["is_negative"] in ("True", "true", "1"):
            if r["label_id"] not in ("IDLE", "UNKNOWN", ""):
                errs.append(f"{r['take_id']}: negative with label {r['label_id']}")
        elif r["label_id"] not in labels:
            errs.append(f"{r['take_id']}: label {r['label_id']} not in signs.json")
        if not r["signer_id"]:
            errs.append(f"{r['take_id']}: empty signer_id")
        signers[r["signer_id"]].add(r["split"])
        if r["parent_recording"]:
            parents[r["parent_recording"]].add(r["split"])
        if r["split"] in ("train", "validation", "test"):
            per_split_label[(r["split"], r["label_id"], bool(r["is_negative"] in ("True", "true", "1")))] += 1

    # leakage: a signer (test) or a parent recording must not cross train/test or val/test
    test_signers = {s for s, sp in signers.items() if "test" in sp and len(sp) > 1}
    for s in sorted(test_signers):
        errs.append(f"signer {s} appears in test and another split")
    if not test_signers:
        # test signers must not appear in train/validation at all
        for s, sp in signers.items():
            if "test" in sp and ({"train", "validation"} & sp):
                errs.append(f"signer {s} leaks into training")
    parent_leak = [p for p, sp in parents.items() if "test" in sp and len(sp) > 1]
    for p in parent_leak:
        errs.append(f"parent recording {p} appears in test and another split")

    # coverage per split
    split_signer_counts = Counter()
    for s, sp in signers.items():
        for k in sp:
            if k != "unassigned":
                split_signer_counts[k] += 1
    coverage = {}
    for split in ("train", "validation", "test"):
        known = {lab: per_split_label[(split, lab, False)] for lab in sorted(labels)}
        negs = {neg: per_split_label[(split, neg, True)] for neg in ("IDLE", "UNKNOWN")}
        coverage[split] = {"known_per_label": known, "min_known": min(known.values()), "negatives": negs}
    return errs, {"signer_counts": dict(split_signer_counts), "coverage": coverage}


def gate_c_report(rows: list[dict]) -> dict:
    """Gate C preconditions from PLAN.md: 384 train + 96 val known, 160 train + 40 val negatives at K=12."""
    errs, stats = validate(rows)
    known = {s: sum(stats.get("coverage", {}).get(s, {}).get("known_per_label", {}).values()) for s in ("train", "validation")}
    negs = {s: sum(stats.get("coverage", {}).get(s, {}).get("negatives", {}).values()) for s in ("train", "validation")}
    checks = {
        "errors_zero": not errs,
        "train_known>=384": known.get("train", 0) >= 384,
        "val_known>=96": known.get("validation", 0) >= 96,
        "train_neg>=160": negs.get("train", 0) >= 160,
        "val_neg>=40": negs.get("validation", 0) >= 40,
        "signers.training>=4": stats.get("signer_counts", {}).get("train", 0) >= 4,
    }
    return {"errors": errs, "checks": checks, "stats": stats}


def main():
    if not MANIFEST.exists():
        print(f"no manifest yet at {MANIFEST}; nothing to validate (create it from data/raw takes first)")
        return 1
    with open(MANIFEST, newline="") as f:
        rows = list(csv.DictReader(f))
    rep = gate_c_report(rows)
    print(json.dumps(rep, indent=2))
    return 0 if not rep["errors"] else 2


if __name__ == "__main__":
    sys.exit(main())
