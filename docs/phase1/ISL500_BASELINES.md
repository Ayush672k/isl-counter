# ISL500-27 public baselines — 2026-12-17

Pool: HF `vidit031/isl-isolated-40words` was pose-extracted (642 clips, MediaPipe
HolisticLandmarker, Colab CPU, 5,487 s = 8.5 s/clip, 0 fail). Of those, **ISL500**
= 405 clips, 27 words, 15 signers (User001..User015).

Features: `pipeline/features.py` 96-D × 32 steps, parameters frozen in
`config/extract.json`. No augmentation, no tuning on dev/hist.

Split (pre-registered): train User001–009 · dev User010–012 · hist User013–015.
Script: `scripts/isl500_baselines.py` · JSON: `scripts/isl500_baselines.json`.

## Rejections (pre-registered rules in `features.py`)

- **155/405 clips rejected, all `no_hands`** (neither hand usable on ≥70% of
  frames). ISL500 tracks have hand detections on a median of only 33% of frames
  (p10–p90: 0.23–0.51; median length 131 frames) — long idle lead-in/out and a
  far-from-camera signer. `shoulders_missing`, `too_few_frames`, `degenerate_span`: 0.
- Final N = **250**: train 154 / dev 61 / hist 35. Per-word coverage: train 3–8
  clips (all 27 words ≥3), dev 1–3 (all present), hist 1–3 (**`you` missing**).

## Top-1 accuracy (27 classes, chance = 3.7%)

| method | dev (n=61) | hist (n=35) |
|---|---|---|
| nearest centroid | 45.9% | 28.6% |
| banded DTW (band 5) | 54.1% | 40.0% |
| RBF-SVM (global + half-clip mean/std) | **57.4%** | **40.0%** |

Dev is the only model-selection signal; hist is reported, never used to choose.

## Caveats

- Small after rejection: dev 61 / hist 35 clips. Differences of ±1–3 clips are 2–8 pp.
- `no_hands` rate (38%) says the hand-detection threshold, not the model, is the
  biggest lever for ISL500 — a second extraction pass with a more sensitive hand
  detector (or an activity-based trim before the reject check) is the obvious
  next experiment; changing the rule needs a fresh pre-registration.
- Signer-disjoint by construction (signer IDs exist in ISL500) — unlike the
  ISLRTC/INCLUDE pools (script folder words, no signer IDs) and unlike CSLTR's
  clip-level split (35.2% TCN / 33.3% INCLUDE-ft).
