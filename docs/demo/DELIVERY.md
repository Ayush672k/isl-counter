# DELIVERY — ISL Counter offline demo

**Status:** final (B10, `demo-lead`), 21 Dec 2026. Rehearsed twice on the frozen tree; freeze record in §7.
Spec: `docs/demo/DESIGN.md` + lead rulings R1–R6 in `docs/demo/BUILD_PLAN.md`. Operator script: `RUNBOOK.md`.
QA: `docs/demo/GROK_QA.md` (B8) and its fix record in §3.7. Data-use record: `docs/demo/CLEARANCE.md`.

## 1. What this is

- A **college document counter** academic demo, entirely offline on one laptop / one local process on
  `127.0.0.1`: the clerk side accepts **typed text or one of six configured caption chips only**
  (no microphone, no ASR), and the student side **replays a recorded hand-landmark take** from the
  dev split, returning one of 10 glosses or **Unsure — try again or type**.
- **Not** live ASR, webcam/camera recognition, MediaPipe/Whisper inference, continuous signing, or
  general ISL translation. No approved signer clips exist (all six intents `approval: pending`), so
  every caption is **caption-only**: `clip_url: null`, `reason: clip_missing`, and the page says
  “Caption only · no approved video”. `DOCUMENT` and `HOW_LONG` are typed-only.
- Runtime: Python stdlib HTTP server (`app/server.py`) + NumPy 2.5.5 only (`app/replay.py`,
  `app/speech_path.py`, `pipeline/hands_v1.py`), one static UI screen (`app/ui/index.html`,
  `demo.js`, `demo.css`), frozen bundle under gitignored `data/demo/` (closed academic use per
  `docs/demo/CLEARANCE.md`). No Flask/Torch/OpenCV/MediaPipe/Whisper/h5py at runtime.

## 2. How to run

```bash
python3 -m app.server                 # from repo root → http://127.0.0.1:8765/
python3 -m unittest tests.test_demo_app -v
```

- **Interpreter:** host `python3` = **Python 3.14.9 + NumPy 2.5.5** for server, replay, tests and fit.
  `/usr/bin/python3.9` is used **only** for H5 staging (`scripts/stage_demo.py`). No `pip install` for
  the demo; `requirements.txt` (MediaPipe/OpenCV/Whisper) is historical scaffold material.
- **Offline:** server binds `127.0.0.1` only; `/` is served with
  `Content-Security-Policy: default-src 'self'; connect-src 'self'; object-src 'none'` and the three UI
  files contain no external URL, CDN, mic or camera API. Both B10 rehearsals ran inside
  `unshare -rn` with only `127.0.0.1/8` on `lo` and an empty route table (no external request was
  possible). Health: `ready: true`, `mode: typed-replay`, `approved_clips: 0`.
- Optional: `python3 -m app.server --port 8877` if 8765 is busy. Full checks in `RUNBOOK.md`.

## 3. Evidence (all numbers below are the frozen bundle's real values)

### 3.1 Data (manifest `data/demo/manifest.json`, `results/metrics.json`, `data/demo/audit_summary.json`)

- Source: `ISL500/ISL-DATA` (Hugging Face), revision `bf1fc5a65ce5ccccdd25eba01f55558db2ccbf32`,
  manifest generated `2026-12-21T09:03:02Z`, mode `full`.
- Counts: planned **324** (162 user×word cells × 2 clips), fetched **703**, schema_ok **703**,
  hand-gate pass **294**, usable NPZ **294**, failures **432** = **409** hand-gate failures
  (`neither`-hand fraction ≥ 0.70 or too few frames) + **23** cell failures
  (`insufficient_passing`). Zero missing/extra arrays, zero cross-split collisions (user, session
  parent, source path, array SHA).
- Bytes: **294** NPZ tracks = **16,504,320 bytes** (min 24,452 / max 116,180 per track);
  `data/demo/` total **43,478,805 bytes** including gitignored `raw_cache/` (26,085,283 bytes of source H5).
- Splits: **train 161** (users 001–009, 9 users), **dev 64** (010–012, 3 users), **comparison 69**
  (013–015, 3 users). Classes: **actual K = 10** — `HELP, NO, THANK_YOU, TODAY, TOMORROW, WAIT,
  WHERE, WHICH, WHY, YES`. `UNKNOWN` word sources: dev 12 (`Please` 6, `Teacher` 6),
  comparison 11 (`Yesterday` 6, `What` 5); no Paper→DOCUMENT mapping, no DOCUMENT/HOW_LONG tracks.
- Hand-gate/crop stats: gate = `T ≥ 20`, `neither_hand_fraction < 0.70`, span > 1e-6. On the 294
  usable tracks, `neither_hand_fraction` is **0.3448–0.6992** (mean 0.6199); clip length `T` is
  **48–230** frames (median 108; total 32,595 frames). Crop-then-resample (R1): `crop_span` is
  inclusive `[first,last]`, length **18–116** frames, crop/T ratio 0.301–0.770 (total cropped
  frames 12,872); resampled to **32 steps × 2 hand slots × 66 features = 4,224-D** (per slot per
  step: 21 wrist-relative XYZ = 63, 2 wrist-XY displacement, 1 presence bit; zero-filled when
  absent; L2-normalized). 294/294 manifest crops were independently recomputed and matched by B8.
- Training support: 15–18 train vectors per class from 8–9 distinct users per class
  (HELP 17/9 users, NO 16/9, THANK_YOU 15/8, TODAY 16/9, TOMORROW 15/8, WAIT 17/9, WHERE 16/8,
  WHICH 18/9, WHY 15/9, YES 16/8). Warning recorded: `User007/YES has no usable training track;
  YES supported by 8 users`.

### 3.2 Model and thresholds (`data/demo/model.npz`, `results/metrics.json`)

- Frozen model: 10 L2-normalized class centroids in 4,224-D (`centroids` shape `(10, 4224)`),
  decision rule `dot`, accept iff similarity `s ≥ a` and cosine margin `m ≥ b` with `m > 0`.
  **Fitted thresholds: a = 0.5, b = 0.2**.
- Threshold selection used **dev only** (30-cell grid, 5 `a` × 6 `b`; keep zero-UNKNOWN-accept
  cells, maximise macro-F1, tie-break correct, b, a). Dev result at `a=0.5, b=0.2`:
  **8/52 known correct, 44 unsure, macro-F1 0.2107, 0/12 UNKNOWN accepted**. (For context, grid cells
  with b=0 scored up to 47 correct / 0.893 macro-F1 on dev but accepted 12/12 UNKNOWNs, so were
  excluded by the zero-false-accept constraint.) The dev split was **used only for threshold
  selection** and is not the comparison headline.

### 3.3 Sealed comparison result (comparison-only; scored once after model freeze)

- **Known: 2/58 correct (3.45%), 56/58 unsure (96.55% abstention), macro-F1 0.05.**
- **UNKNOWN: 0/11 accepted** (all 11 abstained). **Idle: `idle_n: null` — not measured** (no idle
  corpus exists; rendered as “not measured”, never as zero).
- Per-class support `n` (comparison known) and F1: HELP 6 / 0.5 (2 TP, 4 FN); NO 5 / 0.0;
  THANK_YOU 6 / 0.0; TODAY 6 / 0.0; TOMORROW 6 / 0.0; WAIT 6 / 0.0; WHERE 6 / 0.0; WHICH 6 / 0.0;
  WHY 5 / 0.0; YES 6 / 0.0. Every correct decision was HELP; HELP was also the only class with a
  non-zero F1, consistent with the 2/58 headline.
- Confusion (comparison known): HELP → HELP 2, HELP → unsure 4; NO → unsure 5; WHY → unsure 5;
  TODAY/TOMORROW/WAIT/WHERE/WHICH/THANK_YOU/YES → unsure 6 each. No cross-class acceptances; all 56
  non-correct known decisions were abstentions. Min similarity 0.612556, min margin 0.207086.
- **p95 latency: 6.927 ms** (`p95_ms = 6.927356822416186`), nearest-rank over **30 timed local
  replay decisions** cycling dev IDs, disk load through decision, excluding canvas animation.
  **This is VM timing, not laptop timing; the ≤2 s laptop target was not measured.** Laptop
  latency remains unmeasured.
- **Build id:** `8b60b6b6d174a4d5bff4f85a94aaca2c8de93958d053a3faad49f11e08bf6583` — matches the
  manifest-derived hash, `model.npz`, `data/demo/results.json`, `results/metrics.json`, and live
  `/api/results`. `/api/health` reports `ready: true`, K=10, 64 dev + `fault-no-hands` takes (65),
  `example_id: r168` (HELP).
- `/api/results` returns only the comparison headline (no dev block, no 69/81, 50/81 or 0.21);
  unavailable fields return `null` with warning `not measured`, never zero.

### 3.4 Tests (B10 rehearsals, frozen tree)

`python3 -m unittest tests.test_demo_app -v` → **16 tests, 16 passed, OK** in both rounds
(1.694 s and 1.582 s reported by unittest; wall 1.773 s and 1.663 s). Logs:
`results/tests_round1.txt`, `results/tests_round2.txt`. Covers health, six asks, alias/normalize,
malformed 400/413 shapes, 10/10 + full 64/64 dev replay parity against `dev_preds.csv`, fault
`no_hands`, 503 `device_error`, degraded null results, take frames/no gloss/traversal 404s, CSP,
static UI truth, reset-locality.

### 3.5 Rehearsal 1 — 21 Dec 2026 15:18:54–15:18:55 IST

Harness: `unshare -rn` (loopback-only namespace: only `127.0.0.1/8` on `lo`, no routes), then the
documented `python3 -m app.server` (default `127.0.0.1:8765`, ready in **0.187 s**). Full trace:
`results/rehearsal_round1.txt` / `.json`; **58/58 checks passed**, round wall 0.268 s after start.

- Six clerk prompts (`POST /api/ask`, turns 1–6): all 200 `candidate`, matching ids
  `NEED_HELP, HAVE_ID, SHOW_ID, SHOW_DOCUMENT, RETURN_TOMORROW, WAIT_HERE`, caption = exact prompt
  text, `clip_url: null`, `reason: clip_missing` (0.6–0.9 ms each).
- Replay A: `GET /api/take/r168` → 200, 32 frames (22 valid slots, 42 null), 20,067 bytes, 5.2 ms,
  keys only `frames`/`take_id`; `POST /api/sign r168` → 200 `candidate` / `HELP` /
  `reason: ok` / score (margin) 0.24939571990641718 (matches `dev_preds.csv`) / `source_gloss: Help`,
  22.3 ms wall (`elapsed_ms: 22`).
- Fault take: `GET /api/take/fault-no-hands` → 404 `{"error":"not found"}`; `POST /api/sign
  fault-no-hands` → 200 `unsure`, `reason: no_hands`, null label/score/source_gloss (13.1 ms).
  Served `demo.js` verified to clear canvas + static-frame text on take-404 and clear `lastGloss` on
  unsure (B9 fix 1).
- Typed recovery: `POST /api/ask "Which document?"` → 200 `unsure` / `ambiguous_intent` / null
  label, caption (typed-only); `"Please show the document."` → 200 `candidate` / `SHOW_DOCUMENT`.
- Evidence: `GET /api/results` fields equal `results/metrics.json` comparison values (2/58, 56,
  0.05, 0/11, `idle_n: null`, min similarity/margin, p95 6.927356822416186, build id); strip
  mapping `correct/known_n` = `2/58`; no dev/train numbers in body.
- Reset: `POST /api/reset` and `GET /api/reset` → 404; `/api/health` byte-identical before/after;
  served reset handler clears inputs, caption, canvas, last gloss and calls no `/api/` endpoint.

### 3.6 Rehearsal 2 — 21 Dec 2026 15:19:05–15:19:06 IST

Same loopback-only command/environment, fresh process: ready in **0.176 s**; **58/58 checks
passed**, round wall 0.255 s. Same outcomes: six asks 200 `candidate` caption-only (0.6–0.8 ms);
`r168` take 200/32 frames and sign `candidate HELP` score 0.24939571990641718 (22.6 ms wall,
`elapsed_ms: 22`); fault 404 preview then `unsure`/`no_hands` (13.1 ms); typed recovery `unsure` /
`ambiguous_intent` then `SHOW_DOCUMENT`; `/api/results` matches metrics; `/api/reset` 404 and reset
is client-local. Trace: `results/rehearsal_round2.txt` / `.json`; tests re-run green (16/16, 1.582 s).

**Browser note (honest):** `browser_exec` is blocked in this unattended session, so no real-browser
click/canvas run was performed in B7, B8 or B10. UI behaviour was verified from the bytes the server
actually served (HTML/JS/CSS), the static-truth unittest, and the API traces above; actual DOM
interaction (canvas animation, click-through) remains unexercised in a live browser.

**Staging/rehearsal issues seen:** the first B10 rehearsal attempt aborted on a harness assertion
that matched the wrong occurrence of “Replay unavailable — retry or type” in `demo.js` (a test-script
selector bug, not an app defect); the check was pointed at the take-404 branch and both recorded
rounds then passed. No app, model, threshold or metric file was changed by B10.

### 3.7 B8 verdict and B9 fixes

- **B8 (`docs/demo/GROK_QA.md`, 21 Dec 2026) verdict: FIXES REQUIRED**, with two blockers:
  (1) when `/api/take` returned 404 (fault take), the canvas kept the previous hand visible;
  (2) the evidence strip's dev line said “not measured (dev metrics not in comparison results)”,
  which was false — dev was measured and used for threshold fitting.
- **B9 (`t_59a74089`) fixed both minimally** in `app/ui/demo.js` and `app/ui/index.html`: take-404
  now `clearRect`s the canvas and clears static-frame text before showing Unsure; the dev line now
  reads “threshold-fitting split only; not the comparison headline”, without exposing dev F1 or
  changing thresholds/centroids/metrics. B9 re-ran 16/16 tests and 10/10 + 64/64 replay parity.
- **B10 re-verified** the fixes in the served JS bytes and both rehearsal rounds (§3.5–3.6). B8
  nice-to-haves left as noted: preview frames still linspace the full clip rather than the crop
  (`app/server.py:420`), and the evidence strip itself does not restate “hands-only adapter, not
  live-path parity” / academic-use boundary (those remain in this doc and `RUNBOOK.md`).

## 4. Demo script (2-minute beats — full operator version in `RUNBOOK.md`)

Setup: `python3 -m app.server`, open `http://127.0.0.1:8765/`; header badge `ready`, supported
`10/12`, limits line (10 trained names; `DOCUMENT`/`HOW_LONG` typed-only).

1. **0–20 s · Clerk caption.** Click a chip or type “Do you need help?” → Send shows the matched
   wording; Confirm puts the large caption to the student. No approved video: `clip_url` null,
   `reason` `clip_missing`, page says “Caption only · no approved video”.
2. **20–50 s · Student replay A.** **Replay A — selected example** plays dev take `r168` (`HELP`),
   the first correct accepted known dev take by id (curated example). Canvas animates two hand
   slots ~3 s (normalized time; Pause/Replay; reduced motion gets a static frame). On accept:
   `Gloss: HELP?` and its cosine margin; `Source gloss: Help` appears separately after the
   decision. **Confirm gloss** copies only the gloss.
3. **50–85 s · Recovery.** Enter a new question, e.g. “Please show the document.”, Confirm. Click
   **Missing hands — fault test** → **Unsure — try again or type** (`reason: no_hands`), previous
   gloss cleared and canvas cleared. **Retry (open take list)** offers the 64 real dev takes.
   Typed recovery: “Which document?” is not a configured intent → shown as typed-only
   (“Typed, not recognized”), no gloss invented.
4. **85–120 s · Evidence.** Expand Evidence: sealed comparison headline from `/api/results`
   (2/58 correct, 56 abstentions, macro-F1 0.05, 0/11 other-word false accepts, n counts, user
   partitions, p95 local replay timing). Unavailable fields read “not measured”. Dev is labelled
   threshold-fitting only, not the headline.
5. **Reset behaviour.** Reset is **client-local only**: clears conversation, inputs, preview,
   caption, video, canvas, gloss/margin, pending request turns and `lastGloss`; it makes no
   network/API call (`/api/reset` is 404) and the server is stateless. Evidence remains.

## 5. Limitations (do not overclaim)

- **All six intents are pending approval** (`approval: pending`, `approved_clips: 0`): clerk side is
  caption-only; there is no approved signer video (`clip_url: null`).
- Only **10 trained gloss names**; `DOCUMENT` and `HOW_LONG` are typed-only; UNKNOWN words
  (Please, Teacher dev; Yesterday, What comparison) are untrained. No Paper→DOCUMENT mapping.
- Model is a **closed-set 10-class hands-v1 centroid** over a **hands-only 4,224-D landmark**
  adapter from projected 2D landmarks with 15–18 vectors per class (8–9 users); it is **not parity
  with any live-path pipeline**, not general ISL, not continuous translation, and not a product
  accuracy result. The comparison result is **2/58 correct with 96.6% abstention, macro-F1 0.05**;
  “robust unknown rejection” is 0/11 accepted on this one sealed split and does not establish
  behaviour on unseen vocabularies, signers, cameras or idle input.
- **No idle corpus** (`idle_n: null`); **no independent blind accuracy** — comparison users
  (013–015) were previously inspected by the builders during data/recon work, so the 2/58 score is
  not a blind test; the dev split (010–012) was used to pick thresholds and is labelled as such.
- **Staging gaps:** 324 planned → 703 fetched → 294 usable after hand-gate (409 rejected for
  insufficient hand coverage, 23 cells failed minimum-passing); `User007/YES` missing so YES has 8
  training users. Raw H5 cache (26 MB) remains locally under gitignored `data/demo/`.
- **Environment/timing:** `p95_ms = 6.927 ms` is 30 local replay decisions on this VM (nearest-rank,
  disk load through decision, no animation); it is **not** a laptop-live measurement and does not
  establish the ≤2 s laptop target. No live browser interaction was run (browser tool blocked
  unattended); UI was validated via served bytes, static tests and API traces.
- **Data-use boundary:** closed academic demo use only per `docs/demo/CLEARANCE.md` (ISL500/ISL-DATA
  revision `bf1fc5a…`, research/academic use; not a redistribution licence). If display clearance is
  withheld, suppress geometry (captions only); if use clearance is withheld, caption/manual mode only.
  Attribution is shown in UI/evidence.
- Legacy scaffold docs (`requirements.txt`, README Day-1 checklist items S1/U1) still mention
  MediaPipe/Whisper/camera from the original plan; the Environment section above them and this
  delivery state that none of that is used or needed by the demo.

## 6. Tracked deliverables

Already tracked/modified in the repo tree at freeze: `README.md`, `app/README.md`,
`config/contract.md`, `.gitignore` (adds `data/demo/`, `*.npz`); new untracked deliverables:
`RUNBOOK.md`, `docs/demo/` (`DESIGN.md`, `BUILD_PLAN.md`, `CLEARANCE.md`, `GROK_REVIEW.md`,
`GROK_QA.md`, `DELIVERY.md`), `app/__init__.py`, `app/server.py`, `app/speech_path.py`,
`app/replay.py`, `app/ui/{index.html,demo.js,demo.css}`, `pipeline/hands_v1.py`,
`scripts/build_demo.py`, `scripts/stage_demo.py`, `tests/test_demo_app.py`, `results/`
(`metrics.json`, `rehearsal_round1.txt/.json`, `rehearsal_round2.txt/.json`,
`tests_round1.txt`, `tests_round2.txt`). No `data/demo/` or `*.npz` is tracked (`git check-ignore`
confirms `.gitignore:27-28`).

## 7. Freeze checklist (B10, 21 Dec 2026)

- [x] `python3 -m unittest tests.test_demo_app -v` green on frozen tree — **16/16 OK**, twice
  (`results/tests_round1.txt`, `results/tests_round2.txt`).
- [x] `python3 -m app.server` from repo root serves `http://127.0.0.1:8765/`; `/api/health.ready`
  `true`; rehearsed twice in a loopback-only namespace (`results/rehearsal_round1.txt`,
  `results/rehearsal_round2.txt`); 58/58 checks each round.
- [x] **No model/threshold/metric file changed by B9 or B10.** `model.npz` keys `labels`,
  `centroids (10,4224)`, `a=0.5`, `b=0.2`, `build_id`; comparison scored once after freeze at build
  id `8b60b6b6…bf6583`; `/api/results` matches `results/metrics.json`.
- [x] `data/demo/` and `*.npz` remain gitignored; `git ls-files` shows no data/model files and no
  secrets in the tracked tree.
- [x] `results/metrics.json` present (7,770 bytes); docs consistent: `RUNBOOK.md`, `README.md`
  Environment, `app/README.md`, `config/contract.md` describe the actual bundle. Known residual doc
  drift (non-blocking, not edited in B10 so the spec history stays intact): `docs/demo/DESIGN.md`
  §API example still shows `source_gloss` on `/api/take` (server follows ruling R2 and omits it),
  and `README.md` Day-1 checklist items S1/U1 are historical scaffold notes contradicted by the
  Environment section above them.
- [x] Known blockers resolved: B8 blockers 1–2 fixed by B9 and re-verified here. Unresolved minor
  items: no live-browser run (tool blocked); laptop latency target unmeasured; no idle corpus;
  preview frames use full-clip linspace rather than crop.
- [x] **Freeze timestamp: 21 Dec 2026, 15:20 IST** (well before the 22:00 IST freeze target), after
  the two rehearsals and 16/16 test runs. **No git commit was made by B10** — the working tree is
  uncommitted (`git status --short` in §8); do not claim a commit hash.

## 8. `git status --short` at freeze (21 Dec 2026 15:19 IST)

```
 M .gitignore
 M README.md
 M app/README.md
 M config/contract.md
?? RUNBOOK.md
?? app/__init__.py
?? app/replay.py
?? app/server.py
?? app/speech_path.py
?? app/ui/
?? docs/demo/
?? pipeline/hands_v1.py
?? results/
?? scripts/build_demo.py
?? scripts/stage_demo.py
?? tests/test_demo_app.py
```

No `data/demo/`, `*.npz`, credentials or raw H5 files appear in the status. (`results/` is new and
untracked; it contains only `metrics.json` and the rehearsal/test logs listed in §6.)
