# ISL Counter | 21 Dec 2026 · offline academic replay

**Decision:** show a clerk caption and a student’s recorded hand tracks, not a live interpreter.
Use one CPU process, no camera, no external requests. The labels are a menu of basic words, not a coverage claim.
This is a build specification. Commands below define interfaces to implement, not existing executables.

## Two minutes on one screen

- **0–20 s · Clerk.** Header: “College document counter · Offline · Recorded hands”. Show supported K/12
  and a persistent Evidence strip. Type “Do you need help?” or choose one of six example chips. Send.
  Preview the matched wording; Confirm shows the large English caption on the student side.
  All six `config/intents.json` entries are pending with null clip IDs: show “Caption only · no approved video”.
- **20–50 s · Student.** Choose “Replay A — selected example”. Animate the two hand slots on a canvas
  for 3 s (time-normalized, not original speed); offer Pause/Replay and a static frame for reduced motion.
  Show the computed gloss as a question, e.g. “HELP?” only if actually returned. Reveal dataset gloss
  separately after prediction. Confirm copies just the gloss to the clerk; no inferred sentence.
  A is the first correct accepted known dev take by ID, preferably HELP, explicitly a curated illustration.
  If none qualifies use the first dev take, show the actual failure, and confirm typed text instead.
- **50–85 s · Recovery.** New question “Please show the document.” Confirm. Choose “Missing hands —
  fault test”. Show **Unsure — try again or type**, never the last gloss. Retry opens the real take list
  (including other-word trials). Type “Which document?” → edit → Confirm, tagged “Typed, not recognized”.
- **85–120 s · Evidence.** Expand the strip: compare correct/all, abstentions, macro-F1 and other-word
  false accepts with counts, user partitions, threshold and limitations. Let the judge try any dev take,
  not just A. Reset clears the conversation, media, inputs and pending requests; evidence remains.

## Runtime and ownership boundaries

- From repo root `python3 -m app.server` → `http://127.0.0.1:8765/`. `app/server.py` uses stdlib
  `ThreadingHTTPServer` + `BaseHTTPRequestHandler`, read-only assets, no directory serving. Host check:
  `uv pip list --python "$(which python3)"` shows NumPy 2.5.5 on Python 3.14.9, no Flask, Torch or h5py.
  Stay stdlib + NumPy. Bare `pip` here targets a different Python; use `/usr/bin/python3.9` **only**
  for H5 conversion (its `-m pip list` shows h5py 3.14.0 and NumPy 2.0.2). No GPU, model download or Colab.
- `app/ui/index.html`, `app/ui/demo.js`, `app/ui/demo.css`: keyboard controls, visible focus, text status
  in an aria-live region, no CDN. CSP `default-src 'self'; connect-src 'self'; object-src 'none'`.
  No analytics, saved text or request-body logs. Use textContent, not HTML injection. All state in tab memory.
- `app/speech_path.py`: typed text or a final transcript from **verified local** dictation goes through
  the same matcher. Ship typing/chips; only enable mic if an installed offline recognizer and weights
  pass a disconnected test. Never use remote-capable browser ASR. Denial/failure clears preview → type.
  Casefold, replace punctuation with spaces, collapse whitespace; exact whole-string match on normalized
  `text` or `aliases` across distinct intent IDs. Zero/multiple → unsure, no fuzzy/substring fallback.
  Only serve a regular allow-listed `app/assets/clips/<clip_id>.mp4` for `approval == "approved"` and a
  safe nonempty ID. Missing/blocked/failed playback keeps the current caption and removes the video.
- `app/replay.py`: resolve opaque ID → local NPZ → validate → hands features → centroid scores → refusal
  or gloss. No lookup of expected labels during scoring. Same pure functions for build, evaluation and HTTP.
  `pipeline/extract.py:126–131` and `pipeline/features.py:88–125` require 300-D body+hands and shoulders;
  H5 has only hands (`docs/advisor/ASTRA_NEXT_PLAN.md:9`). **Do not invent shoulders**, call the 96-D
  extractor on H5, or change `config/extract.json`. This separate replay adapter is not live-path parity.

## Wire contract (illustrative JSON, not benchmark output)

`GET /` serves the page. Only explicit UI assets and approved `/clips/<clip_id>.mp4` otherwise.
JSON UTF-8, no-store. POST bodies ≤4 KiB; positive integer turn_id, text 1–240 trimmed chars or known take_id.
Increment ID on every submission, retry and reset; clear old prediction immediately, abort pending work,
ignore mismatched replies and stale animation/media callbacks. Confirm/Type/Retry/Reset are local actions.
Keep the confirmed prompt as context while answering; discard both sides on a new clerk turn.

`POST /api/ask` → 200 (valid match even without a clip; `reason:ok` and local URL if playable):
```json
{"turn_id":1,"text":"Do you need help?"}
{"turn_id":1,"status":"candidate","label_id":"NEED_HELP","score":null,"reason":"clip_missing","elapsed_ms":1,"version":"speech-v0","caption":"Do you need help?","clip_url":null}
```
Unmatched: same envelope, `status:"unsure"`, `reason:"ambiguous_intent"`, null label, caption, URL and score.

`POST /api/sign` → 200 (candidate, then example refusal):
```json
{"turn_id":2,"take_id":"r017"}
{"turn_id":2,"status":"candidate","label_id":"HELP","score":0.21,"reason":"ok","elapsed_ms":4,"version":"sign-v0"}
{"turn_id":4,"take_id":"fault-no-hands"}
{"turn_id":4,"status":"unsure","label_id":null,"score":null,"reason":"no_hands","elapsed_ms":1,"version":"sign-v0"}
```
`elapsed_ms` = rounded monotonic handler duration through decision, excludes UI. Score = cosine margin, not
probability; keep on `low_confidence` only if computed. Missing hand observations → `no_hands`, T<20 →
`short_capture`. Absent/corrupt file or unavailable model → 503 `error/device_error`; bad JSON/ID → 400
same error shape (echo valid ID, else 0). Always include seven contract keys, null label and score on error.
On HTTP failure/timeout (5 s) clear result, show “Replay unavailable — retry or type”. No server session.

`GET /api/health` → 200, populate arrays from config/manifest (abbreviated degraded example):
```json
{"version":"demo-v1","ready":false,"mode":"typed-replay","approved_clips":0,"prompts":[{"id":"NEED_HELP","text":"Do you need help?"}],"supported":[],"takes":[],"example_id":null,"warnings":["model unavailable"]}
```
`takes` entries `{"take_id":"r017","kind":"dev"}` or `kind:"fault"`. `GET /api/take/r017` →
`{"frames":[],"source_gloss":"Help"}` where populated frames are 32 × 2 slots × 21 normalized XY pairs
(null slot if missing); reveal truth only after decision. Fetch alongside sign; no truth in sign request.
Use one shared XY bounding box per take, preserve aspect. Missing preview → 404, hide canvas, allow typing.

`GET /api/results` → 200, degraded example; null means unavailable, never replace with zero:
```json
{"version":"demo-v1","build_id":null,"source":"ISL500","split":"historical comparison","supported":[],"train_n":null,"dev_n":null,"known_n":null,"correct":null,"unsure_n":null,"macro_f1":null,"unknown_n":null,"unknown_accepted":null,"idle_n":null,"margin_min":null,"similarity_min":null,"p95_ms":null,"warnings":["not measured"]}
```
Healthy response uses actual counts, label ID array, fitted cutoffs and measured replay timing. `ready` needs
matching manifest/model/results build IDs and real replay files. On mismatch disable replay and suppress stale
numbers; captions and typed replies still work. Never serve training files, manifests or arbitrary paths.

## Small real-data build (finish staging by 17:30 IST)

Assume closed academic use only. Lead records permission for local training, storage and projected landmark
display before use; the dataset specifies research/academic use, not a blanket redistribution licence.[1]
Keep `data/demo/` explicitly gitignored, no uploads, no RGB, dictionary API or private filming. If display
uncleared, suppress geometry; if use uncleared, manual mode only and mark recognition incomplete.

1. Pin `ISL500/ISL-DATA` revision `bf1fc5a65ce5ccccdd25eba01f55558db2ccbf32`. Use the two mapping URLs
   below, union distinct last-two-component paths, **not** their person-dependent partitions.[2][3]
   Match `ISL_DATA_USER(0[01][0-9])/([A-Za-z]+)__session([0-9]+)__clip([0-9]+)\.h5` in full, users 001–015.
   Fetch via `https://huggingface.co/datasets/ISL500/ISL-DATA/resolve/{revision}/Landmarks/MediaPipe/{path}`.
   Both CSVs fetched during design; all chosen words appeared. Inventory is not usable-track evidence.
2. Exact source → config: `Yes→YES`, `No→NO`, `Wait→WAIT`, `Help→HELP`, `Which→WHICH`, `Tomorrow→TOMORROW`,
   `Why→WHY`, `Thankyou→THANK_YOU`, `Today→TODAY`, `Where→WHERE`. `DOCUMENT` and `HOW_LONG` are typed only;
   no Paper substitution. Show unsupported items as such, never train on their names or infer them from intent.
3. Sort per user/word by SHA-256 of UTF-8 relative path above. First two per cell: 300 known targets.
   User001–009 train, 010–012 dev, 013–015 historical comparison only (previously inspected, not blind;
   `scripts/isl500_baselines.py:28–30`). Add two per user/word for dev Please, Teacher and comparison What,
   Yesterday as UNKNOWN only: 324 total planned. No idle corpus. Never tune on comparison users.
4. **Fetch core first:** rank one Yes, No, Help for every user plus Please for dev and What for comparison
   (51 targets). Two concurrent streams, 20 s timeout, two retries with backoff, honor Retry-After, cache
   completed files. At 16:30 if full set unlikely by 17:00 lock core only, before model inspection. Reuse
   verified local cache offline. If core incomplete, report gaps; no invented tracks, no replacing failures
   with easier examples. Total source outage → caption/manual demonstration plus actual alias checks only,
   explicitly incomplete, no sign metrics. Fault fixtures never count as evidence.
5. `scripts/stage_demo.py` (3.9-compatible) checks `intermediate` float `(T,2,21,3)` and inspects training
   samples for slot order, coordinate ranges and missing encoding before batch conversion. Stop on incompatible
   schema. Keep slots in source order, no left/right claims. Write `data/demo/tracks/<opaque_id>.npz` key
   `xyz` float32; `manifest.json` with revision, mode, take_id, source path, user, user/session parent, split,
   source gloss, label_id, file and array SHA-256, failures. Refuse cross-split user/parent/array collisions.
   Audit IDs and digests, not just filenames. Keep comparison inputs sealed from fitting and example selection.

## CPU fit, refusal and evidence

- For `hands-v1`, reject nonfinite or wrong-shaped arrays. Slot valid when nonzero and wrist–middle MCP
  span (points 0,9, XYZ Euclidean) >1e−6. Fewer than 20 frames or ≥70% frames with neither slot → unsure.
  Resample the entire clip at 32 rounded linspace indices. Each slot: 21 wrist-relative XYZ vectors divided
  by its median valid palm span, wrist XY displacement from its first valid wrist divided by same span,
  one presence bit. Missing slot all zeros. Concatenate to 32×132, flatten, L2 normalize; zero norm refuses.
- L2-normalize the mean of valid training vectors per label. Require ≥2 distinct usable training users per
  class and ≥2 supported classes; otherwise disable deficient classes/model. Keep dropped target trials as
  misses in planned-set counts, report actual K. Dot product with centroids; best similarity s, margin m
  over runner-up. Accept iff s≥a and m≥b and m>0, otherwise unsure. No filename, user or prompt features.
- Grid a in {0,.25,.5,.75,1}, b in {0,.025,.05,.1,.2,2.1}. On dev only maximize known macro-F1 subject
  to zero UNKNOWN accepts, break ties by higher correct count then larger b then larger a. Include rejects.
  No valid dev unknowns or no correct accepted knowns → refusal only. Save `model.npz` (labels, centroids,
  a,b,build_id; `allow_pickle=False`), freeze, then score comparison once. Never loosen gates for the show.
- `scripts/build_demo.py` writes `data/demo/results.json`, `preds.csv` (comparison only, columns per
  `pipeline/metrics.py:3`), and dev predictions separately. Use `score_rows`, known unsure = miss; show
  correct/all planned known, known unsure, macro-F1, per-label support, UNKNOWN accepted/total, IDLE unmeasured.
  If any file/error prevents complete scoring, show missing counts and withhold affected metrics, not a
  filtered success rate. `build_id` hashes manifest + feature/model settings + code version. `p95_ms` is
  nearest-rank over 30 timed local replay decisions cycling dev IDs, disk load through decision, not live latency.

```sh
# From repo root, after clearance; use --mode core instead if staging deadline trips
/usr/bin/python3.9 -m scripts.stage_demo --mode full --out data/demo
OPENBLAS_NUM_THREADS=1 python3 -m scripts.build_demo --root data/demo
python3 pipeline/metrics.py data/demo/preds.csv
python3 -m app.server
```

## Proposed build cards · IST, 21 Dec · demo-lead dispatches after design review

| ID | Owner | Slot · duration | Needs | Done when |
|---|---|---|---|---|
| B1 | demo-lead | 14:15–14:35 · 20m | D2 | Log rights, scope, ignore paths, lock interfaces and interpreter checks |
| B2 | demo-beam | 14:35–17:15 · 160m | B1 | Stage core then full, verify splits, schema, hashes and failure ledger |
| B3 | demo-lead | 14:35–16:05 · 90m | B1 | Server, alias matcher, clip guard, degraded API and contract tests |
| B4 | demo-lead | 16:05–17:45 · 100m | B3 | One-screen UI, canvas, recovery, stale guards, evidence strip |
| B5 | demo-beam | 17:15–18:45 · 90m | B2 | Replay module, fit/freeze, comparison CSV, results and timing |
| B6 | demo-lead | 18:45–19:30 · 45m | B4,B5 | Integrate actual bundle, run all six prompts and replay parity, write RUNBOOK.md |
| B7 | demo-grok | 19:30–20:30 · 60m | B6 | Audit leakage, metrics, no external traffic, bad files, reset race and two offline starts |
| B8 | demo-lead | 20:30–21:40 · 70m | B7 | Fix blockers, rerun checks, rehearse twice, record results.md and freeze by 22:00 |

Release checks: 10/10 replay status/label parity against frozen dev predictions, 30 laptop turns with separate
stop→display p95 target ≤2 s excluding animation, no stale gloss or unapproved media. Record misses, don't
substitute VM timing for laptop results. No claim of live ASR, webcam recognition, fluent approval, general
ISL, continuous translation, robust unknown rejection, independent blind accuracy or passing product gates.
No reuse of `docs/advisor/ASTRA_GPU_RESULTS.md` scores as tonight’s evidence.

## Sources

[1] https://huggingface.co/datasets/ISL500/ISL-DATA/raw/bf1fc5a65ce5ccccdd25eba01f55558db2ccbf32/README.md — ISL-DATA: research terms and mapping files
[2] https://huggingface.co/datasets/ISL500/ISL-DATA/resolve/bf1fc5a65ce5ccccdd25eba01f55558db2ccbf32/MappingFiles/PersonDependentTrain.csv
[3] https://huggingface.co/datasets/ISL500/ISL-DATA/resolve/bf1fc5a65ce5ccccdd25eba01f55558db2ccbf32/MappingFiles/PersonDependentTest.csv
