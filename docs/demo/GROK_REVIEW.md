# Grok review · `docs/demo/DESIGN.md` · 21 Dec 2026, 14:05 IST

**Verdict: GO WITH FIXES**

Not a stop. Caption-only clerk path, exact-match refusal, stdlib server, and the ban on borrowing GPU scores are the right demo. Do not fit, and do not fetch, until the five items below are in the build cards. I did not rewrite the design.

Holding, rechecked this turn: worker `python3` is 3.14.9 / NumPy 2.5.5 with flask, torch, cv2, mediapipe, h5py all `ModuleNotFoundError`. `/usr/bin/python3` is 3.9.25 / NumPy 2.0.2 / h5py 3.14.0 / **cv2 5.0.0** (flask, torch, mediapipe absent). `free` 7.6Gi total, 4.6Gi available, swap already 755Mi; `nproc=2`; clock 14:03 IST. Both mapping CSVs HTTP 200, 86,760 `.h5` rows. Users outside 001–015: none. Every target and unknown cell has ≥2 regex paths (Thankyou min 3). Paper 144 paths; Document / HowLong / Thanks 0. Twelve SHA-first files all `intermediate` float32 `(T,2,21,3)` only, 14–35 KB. Six intents: `clip_id` null, `approval` pending (`config/intents.json:6–11`). Cites hold: `pipeline/extract.py:126–131`, `pipeline/features.py:88–125` and `:92`, `pipeline/metrics.py:3`, `docs/advisor/ASTRA_NEXT_PLAN.md:9`. `scripts/isl500_baselines.py:28–30` only names the user sets; "previously inspected" is `ASTRA_NEXT_PLAN.md:15`.

## Top 5 risks

1. **Resample keeps the empty frames.** High × high. `DESIGN.md:109` takes the first two SHA paths; `:129–132` linspaces the whole clip. Of 12 first-by-SHA files, 6 fail the design's own ≥70% neither-hand rule (User001 `Yes` 0.72, User015 `Where` 0.737). The 6 that pass still have a hand on only **9–12 of 32** samples (User001 `Help` 10/32, neither 0.665). Fix: walk the hash order until two files pass the hand gate; crop to that span; then resample. Owner: **design**.
2. **Three other docs tell the builder to do the wrong job.** High × high. `DESIGN.md:148–153` calls bare `python3`, which is 3.9+cv2 outside this venv. `README.md:45–48`, `app/README.md:6`, and `config/contract.md:12–13` still say pip-install MediaPipe/Whisper and open a camera. The D3 card still says train 96-D `pipeline/features.py`, which raises `bad_shape` on these arrays (`features.py:92`). Fix: pin absolute interpreters; every build card says no `requirements.txt`, no 96-D, no live camera. Owner: **design**.
3. **Dataset gloss arrives before the decision.** Medium × high. `DESIGN.md:81–83` puts `source_gloss` on `/api/take` and fetches it alongside `/api/sign`. Fix: frames only on the preview; gloss only in the sign response after status is chosen. Owner: **design**.
4. **The strip can show a tuned or borrowed number.** Medium × high. `DESIGN.md:22–23` and `:141–143` never bind the strip to the sealed comparison split. `docs/advisor/ASTRA_GPU_RESULTS.md:8` is 69/81 and 50/81 on another feature. `score: 0.21` at `DESIGN.md:67` is a fixture. Fix: `/api/results` is comparison-only or null; dev is "used to pick a,b"; do not read the GPU file. Owner: **design**.
5. **Nothing stops a landmark commit or an early fetch.** Medium × high. `.gitignore:25–31` ignores `data/raw` and `data/processed` only; `data/demo/` exists, is empty, and is not ignored; `*.npz` is not ignored. `DESIGN.md:98–99` requires a permission line first; D3's template starts with fetch. Fix: gitignore `data/demo/` before the first curl; no download until that line exists, else captions only. Owner: **build**.

## Claimed, not measured

- No macro-F1, correct/all, accept rate, or p95 for `hands-v1`. 300 / 324 / 51 are path counts, not usable tracks. The 6/12 reject rate is this 12-file sample, not a census.
- Laptop p95 ≤2 s (`DESIGN.md:169–171`) is a target. Do not substitute this VM. Files are ~30 KB, so a fast VM time is not evidence.
- `elapsed_ms` 1 and 4 and `score` 0.21 are fixtures (`DESIGN.md:49`).
- XY is not a unit square here (ymax 0.83–1.29). Clip to [0,1] and the hand is cut. The shared bounding box is required.

## Three improvements, no new scope

1. Always run the all-zero fault take in the 50–85 s beat, even when example A was accepted. Show the margin only on accepts, so a hit cannot look like a lookup.
2. Open already showing the ten trainable names, DOCUMENT and HOW_LONG marked typed-only, and all six chips "Caption only". The limit should be visible before the first click.
3. In the last minute, replay that gloss from a second dev user. If the frozen prediction is `unsure`, show the refusal. Do not hunt for a hit.

## Must not slip · 22:00 IST

- 3.14 venv for fit and server; `/usr/bin/python3.9` for H5 only. No flask, torch, mediapipe, whisper, opencv.
- Crop, then resample. Report the real K, even if recognition stays off.
- Evidence strip: comparison counts or "not measured". Never 69/81, 50/81, or 0.21.
- No gloss in the preview. No mic button. No CDN. Bind `127.0.0.1` only. Reset clears the last gloss.
- Gitignore before fetch. No Paper→DOCUMENT. Freeze on time even if the model is incomplete.
