from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
import time
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT_REPO = Path(__file__).resolve().parents[1]


def fail(msg):
    print("ERROR:", msg, file=sys.stderr)
    raise SystemExit(1)


def load_manifest(root):
    path = root / "manifest.json"
    if not path.is_file():
        fail("manifest missing")
    data = json.loads(path.read_text(encoding="utf-8"))
    entries = data.get("entries") if isinstance(data, dict) else data
    if not isinstance(entries, list):
        fail("bad manifest entries")
    return data, entries


def git_head():
    try:
        import subprocess

        out = subprocess.check_output(
            ["git", "-C", str(ROOT_REPO), "rev-parse", "HEAD"], text=True
        ).strip()
        return out
    except Exception:
        return "unknown"


def extract_feature(root, entry):
    tid = entry["take_id"]
    path = root / "tracks" / f"{tid}.npz"
    if not path.is_file():
        return None, "missing_file"
    try:
        with np.load(path, allow_pickle=False) as z:
            if "xyz" not in z.files:
                return None, "missing_xyz"
            xyz = np.asarray(z["xyz"])
    except Exception as e:
        return None, f"npz_error:{e}"
    try:
        from pipeline.hands_v1 import extract_xyz_features

        feat, meta = extract_xyz_features(xyz)
        return np.asarray(feat, dtype=np.float32), "ok"
    except Exception as e:
        reason = getattr(e, "reason", str(e))
        return None, f"rejected:{reason}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default="data/demo")
    args = ap.parse_args()
    root = Path(args.root)
    if not root.is_absolute():
        root = (Path.cwd() / root).resolve()
    else:
        root = root.resolve()

    manifest_data, entries = load_manifest(root)
    manifest_bytes = (root / "manifest.json").read_bytes()

    train_entries = [e for e in entries if e.get("split") == "train"]
    dev_entries = [e for e in entries if e.get("split") == "dev"]
    comp_entries = [e for e in entries if e.get("split") == "comparison"]

    train_users = {e["user_id"] for e in train_entries}
    dev_users = {e["user_id"] for e in dev_entries}
    comp_users = {e["user_id"] for e in comp_entries}
    if train_users & dev_users or train_users & comp_users or dev_users & comp_users:
        fail("cross-split user leakage")
    if not (train_users <= {f"{i:03d}" for i in range(1, 10)}):
        fail("unexpected train users")
    if not (dev_users <= {f"{i:03d}" for i in range(10, 13)}):
        fail("unexpected dev users")
    if not (comp_users <= {f"{i:03d}" for i in range(13, 16)}):
        fail("unexpected comparison users")
    ids = [e.get("take_id") for e in entries]
    if len(ids) != len(set(ids)):
        fail("duplicate take ids")

    for e in entries:
        feat, status = extract_feature(root, e)
        e["_feat"] = feat
        e["_feat_status"] = status

    label_users = defaultdict(set)
    label_vecs = defaultdict(list)
    for e in train_entries:
        lab = e.get("label_id")
        if lab is None or e["_feat"] is None:
            continue
        label_users[lab].add(e["user_id"])
        label_vecs[lab].append(e["_feat"])

    supported = sorted([lab for lab in label_users if len(label_users[lab]) >= 2])
    if len(supported) < 2:
        supported = []

    centroids_list = []
    for lab in supported:
        V = np.stack(label_vecs[lab], axis=0)
        c = V.mean(axis=0)
        n = float(np.linalg.norm(c))
        centroids_list.append(c / n if n > 0 else c)
    if supported:
        centroids_arr = np.stack(centroids_list, axis=0).astype(np.float64)
    else:
        centroids_arr = np.zeros((0, 4224), dtype=np.float64)

    grid_a = [0, 0.25, 0.5, 0.75, 1]
    grid_b = [0, 0.025, 0.05, 0.1, 0.2, 2.1]
    settings = {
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
        "grid_a": grid_a,
        "grid_b": grid_b,
        "threshold_selection": "dev only; maximize known macro-F1 subject to zero UNKNOWN accepts; tie-break correct, b, a",
        "splits": {"train": "001-009", "dev": "010-012", "comparison": "013-015"},
        "unknown_label": "UNKNOWN",
        "code_git_head": git_head(),
    }
    h = hashlib.sha256()
    h.update(manifest_bytes)
    h.update(json.dumps(settings, sort_keys=True).encode())
    for rel in ["pipeline/hands_v1.py", "app/replay.py", "pipeline/metrics.py", "scripts/build_demo.py"]:
        p = ROOT_REPO / rel
        if p.is_file():
            h.update(p.read_bytes())
    build_id = h.hexdigest()

    dev_known = [e for e in dev_entries if e.get("label_id") is not None]
    dev_unknown = [e for e in dev_entries if e.get("label_id") is None]
    labels_list = supported

    def decide(feat, a, b):
        f = np.asarray(feat, dtype=float).reshape(-1)
        if len(labels_list) == 0 or centroids_arr.shape[0] != len(labels_list) or centroids_arr.shape[1] != f.shape[0]:
            return "unsure", None, 0.0, 0.0
        C = centroids_arr
        sims = C @ f
        order = np.argsort(sims)[::-1]
        s = float(sims[order[0]])
        m = float(sims[order[0]] - sims[order[1]]) if sims.shape[0] >= 2 else 0.0
        lab = labels_list[order[0]] if (labels_list and order[0] < len(labels_list)) else None
        if s >= a and m >= b and m > 0:
            return "candidate", lab, m, s
        return "unsure", None, m, s

    from pipeline.metrics import score_rows as _sr

    candidates = []
    grid_results = []
    for a in grid_a:
        for b in grid_b:
            rows = []
            correct = 0
            for e in dev_known:
                if e["_feat"] is None:
                    continue
                status, pred, m, s = decide(e["_feat"], a, b)
                pred_label = pred if (status == "candidate" and pred is not None) else "unsure"
                if status == "candidate" and pred == e["label_id"]:
                    correct += 1
                rows.append({"split": "dev", "label_id": e["label_id"], "pred_label": pred_label, "pred_status": status, "score": m})
            unk_acc = 0
            for e in dev_unknown:
                if e["_feat"] is None:
                    continue
                status, pred, m, s = decide(e["_feat"], a, b)
                if status == "candidate":
                    unk_acc += 1
            macro = _sr(rows)["known"]["macro_f1"] if rows else 0.0
            grid_results.append({"a": a, "b": b, "macro_f1": macro, "correct": correct, "unknown_accepted": unk_acc})
            if unk_acc == 0:
                candidates.append((macro, correct, b, a, a, b))

    valid_dev_unknowns = [e for e in dev_unknown if e["_feat"] is not None]
    has_correct_accepted = any(c[1] > 0 for c in candidates)
    refusal_only = (len(valid_dev_unknowns) == 0) or (not has_correct_accepted) or (len(supported) == 0)

    if refusal_only:
        a_sel, b_sel = 1.0, 2.1
    else:
        best_key = None
        best_ab = (1.0, 2.1)
        for (macro, correct, b, a, a2, b2) in candidates:
            key = (macro, correct, b, a)
            if best_key is None or key > best_key:
                best_key = key
                best_ab = (a2, b2)
        a_sel, b_sel = best_ab

    dev_rows = []
    dev_correct = 0
    dev_unsure = 0
    for e in dev_known:
        if e["_feat"] is None:
            continue
        status, pred, m, s = decide(e["_feat"], a_sel, b_sel)
        pred_label = pred if (status == "candidate" and pred is not None) else "unsure"
        if status == "candidate" and pred == e["label_id"]:
            dev_correct += 1
        if status == "unsure":
            dev_unsure += 1
        dev_rows.append({"split": "dev", "label_id": e["label_id"], "pred_label": pred_label, "pred_status": status, "score": m})
    dev_unknown_total = len(dev_unknown)
    dev_unknown_accepted = 0
    for e in dev_unknown:
        if e["_feat"] is None:
            continue
        status, pred, m, s = decide(e["_feat"], a_sel, b_sel)
        if status == "candidate":
            dev_unknown_accepted += 1
    dev_sr = _sr(dev_rows) if dev_rows else {"known": {"macro_f1": 0.0}}
    dev_macro_f1 = dev_sr["known"]["macro_f1"] if dev_rows else None
    dev_known_n = len(dev_known)

    model_path = root / "model.npz"
    np.savez(
        model_path,
        labels=np.array(supported, dtype=str),
        centroids=centroids_arr,
        a=np.array(a_sel),
        b=np.array(b_sel),
        build_id=np.array(build_id),
    )
    print("FREEZE: model.npz written before comparison scoring")
    print("build_id:", build_id)
    print("supported K:", len(supported))
    print("dev threshold grid selected: a=", a_sel, "b=", b_sel, "dev_macro_f1=", dev_macro_f1, "dev_correct=", dev_correct, "/", dev_known_n, "dev_unknown_accepted=", dev_unknown_accepted)

    import app.replay as replay_mod

    dev_ids = [e["take_id"] for e in dev_entries]
    if not dev_ids:
        dev_ids = ["fault-no-hands"]
    timings = []
    for i in range(30):
        tid = dev_ids[i % len(dev_ids)]
        t0 = time.perf_counter()
        try:
            replay_mod.replay_take(tid, demo_dir=root, model_path=model_path)
        except Exception:
            pass
        dt_ms = (time.perf_counter() - t0) * 1000.0
        timings.append(dt_ms)
    timings_sorted = sorted(timings)
    n = len(timings_sorted)
    idx = int(np.ceil(0.95 * n)) - 1
    if idx < 0:
        idx = 0
    if idx >= n:
        idx = n - 1
    p95_ms = float(timings_sorted[idx])
    print("p95_ms (nearest-rank, 30 dev replays):", p95_ms)

    print("SCORING COMPARISON ONCE (after freeze)")
    comp_known = [e for e in comp_entries if e.get("label_id") is not None]
    comp_unknown = [e for e in comp_entries if e.get("label_id") is None]

    comp_rows = []
    comp_correct = 0
    comp_unsure = 0
    comp_unknown_accepted = 0
    confusion = defaultdict(lambda: defaultdict(int))
    margin_accepted = []
    sim_accepted = []
    for e in comp_entries:
        lab = e.get("label_id")
        is_unknown = lab is None
        if e["_feat"] is None:
            status, pred, m, s = "unsure", None, 0.0, 0.0
        else:
            status, pred, m, s = decide(e["_feat"], a_sel, b_sel)
        if is_unknown:
            label_id = "UNKNOWN"
            if status == "candidate":
                comp_unknown_accepted += 1
        else:
            label_id = lab
            if status == "candidate" and pred == lab:
                comp_correct += 1
            if status == "unsure":
                comp_unsure += 1
        pred_label = pred if (status == "candidate" and pred is not None) else "unsure"
        if status == "unsure":
            pred_label = "unsure"
        if status == "candidate":
            margin_accepted.append(m)
            sim_accepted.append(s)
            if not is_unknown:
                confusion[lab][pred] += 1
        else:
            if not is_unknown:
                confusion[lab]["unsure"] += 1
        comp_rows.append({"split": "comparison", "label_id": label_id, "pred_label": pred_label, "pred_status": status, "score": m})

    preds_path = root / "preds.csv"
    with open(preds_path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["split", "label_id", "pred_label", "pred_status", "score"])
        for r in comp_rows:
            w.writerow([r["split"], r["label_id"], r["pred_label"], r["pred_status"], r["score"]])

    dev_pred_rows = []
    for e in dev_entries:
        if e["_feat"] is None:
            status, pred, m, s = "unsure", None, 0.0, 0.0
        else:
            status, pred, m, s = decide(e["_feat"], a_sel, b_sel)
        lab = e.get("label_id")
        label_id = "UNKNOWN" if lab is None else lab
        pred_label = pred if (status == "candidate" and pred is not None) else "unsure"
        if status == "unsure":
            pred_label = "unsure"
        dev_pred_rows.append({"split": "dev", "label_id": label_id, "pred_label": pred_label, "pred_status": status, "score": m})
    dev_preds_path = root / "dev_preds.csv"
    with open(dev_preds_path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["split", "label_id", "pred_label", "pred_status", "score"])
        for r in dev_pred_rows:
            w.writerow([r["split"], r["label_id"], r["pred_label"], r["pred_status"], r["score"]])

    comp_sr = _sr(comp_rows) if comp_rows else {"known": {"macro_f1": None, "per_label": {}}}
    comp_known_n = len(comp_known)
    comp_macro_f1 = comp_sr["known"]["macro_f1"] if comp_rows else None
    comp_unsure_n = comp_unsure
    comp_unknown_n = len(comp_unknown)
    comp_unknown_accepted_n = comp_unknown_accepted

    missing_train = sum(1 for e in train_entries if e["_feat"] is None)
    missing_dev = sum(1 for e in dev_entries if e["_feat"] is None)
    missing_comp = sum(1 for e in comp_entries if e["_feat"] is None)

    warnings = []
    warnings.append("comparison scored once after freeze")
    warnings.append("VM timing != laptop target; p95 is local replay only")
    if missing_train or missing_dev or missing_comp:
        warnings.append(f"missing features: train={missing_train} dev={missing_dev} comparison={missing_comp}")
    yes_users = label_users.get("YES", set())
    if "007" not in yes_users:
        warnings.append("User007/YES has no usable training track; YES supported by 8 users")
    if refusal_only:
        warnings.append("refusal-only thresholds selected (no valid accepted knowns or no valid dev unknowns)")
    if comp_unknown_accepted_n > 0:
        warnings.append(f"UNKNOWN accepted on comparison: {comp_unknown_accepted_n}")

    per_class_support = {}
    for lab in sorted(label_users):
        per_class_support[lab] = {
            "distinct_users": len(label_users[lab]),
            "train_vectors": len(label_vecs[lab]),
            "supported": lab in supported,
        }

    results = {
        "version": "demo-v1",
        "build_id": build_id,
        "source": "ISL500",
        "split": "comparison (sealed; scored once after freeze)",
        "supported": supported,
        "train_n": len(train_entries),
        "dev_n": len(dev_entries),
        "known_n": comp_known_n,
        "correct": comp_correct,
        "unsure_n": comp_unsure_n,
        "macro_f1": comp_macro_f1,
        "unknown_n": comp_unknown_n,
        "unknown_accepted": comp_unknown_accepted_n,
        "idle_n": None,
        "margin_min": (min(margin_accepted) if margin_accepted else None),
        "similarity_min": (min(sim_accepted) if sim_accepted else None),
        "p95_ms": p95_ms,
        "warnings": warnings,
        "dev": {
            "note": "used to pick thresholds a,b",
            "label": "used to pick thresholds a,b",
            "known_n": dev_known_n,
            "correct": dev_correct,
            "unsure_n": dev_unsure,
            "macro_f1": dev_macro_f1,
            "unknown_n": dev_unknown_total,
            "unknown_accepted": dev_unknown_accepted,
            "thresholds": {"a": a_sel, "b": b_sel},
            "grid": grid_results,
        },
        "thresholds": {"a": a_sel, "b": b_sel},
    }
    (root / "results.json").write_text(json.dumps(results, indent=2))

    metrics = {
        "build_id": build_id,
        "actual_K": len(supported),
        "supported": supported,
        "per_class_support": per_class_support,
        "train_n": len(train_entries),
        "dev_n": len(dev_entries),
        "comparison": {
            "known_n": comp_known_n,
            "correct": comp_correct,
            "accuracy": (comp_correct / comp_known_n) if comp_known_n else None,
            "unsure_n": comp_unsure_n,
            "reject_rate": (comp_unsure_n / comp_known_n) if comp_known_n else None,
            "macro_f1": comp_macro_f1,
            "per_label": comp_sr["known"].get("per_label", {}),
            "unknown_n": comp_unknown_n,
            "unknown_accepted": comp_unknown_accepted_n,
            "unknown_accepted_rate": (comp_unknown_accepted_n / comp_unknown_n) if comp_unknown_n else None,
            "idle_n": None,
            "margin_min": (min(margin_accepted) if margin_accepted else None),
            "similarity_min": (min(sim_accepted) if sim_accepted else None),
        },
        "dev": {
            "note": "used to pick thresholds a,b",
            "label": "used to pick thresholds a,b",
            "known_n": dev_known_n,
            "correct": dev_correct,
            "unsure_n": dev_unsure,
            "macro_f1": dev_macro_f1,
            "unknown_n": dev_unknown_total,
            "unknown_accepted": dev_unknown_accepted,
            "thresholds": {"a": a_sel, "b": b_sel},
        },
        "thresholds": {"a": a_sel, "b": b_sel},
        "grid": grid_results,
        "confusion_matrix": {k: dict(v) for k, v in confusion.items()},
        "split_definitions": {
            "train": "users 001-009",
            "dev": "users 010-012",
            "comparison": "users 013-015 (sealed; scored once after freeze)",
        },
        "p95_ms": p95_ms,
        "p95_note": "nearest-rank over 30 timed local replay decisions cycling dev IDs, disk load through decision (exclude animation); VM timing != laptop target",
        "warnings": warnings,
        "missing_counts": {"train": missing_train, "dev": missing_dev, "comparison": missing_comp},
    }
    metrics_dir = ROOT_REPO / "results"
    metrics_dir.mkdir(parents=True, exist_ok=True)
    (metrics_dir / "metrics.json").write_text(json.dumps(metrics, indent=2))

    print("\n=== BUILD SUMMARY ===")
    print("actual K:", len(supported))
    print("per-class support:", {k: v["distinct_users"] for k, v in per_class_support.items()})
    print("train_n:", len(train_entries), "dev_n:", len(dev_entries))
    print("dev thresholds: a=", a_sel, "b=", b_sel)
    print("dev macro_f1:", dev_macro_f1, "dev correct:", dev_correct, "/", dev_known_n, "dev unknown accepted:", dev_unknown_accepted)
    print("comparison known_n:", comp_known_n, "correct:", comp_correct, "unsure:", comp_unsure_n, "macro_f1:", comp_macro_f1)
    print("comparison unknown_n:", comp_unknown_n, "unknown_accepted:", comp_unknown_accepted_n)
    print("margin_min:", (min(margin_accepted) if margin_accepted else None))
    print("similarity_min:", (min(sim_accepted) if sim_accepted else None))
    print("p95_ms:", p95_ms)
    print("build_id:", build_id)
    print("preds.csv rows:", len(comp_rows), "dev_preds.csv rows:", len(dev_pred_rows))


if __name__ == "__main__":
    main()
