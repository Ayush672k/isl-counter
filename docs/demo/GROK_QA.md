# Grok QA · B8 · 21 Dec 2026

**Verdict: FIXES REQUIRED**

Read-only review of `/home/ec2-user/workspace/isl-counter`. No app, model, data, threshold, or metric files were changed. `data/demo/model.npz` was overwritten with junk for one request and restored in a `finally` (SHA-256 `9c927c0827b044584fea8248026481696a600e6d66567a2ae366906e4503fa88` matched before and after). Browser smoke was not run: `browser_exec` is blocked in this unattended session. UI findings are from a full read of `app/ui/index.html`, `app/ui/demo.js`, and `app/ui/demo.css`, plus the bytes the server actually returned.

Interpreter used: Python 3.14.9, NumPy 2.5.5.

## Blockers

1. **Missing preview leaves the previous hand on the canvas.** `app/ui/demo.js:322-326` (the `else` of a failed `/api/take`) sets `currentFrames = null` and a status string, but does not clear the canvas. `clearRect` exists only in `drawFrame` (`demo.js:218`), the empty static-frame path (`demo.js:252`), and Reset (`demo.js:428`). `DESIGN.md:84` says a missing preview is 404 and the canvas is hidden.
   - Repro: open `/`, Replay A (`example_id` `r168`, `GET /api/take/r168` → 200, 32 frames drawn), then **Missing hands — fault test**. `GET /api/take/fault-no-hands` is 404 (confirmed). `POST /api/sign` `{"take_id":"fault-no-hands"}` is 200 `unsure` / `no_hands` / null score / null gloss (confirmed), so the status ends as “Unsure — try again or type” and the gloss text is cleared. The last r168 frame stays on the canvas, so the fault beat still shows a hand.
   - Minimum fix: on take 404, `clearRect` the canvas and clear the static-frame text before showing Unsure. Do not change the sign result.

2. **Evidence strip says the dev split was not measured.** `app/ui/demo.js:466` (initial copy in `app/ui/index.html:94`) always sets “dev (used to pick thresholds a,b): not measured (dev metrics not in comparison results)”. That is false. `results/metrics.json` `dev` is 8/52 correct, macro-F1 0.2107, 0/12 unknown accepted, thresholds `a=0.5`, `b=0.2`. “not measured” is the sentinel for unavailable fields (`idle_n`, and the degraded `/api/results` warning).
   - The comparison headline itself is right: live `GET /api/results` returned correct 2/58, unsure 56, macro-F1 0.05, unknown accepted 0/11, `idle_n` null, p95 6.927356822416186, split text “comparison (sealed; scored once after freeze)”, and no `dev` object. The response does not contain `69/81`, `50/81`, `0.21`, or `0.2107`. Keeping dev scores out of the headline matches `tests/test_demo_app.py` (`assertNotIn "0.2107"`, `assertNotIn '"dev"'`).
   - Minimum fix: change the dev line so it does not say “not measured”. State that dev was used only to pick thresholds and is not the comparison headline. Do not copy dev F1 into the headline fields, and do not change thresholds, centroids, or metrics.

## What was run

- Independent audit script over all 294 manifest entries and NPZ files (not the staging audit’s own report).
- `python3 -m unittest tests.test_demo_app -v` → **16 tests, 1.567s, OK**.
- Two simultaneous `python3 -m app.server --host 127.0.0.1` processes (ports 36603 and 41811). `ss` showed both bound to `127.0.0.1` only. Both `/api/health` responses were `ready: true`. Both were stopped.
- A third server on `127.0.0.1:8877` for the UI byte checks; stopped afterward.
- Replay of every dev take and every comparison take through `app.replay.replay_take` against `dev_preds.csv` (64) and `preds.csv` (69).
- Crop recomputed with `pipeline.hands_v1.extract_xyz_features` for all 294 tracks.
- Corrupt `model.npz` while a server was running (restored).

## Checks that passed

### Data

- Manifest counts match disk: planned 324, fetched 703, schema_ok 703, hand_gate_pass 294, usable_npz 294, failures 432 (409 hand-gate T/neither, 23 cell), NPZ bytes 16,504,320. 294 files, 0 missing, 0 extra, 0 byte mismatches.
- Array SHA-256 of `xyz` matched the manifest for all 294. Source H5 SHA-256 under `data/demo/raw_cache/` matched `file_sha256` for all 294.
- Every array is float32 `(T, 2, 21, 3)`.
- Splits: train 161 users 001–009, dev 64 users 010–012, comparison 69 users 013–015. Cross-split collisions of user, session parent, source path, and array SHA: 0.
- Crop-then-resample (R1): manifest `crop_span` is inclusive `[first, last]`. Recomputed hands-v1 crop matched all 294. Features are length 4224 and L2-normalized. Neither-hand fraction on usable tracks is 0.3448–0.6992 (gate is `< 0.70`). `pipeline/features.py` is not on this path.
- Word map is the ten names only. No Paper, DOCUMENT, or HOW_LONG tracks. Unknown glosses are Please, Teacher (dev, 12) and What, Yesterday (comparison, 11); `label_id` is null in the manifest and `UNKNOWN` in the prediction CSVs.
- K = 10. Train users per class are 8 or 9 (YES and THANK_YOU, TOMORROW, WHERE have 8; User007 has no YES). Fault takes are not in `preds.csv` or the comparison counts.
- `git check-ignore` ignores `data/demo/` (`.gitignore:27-28` also ignores `*.npz`). `git ls-files` shows no `data/demo` and no `*.npz`. `docs/demo/CLEARANCE.md` is present (revision `bf1fc5a65ce5ccccdd25eba01f55558db2ccbf32`, before-fetch academic-use record).

### Model and metrics

- `model.npz` loads with `allow_pickle=False`. Keys: `labels`, `centroids` `(10, 4224)`, `a=0.5`, `b=0.2`, `build_id`.
- Build id `8b60b6b6d174a4d5bff4f85a94aaca2c8de93958d053a3faad49f11e08bf6583` matches a fresh manifest recompute (`app.server._manifest_build_id`), `model.npz`, `data/demo/results.json`, and `results/metrics.json`.
- Thresholds: `scripts/build_demo.py:200-217` keeps only dev grid cells with zero UNKNOWN accepts, then maximizes `(macro_f1, correct, b, a)`. Tied cells at 0.2107 / 8 correct / `b=0.2` select `a=0.5`. Model file is written (`build_demo.py:244-253`) before comparison scoring (`:258` onward).
- Dev replay: 8 known correct, 0/12 UNKNOWN accepted. Comparison replay: 2 known correct, 56 unsure on knowns, 0/11 UNKNOWN accepted. Status and candidate label/score matched the frozen CSVs (unsure rows store the word `unsure` in `pred_label` while replay returns `label_id: null`; that is the CSV convention, not a mismatch). `test_sign_full_dev_parity_including_unknown` also passed.
- First correct accepted known dev take by id is `r168` HELP. `/api/health` `example_id` is `r168`.

### API (live)

- `GET /api/health`: ready true, mode `typed-replay`, approved_clips 0, supported length 10, takes 65 = 64 `kind:dev` + `fault-no-hands`. No train id `r001`, no comparison id `r226`. Six prompts match `config/intents.json`. `Cache-Control: no-store`.
- `GET /`: 200, CSP `default-src 'self'; connect-src 'self'; object-src 'none'`, no-store.
- `/demo.js` and `/demo.css`: 200, correct content types, no-store.
- `POST /api/ask` for all six prompt strings: 200 `candidate`, matching label, `reason: clip_missing`, `clip_url: null`. Alias `Need any help!` → `NEED_HELP`. `Which document?` → `unsure` / `ambiguous_intent` / null label, caption, score.
- Malformed JSON and `turn_id: 0`: 400 with the seven keys `turn_id, status, label_id, score, reason, elapsed_ms, version` (`bad_request`). Body over 4096 bytes: **413** `{"error":"too large"}` (one key). That matches `tests/test_demo_app.py` and is not a blocker; DESIGN caps the body at 4 KiB and does not require a seven-key 400 for size.
- `POST /api/sign` `r168`: 200 candidate HELP, reason ok, score 0.24939571990641718 (margin), `source_gloss` `Help`. Fault: 200 unsure / no_hands / null score / null gloss. Unknown id, train `r001`, comparison `r226`: 400 `bad_request` with the sign keys including `source_gloss: null` (eight keys: the seven contract keys plus gloss).
- `GET /api/take/r168`: 200, keys only `frames` and `take_id`, 32×2 slots, 42 null slots, shared bbox origin (0, 0) with the long side at 1 (ymax 1, xmax ~0.47). No `source_gloss`. Train, comparison, fault, and unknown takes: 404 `{"error":"not found"}`.
- `GET /api/results`: comparison headline as above. Dev scores are not in this body (see blocker 2).
- `/clips/foo.mp4`, traversal (`/clips/../secret.mp4`, encoded `..`), `/data/demo/`, `/data/demo/manifest.json`, `/app/ui/`, `/config/intents.json`, `/api/take/`: 404, no directory listing.
- Corrupt model: health `ready: false` (no traceback), sign 503 `device_error` with null label, score, and gloss, results nulls rather than zeros, ask still 200 candidate. Missing results and a missing track are also covered by the unittest (503, captions still work).

### UI (static; browser blocked)

- Header: “College document counter · Offline · Recorded hands”. Badge uses `ready` / `degraded`. Supported line is `K/12`. Open renders ten names plus `DOCUMENT (typed-only)` and `HOW_LONG (typed-only)` (`demo.js:477-494`).
- Six chips come from health prompts. `demo.css:29` appends ` · Caption only` via `::after`. Clip line is “Caption only · no approved video”.
- Ask candidate vs unmatched uses `textContent`. Unmatched sets the tag “Typed, not recognized” (`demo.js:171`). Confirm copies that caption only.
- Replay shows `Gloss: <label>?` only on `candidate`, margin only then (`demo.js:334-345`). Dataset gloss is a separate line after the decision. Fault sign clears `lastGloss` and would not reuse the previous gloss string (canvas is blocker 1).
- Evidence comparison fields are filled from `/api/results`. `similarity_min` / `margin_min` are labelled as minima, not as fitted `a,b`. Warnings include “VM timing != laptop target; p95 is local replay only”. Reset clears inputs, caption, video, gloss, margin, canvas, pending turns, and last gloss, and does not call the server. `turn_id` is checked on ask and sign; a 5 s abort surfaces “Replay unavailable — retry or type” (`DESIGN.md:75`). Animation steps return when `turn` ≠ `state.turnId`.
- No `innerHTML`. No `getUserMedia`, `mediaDevices`, `SpeechRecognition`, `http://`, `https://`, or `cdn.` in the three UI files. `button:focus-visible` outline is in `demo.css:25`. `aria-live` on the status region and the student caption. Reduced motion draws one static frame.

### Docs and scope

- `RUNBOOK.md` matches the live bundle: command, `127.0.0.1:8765`, K=10, r168, a/b, 2/58, 0/11, dev labelled as threshold-fitting, p95 called a VM time. `README.md` Environment, `app/README.md`, and `config/contract.md` no longer tell the operator to pip-install MediaPipe/Whisper or open a camera for this demo.
- D2 fixes that landed: crop-then-resample in `pipeline/hands_v1.py:90-108`; no gloss on `/api/take`; comparison-only `/api/results`; gitignore before the tracked tree; real K=10; Paper not mapped.

## Nice-to-haves (not blockers)

- Preview frames (`app/server.py:420`) linspace the full clip, not the crop. Recognition uses the crop. r168’s preview has 42/64 null slots, so the 3 s drawing is sparse. Cropping the preview would match what the model saw; it is not required by the wire contract.
- The strip does not itself say “hands-only adapter, not live-path parity” or the academic-use boundary. Those are in `RUNBOOK.md` and `docs/demo/CLEARANCE.md`. The on-screen warnings do include the VM-versus-laptop line, and the header says Offline / Recorded hands. The UI does not claim a webcam or a licence.
- `DESIGN.md:81-83` still shows `source_gloss` on `/api/take`. The server follows ruling R2 and omits it. `README.md` Day-1 checklist still mentions Whisper and a camera; the Environment section above it says not to.
- Sign error bodies have eight keys because `source_gloss` is always present (null on error). The unittest requires that. Input focus ring is only styled for `button:focus-visible`.

## D2 items rechecked

| D2 fix | Result |
|---|---|
| Crop, then resample; report real K | Pass (294/294 crop match, K=10) |
| Pin interpreters; no 96-D / camera for the demo | Pass for RUNBOOK, README Environment, app README, contract |
| No gloss on the preview | Pass on the API; canvas not cleared on 404 (blocker 1) |
| Comparison-only strip; no 69/81, 50/81, 0.21 | Headline pass; dev line falsely says not measured (blocker 2) |
| Gitignore `data/demo/` and `*.npz` | Pass |
