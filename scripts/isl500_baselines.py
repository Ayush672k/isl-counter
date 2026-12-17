#!/usr/bin/env python3
"""ISL500-27 public baselines (Astra verdict step 3): centroid vs banded DTW vs RBF-SVM.

Protocol: dataset == ISL500 only (405 clips, 27 words, 15 signers User001..User015)
    train  User001-User009   (243)
    dev    User010-User012   (81)
    hist   User013-User015   (81)  historical comparison only, never used for choices

Features: 96-D, 32 steps (pipeline/features.py). No augmentation, no test tuning.
Usage: python scripts/isl500_baselines.py [pose_dir] [out_json]
"""
from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from pipeline.features import features_from_frames, Rejected  # noqa: E402

pose_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/content/isl/isl40_poses")
out_json = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "scripts" / "isl500_baselines.json"

TRAIN_U = {f"User{i:03d}" for i in range(1, 10)}
DEV_U = {f"User{i:03d}" for i in range(10, 13)}
HIST_U = {f"User{i:03d}" for i in range(13, 16)}


def load():
    X, y, s, files, rejected = [], [], [], [], defaultdict(int)
    for p in sorted(pose_dir.glob("*.json")):
        j = json.loads(p.read_text())
        if j.get("dataset") != "ISL500":
            continue
        frames = [d["keypoints"] for d in j["data"]]
        try:
            f = features_from_frames(frames, 480.0, 480.0, steps=32)
        except Rejected as e:
            rejected[e.reason] += 1
            continue
        X.append(f)
        y.append(j["word"])
        s.append(j["signer"])
        files.append(p.name)
    return np.stack(X), np.array(y), np.array(s), files, dict(rejected)


def dtw_cost(a, b, band=5):
    """Banded multivariate DTW, cell cost = MSE over the 96 dims, path-normalised."""
    n, m = len(a), len(b)
    INF = 1e30
    prev = np.full(m + 1, INF)
    prev[0] = 0.0
    for i in range(1, n + 1):
        cur = np.full(m + 1, INF)
        jlo, jhi = max(1, i - band), min(m, i + band)
        ai = a[i - 1]
        for j in range(jlo, jhi + 1):
            c = float(((ai - b[j - 1]) ** 2).mean())
            cur[j] = c + min(prev[j], cur[j - 1], prev[j - 1])
        prev = cur
    return prev[m] / float(n + m)


def eval_centroid(Xtr, ytr, Xev, yev):
    classes = sorted(set(ytr))
    cents = np.stack([Xtr[ytr == c].reshape(len(Xtr[ytr == c]), -1).mean(0) for c in classes])
    d = ((Xev.reshape(len(Xev), 1, -1) - cents[None]) ** 2).sum(-1)
    pred = np.array(classes)[d.argmin(1)]
    return float((pred == yev).mean()), classes


def eval_dtw(Xtr, ytr, Xev, yev):
    classes = sorted(set(ytr))
    idx_by_class = {c: np.where(ytr == c)[0] for c in classes}
    preds = []
    for q in range(len(Xev)):
        best_c, best_c_d = None, 1e30
        for c in classes:
            d_c = min(dtw_cost(Xev[q], Xtr[i]) for i in idx_by_class[c])
            if d_c < best_c_d:
                best_c, best_c_d = c, d_c
        preds.append(best_c)
    pred = np.array(preds)
    return float((pred == yev).mean())


def svm_features(X):
    """global mean/std + chronological halves mean/std per channel (96*6 = 576)."""
    X = X  # (n, 32, 96)
    g_m = X.mean(1)
    g_s = X.std(1)
    h1 = X[:, :16].mean(1), X[:, :16].std(1)
    h2 = X[:, 16:].mean(1), X[:, 16:].std(1)
    return np.concatenate([g_m, g_s, h1[0], h1[1], h2[0], h2[1]], axis=1)


def eval_svm(Xtr, ytr, Xev, yev):
    from sklearn.preprocessing import StandardScaler
    from sklearn.svm import SVC
    A = svm_features(Xtr)
    B = svm_features(Xev)
    sc = StandardScaler().fit(A)
    clf = SVC(kernel="rbf", C=10, gamma="scale", decision_function_shape="ovr", probability=False)
    clf.fit(sc.transform(A), ytr)
    pred = clf.predict(sc.transform(B))
    return float((pred == yev).mean())


def main():
    X, y, s, files, rejected = load()
    print("ISL500 clips:", len(y), "words:", len(set(y)), "rejected:", rejected, flush=True)
    tr, dv, hs = np.isin(s, list(TRAIN_U)), np.isin(s, list(DEV_U)), np.isin(s, list(HIST_U))
    print("split sizes", tr.sum(), dv.sum(), hs.sum(), flush=True)
    res = {}
    for name, fn in [("centroid", eval_centroid), ("dtw", eval_dtw), ("svm", eval_svm)]:
        dev = fn(X[tr], y[tr], X[dv], y[dv])
        hist = fn(X[tr], y[tr], X[hs], y[hs])
        res[name] = {"dev_top1": round(dev, 4), "hist_top1": round(hist, 4)}
        print(f"{name}: dev {dev:.3f} ({len(y[dv])})  hist {hist:.3f} ({len(y[hs])})", flush=True)
    res["meta"] = {"n": int(len(y)), "words": len(set(y)), "rejected": rejected,
                   "split": {"train": int(tr.sum()), "dev": int(dv.sum()), "hist": int(hs.sum())},
                   "features": "96-D x 32 steps, pipeline/features.py"}
    out_json.write_text(json.dumps(res, indent=2))
    print("saved", out_json, flush=True)


if __name__ == "__main__":
    main()
