# Ishara · two-way campus desk

Open `/` on localhost or the existing private HTTPS route. Do not expose the academic
assets publicly. Ask **Do you need help today?** and watch the Help and Today cues.
Use **Hands** for a close-up or drag the timeline to pause on a specific pose. Switch
speed without losing your place. With reduced motion, press Play to start the full cue.
Choose **Reply with camera → Turn on camera**. Hold a thumbs-up for a second, check
the proposed Yes, then choose **Show reply**. A thumbs-down, open palm and upward
index finger map to No, Wait and I have a question. These are agreed shortcuts, not ISL.
The brackets show tracking, and the bar fills as the highlighted shortcut is held.
Camera suggestions are never sent automatically. Typing is always available.

For the separate **ISL word · Beta** route, use the Word guide, then open the camera,
pick ISL word, select left-handed mirroring if appropriate, turn on the camera and tap
Start signing. Make a single sign during the countdown's
capture window. The input supports ten words, not sentences. It can abstain or be wrong;
live accuracy has not been measured. The animated hand cues use ISL500 development
landmarks projected on an illustrated character, not a verified signer or full translation.
ID and document are pictures only. Other unmatched text stays readable as a caption.

**Privacy:** Use with permission. No recording or upload of camera frames or landmarks.
Closing the dialog, hiding the tab, accepting a suggestion or hitting the timeout stops the
camera. History stays in memory in the tab. Browser speech recognition is optional and may
use the browser vendor's service; do not use it for sensitive questions. Read aloud needs
a local English voice. For an offline demonstration use typed questions only.

## One-time build on an authorized machine

With `data/demo/` already staged, Python 3 + NumPy and modern Node installed:

```bash
python3 -m scripts.stage_browser       # fetch/check pinned MediaPipe + DM Sans, build time only
python3 -m scripts.build_conversation  # generate local cues + separate in-browser model
python3 -m unittest discover -s tests
node tests/conversation.mjs
node tests/motion.mjs
python3 -m app.server                  # http://127.0.0.1:8765/
```

Both builders write to gitignored `build/conversation/`. Do not commit those files.
The motion builder suppresses isolated hand reversals, smooths dev tracks and exports
projected coordinates and finger drawing order. The arms, resting hands and transitions
are illustrated. The word recognizer rejects stationary input; quick shortcuts still use
held poses. Mirroring is a coordinate transform, not validation on left-handed people.
The separate classifier averages normalized hand shape, bone directions, wrist motion
and second-hand presence across five temporal bins. It uses training tracks only for
centroids, with thresholds selected on development examples. On those same examples:
33 known suggestions correct, 19 known abstentions, 0 wrong known, 12 other-word
abstentions. These are calibration checks, not an independent accuracy result. No
comparison tracks were used or rescored; `/api/results` belongs to `/lab` only.

## Original offline ISL counter workbench (21 Dec 2026)

One laptop, one local process, one browser screen on `127.0.0.1`. No network, no camera, no mic.
The demo shows **typed clerk captions** plus **recorded hand-landmark replay**, not live translation.

## Start (one command)

From the repo root:

```bash
python3 -m app.server
```

Then open **http://127.0.0.1:8765/lab** in a browser on the same machine.
The server binds `127.0.0.1` only and serves `/`, `/demo.js`, `/demo.css` plus the JSON API.
Use `--port <n>` if 8765 is busy (`python3 -m app.server --port 8877`).

## Interpreter note (pinned)

- Use the host **`python3` = Python 3.14.9 with NumPy 2.5.5** for the server, replay and tests.
- `/usr/bin/python3.9` is for **H5 staging only** (`scripts/stage_demo.py`); never run the app/tests with it.
- Do **not** `pip install -r requirements.txt` for this demo. `requirements.txt` (MediaPipe/OpenCV/
  Whisper) is historical scaffold material; the demo runtime is stdlib + NumPy only: no Flask, Torch,
  OpenCV, MediaPipe, Whisper or h5py.
- No network calls at runtime. `data/demo/` and `*.npz` are gitignored; display/use scope is recorded
  in `docs/demo/CLEARANCE.md` (closed academic use, no redistribution).

## 2-minute demo script

Setup: start the server, open http://127.0.0.1:8765/, confirm header badge `ready`, supported
`10/12`, and the limits line (10 trainable names; `DOCUMENT` and `HOW_LONG` marked **typed-only**).

1. **0–20 s · Clerk caption.** Type “Do you need help?” or click one of the six example chips
   (all six are labelled **Caption only**). Send → preview shows the matched wording. Confirm shows
   the large English caption to the student. There is no approved signer video yet: `clip_url` is
   `null`, `reason` is `clip_missing`, and the page says “Caption only · no approved video”.
2. **20–50 s · Student replay A.** Click **Replay A — selected example**. This is dev take `r168`
   (gloss `HELP`), the first correct accepted known dev take by ID, explicitly a curated example.
   The canvas animates the two landmark hand slots for ~3 s (normalized time, not original speed);
   Pause/Replay are available, and reduced-motion users get a static frame. If accepted, the gloss
   is shown as a question (`Gloss: HELP?`) with its cosine margin; **Source gloss: Help** is revealed
   separately after the decision. **Confirm gloss** copies only the gloss (no inferred sentence).
3. **50–85 s · Recovery.** Enter a new clerk question, e.g. “Please show the document.”, Confirm.
   Click **Missing hands — fault test**. Result is **Unsure — try again or type** (`reason: no_hands`);
   the previous gloss is cleared and never reused. Click **Retry (open take list)** to pick another
   real dev take (other-word trials are included). For typed recovery, type “Which document?” and
   Confirm: it is not a configured intent, so it is shown as typed-only, tagged “Typed, not recognized”.
4. **85–120 s · Evidence.** Expand the Evidence strip. It shows the sealed comparison headline from
   `/api/results`: correct/all, abstentions, macro-F1, other-word (UNKNOWN) false accepts, sample
   counts, partitions and p95 local replay timing. Unavailable fields read “not measured” (never zero).
   The dev split is labelled **used to pick thresholds a,b** and is not mixed into the headline.
   The judge may try any dev take from the take list.
5. **Reset.** Reset clears conversation, media, inputs, pending requests and the last gloss in the
   page. It is local only (there is no server session; `/api/reset` is 404). Evidence remains.

## Actual bundle numbers (frozen 21 Dec 2026)

- Build id: `8b60b6b6d174a4d5bff4f85a94aaca2c8de93958d053a3faad49f11e08bf6583` (matches manifest-derived
  hash, `model.npz`, `results.json` and `results/metrics.json`).
- Supported **K = 10** labels: `HELP, NO, THANK_YOU, TODAY, TOMORROW, WAIT, WHERE, WHICH, WHY, YES`.
  `DOCUMENT` and `HOW_LONG` are typed-only; no Paper→DOCUMENT substitution.
- Takes exposed: 64 dev takes + synthetic `fault-no-hands` (no train/comparison previews).
- Fitted thresholds: `a = 0.5`, `b = 0.2` (chosen on dev only; comparison scored once after freeze).
- Sealed comparison headline: 2/58 correct, 56 abstentions (`unsure`), macro-F1 0.05,
  0/11 UNKNOWN accepted, `idle_n` not measured. Dev (used to pick thresholds): 8/52 correct,
  macro-F1 0.2107, 0/12 unknown accepted. p95 local replay 6.93 ms (VM; not laptop target).

## Offline checks

```bash
# runtime interpreter + packages (no flask, torch, cv2, mediapipe, h5py)
python3 --version
uv pip list --python "$(which python3)"

# run the full contract/integration suite against a real server subprocess (free port, offline)
python3 -m unittest tests.test_demo_app -v

# optional historical scaffold smoke test (stdlib only, no data)
python3 -m unittest discover -s tests -p 'test_scaffold.py' -v

# static sanity: no external URLs / mic / camera APIs in UI assets
grep -nE 'https?://|getUserMedia|mediaDevices|MediaRecorder|SpeechRecognition|microphone|cdn' \
  app/ui/index.html app/ui/demo.js app/ui/demo.css || echo "no external/mic/camera references"

# live process smoke (with the server running on 8765)
curl -s http://127.0.0.1:8765/api/health
curl -s http://127.0.0.1:8765/api/results
```

`/api/health.ready` must be `true`, `supported` length must be 10, `takes` must contain exactly the
64 dev takes + `{"take_id":"fault-no-hands","kind":"fault"}`, and `/api/results` must carry the
comparison headline above. If `/api/health.ready` is `false`, replay is disabled and `/api/sign`
returns 503 `device_error`; captions/typed replies still work and `/api/results` returns nulls with
warning `not measured` instead of stale or zero-filled numbers.

## Known limitations (do not overclaim)

- Closed-set **10-class** centroid model (`hands-v1`, 32×132 = 4224-D) over only ~15–18 training
  vectors per class from users 001–009; it is not general ISL, continuous signing or a product
  accuracy result. Comparison accuracy is 2/58 known correct (3.4%); reject rate is 96.6%.
- Only recorded **dev** landmark tracks are replayed (projected 2D preview, shared bounding box);
  no RGB video is stored or shown, and no live signer clips are approved (`approval: pending`).
- Clerk side is **typed text/chips only**; there is no microphone, camera, ASR, MediaPipe, Whisper,
  live interpreter or webcam recognition in this build.
- `DOCUMENT` and `HOW_LONG` are typed-only; `UNKNOWN` words are not trained; no IDLE corpus exists.
- `p95_ms = 6.93 ms` is nearest-rank over 30 local replay decisions on this VM (disk load through
  decision, excluding animation). It is **not** a laptop live-latency measurement and does not
  establish the ≤2 s laptop target.
- Comparison split (users 013–015) was scored once after freeze; dev (010–012) was used to pick
  thresholds. No threshold, centroid or metric was tuned after scoring.
- Data-use scope is the closed academic demo recorded in `docs/demo/CLEARANCE.md`; it is not a
  redistribution licence. If display clearance is challenged, suppress geometry (captions only).
