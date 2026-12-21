# ISL Counter — BUILD PLAN (D3 → build cards)

**Written:** 21 Dec 2026, 14:15 IST by `demo-lead` (D3, board `isl-counter`).
**Deadline:** showable demo tonight; runnable target 19:00 IST, polish/evidence by 21:00, frozen 22:00 IST.
**Inputs read in full:** `docs/demo/DESIGN.md` (Astra, D1), `docs/demo/GROK_REVIEW.md` (Grok, D2),
`config/intents.json`, `.gitignore`, `pipeline/features.py`, `pipeline/metrics.py`,
`scripts/isl500_baselines.py`, `app/README.md`, `config/contract.md`, host checks (Python 3.14.9 +
NumPy 2.5.5 worker `python3`; `/usr/bin/python3.9` + h5py 3.14.0/cv2 5.0.0 for H5 only; 2 cores,
7.6 GiB RAM, ~4.8 GiB available).

**Astra decides design.** DESIGN.md is authoritative. Grok's "GO WITH FIXES" items that are cheap
and real are encoded as binding lead rulings below and repeated in every card body that needs them,
so workers (who cannot see sibling cards) cannot diverge. No scope was added.

## Lead rulings reconciling D1 + D2

| # | Grok finding | Ruling encoded in cards | Cards |
|---|---|---|---|
| R1 | Resample keeps empty frames; first-two-SHA paths fail the design's own hand gate | Per user/word cell, walk SHA-256(relative path) order **until 2 files pass the hand gate** (T≥20, neither-hand fraction <0.70, slot valid iff nonzero and wrist–middle-MCP XYZ span >1e-6). **Crop to hand-active span, then resample 32.** Report real K. | B1, B4, B5, B8 |
| R2 | `source_gloss` on `/api/take` leaks dataset gloss before decision | `/api/take/<id>` returns frames only, **no `source_gloss`**; gloss appears only in `/api/sign` response after decision (candidate/unsure), null on error. | B2, B3, B7, B8 |
| R3 | Evidence strip can show tuned/borrowed numbers | `/api/results` headline is **comparison-only** (sealed users 013–015, scored once after freeze) or null/"not measured"; dev shown separately labelled "used to pick thresholds a,b". Never 69/81, 50/81, or 0.21. `idle_n` null/unmeasured. | B2, B6, B7, B8 |
| R4 | Nothing stops landmark commit or early fetch | `docs/demo/CLEARANCE.md` recorded and `.gitignore` updated (`data/demo/`, `*.npz`) **before** any fetch. No uploads, no RGB. | done in D3; checked B4, B8 |
| R5 | Grok improvements (fault beat always, limits visible on open, second dev user at the end) | Always run all-zero fault take in recovery beat even if A accepted; open shows 10 trainable names + DOCUMENT/HOW_LONG typed-only + six chips "Caption only"; final minute replays gloss from a second dev user and shows refusal if unsure (no hunting). Margin shown only on accepts. | B3, B8 |
| R6 | Wrong job in old docs/card template (`96-D pipeline/features.py`, pip/camera) | No `pipeline/features.py`, no 96-D, no pip/requirements.txt, no live camera/mic/ASR; hands-v1 32×132 = 4224-D; 3.14 venv for server/fit, `/usr/bin/python3.9` for H5 only. Stale README/app README/config contract fixed in B7. | all cards; B7 |

## Cards (created via `kanban_create`, `workspace_kind=dir`, workspace `/home/ec2-user/workspace/isl-counter`)

| ID | Card id | Owner | Slot (IST) | Budget | Depends on | Deliverable / exercised proof |
|---|---|---|---|---|---|---|
| B1 | `t_f22dda23` | demo-beam | 14:15–14:45 | ≤25m | — | `scripts/stage_demo.py` (3.9, `--mode core|full`) + core subset (51 targets): `data/demo/tracks/*.npz`, `manifest.json`; exact counts/bytes/failures; hashes; gitignore proof |
| B2 | `t_edb1c6af` | demo-beam | 14:15–14:45 | ≤25m | — | `app/server.py` + `app/speech_path.py`: stdlib server on 127.0.0.1:8765, `/api/ask`, `/api/sign` (stub/degraded), `/api/health`, `/api/take` (no gloss), `/api/results`, clip guard, CSP, 7-key errors; endpoint traces |
| B3 | `t_2b5f6883` | demo-beam | 14:50–15:20 | ≤25m | B2 | `app/ui/index.html` + `demo.js` + `demo.css`: 2-minute clerk/student/recovery/evidence flow, canvas, turn guards, reset; served assets + JS syntax + browser/static checks |
| B4 | `t_9e1bd0f1` | demo-beam | 14:50–15:20 | ≤25m | B1 | Full staging (324 planned) + audit: counts/bytes/support, split disjointness, hash checks, crop/hand-gate stats, actual K, gitignore proof |
| B5 | `t_bceee6ce` | demo-beam | 15:25–15:55 | ≤25m | B1, B4 | `pipeline/hands_v1.py` + `app/replay.py`: hands-v1 32×132 features, crop-then-resample, centroid decision/refusal, fault/short/shape rejection; real-track sanity outputs |
| B6 | `t_139ec95a` | demo-beam | 16:00–16:35 | ≤25m | B4, B5 | `scripts/build_demo.py`: train centroid on 001–009, dev-only threshold grid, freeze `model.npz`, score comparison once; `data/demo/results.json`, `dev_preds.csv`, `preds.csv`, `results/metrics.json`; real numbers only |
| B7 | `t_c03ecfa0` | demo-lead | 16:40–17:20 | ≤25m | B2, B3, B5, B6 | Integration with actual bundle, 10/10 replay parity vs frozen dev preds, `tests/test_demo_app.py` (stdlib unittest, free port), `RUNBOOK.md`, `docs/demo/DELIVERY.md` skeleton, stale-doc fixes |
| B8 | `t_3c4e2916` | demo-grok | 17:25–18:00 | ≤25m | B1–B7 | Independent QA: runs app, checks UI truth vs `results/`, no gloss leak, no external traffic, bad files, reset race, two offline starts; `docs/demo/GROK_QA.md` + verdict PASS / FIXES REQUIRED with blockers |
| B9 | `t_59a74089` | demo-beam | 18:05–18:40 | ≤25m | B8 | Fix every B8 blocker minimally (or verified no-op on PASS), re-run tests/parity/app; evidence before/after |
| B10 | `t_6b995157` | demo-lead | 18:45–19:15 | ≤25m | B9 | Final `docs/demo/DELIVERY.md` with real numbers/limitations, two rehearsals, freeze checklist; buffer to 21:00, freeze 22:00 |

**Critical path:** B1 → B4 → B5 → B6 → B7 → B8 → B9 → B10 (data/model/evidence lane).
**Parallel lane:** B2 → B3 (server/UI lane), merging at B7. Concurrency never exceeds 2 because
B5 is gated on B4 (not just B1), so B3+B4 occupy the two slots, then B5 runs alone while B6 waits.

## Dispatch and board control

- Dispatcher command: `env -u HERMES_DELEGATED_CHILD_CONTEXT hermes kanban --board isl-counter dispatch --max 2`
  (the env unset is needed because this worker's shell inherits `HERMES_DELEGATED_CHILD_CONTEXT=1`,
  which blocks the CLI; card creation used `kanban_create` tools).
- After dispatch, verify B1/B2 actually move `ready → running`; later verify each handoff's
  evidence against the files on disk before trusting "done".
- If a worker returns without a terminal call or is stuck `running` with a dead process:
  `reclaim` then `unblock` (never create duplicate cards). If a worker fails twice, comment with
  the failure and reassign/repair rather than duplicating.
- Any card "done" without exercised proof gets a comment and a fix card (B9 or a new card) rather
  than acceptance.

## Cut lines / degraded paths (already in card bodies)

- **HF unreachable/throttled:** core 51 first; report exact gaps; never invent tracks or swap
  failing files for easier examples. Total outage → caption/typed-only demo with alias checks,
  explicitly incomplete, no sign metrics.
- **Model incomplete / <2 classes / no valid dev unknowns:** refusal-only or disabled model with
  real counts and warnings; captions and typed replies still work; never loosen gates or borrow
  GPU scores (`docs/advisor/ASTRA_GPU_RESULTS.md` is off-limits).
- **UI/replay slip:** B7 integration + B9 fix round; final freeze is on time even if recognition
  is refusal-only.
- **Display/use clearance challenged:** suppress geometry (captions/typed only), mark incomplete.

## Non-negotiables checked by B8

3.14 venv for fit/server; `/usr/bin/python3.9` for H5 only; no flask/torch/mediapipe/whisper/opencv;
crop then resample; report real K; evidence strip comparison-only or "not measured"; no gloss in
preview; no mic button; no CDN; bind 127.0.0.1 only; reset clears last gloss; gitignore before
fetch; no Paper→DOCUMENT; freeze on time even if the model is incomplete.

## D3 glue done before first fetch

- `.gitignore`: added `data/demo/` and `*.npz`.
- `docs/demo/CLEARANCE.md`: recorded closed academic use scope (local training, local storage,
  projected 2D landmark replay of dev takes; no RGB/upload/redistribution; not a legal licence).
- No app code written by D3 beyond this plan/glue.
