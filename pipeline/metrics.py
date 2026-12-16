"""Scoring per GUIDELINES.md: macro-F1 over known labels at K; unknown and idle reject rates scored separately.

Usage (once predictions exist): python pipeline/metrics.py preds.csv  --preds columns: split,label_id,pred_label,pred_status,score
"""
from __future__ import annotations

import csv
import sys
from collections import Counter, defaultdict

UNSURE = "unsure"
NEG = ("IDLE", "UNKNOWN")


def macro_f1(y_true, y_pred, labels):
    per = {}
    f1s = []
    for lab in labels:
        tp = sum(1 for t, p in zip(y_true, y_pred) if t == lab and p == lab)
        fp = sum(1 for t, p in zip(y_true, y_pred) if t != lab and p == lab)
        fn = sum(1 for t, p in zip(y_true, y_pred) if t == lab and p != lab)
        f1 = 0.0 if tp == 0 else 2 * tp / (2 * tp + fp + fn)
        per[lab] = {"n": tp + fn, "f1": round(f1, 4), "tp": tp, "fp": fp, "fn": fn}
        f1s.append(f1)
    return {"macro_f1": round(sum(f1s) / len(f1s), 4) if f1s else 0.0, "per_label": per}


def score_rows(rows):
    labels = sorted({r["label_id"] for r in rows if r["label_id"] not in NEG})
    known = [r for r in rows if r["label_id"] not in NEG]
    rep = macro_f1([r["label_id"] for r in known], [r["pred_label"] if r["pred_status"] != UNSURE else UNSURE for r in known], labels)
    neg = {}
    for name in NEG:
        rr = [r for r in rows if r["label_id"] == name]
        neg[name] = {"n": len(rr), "accepted": sum(1 for r in rr if r["pred_status"] != UNSURE),
                     "false_accept_rate": round(sum(1 for r in rr if r["pred_status"] != UNSURE) / len(rr), 3) if rr else None}
    return {"known": rep, "negatives": neg}


if __name__ == "__main__":
    with open(sys.argv[1], newline="") as f:
        import json
        print(json.dumps(score_rows(list(csv.DictReader(f))), indent=2))
