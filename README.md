# Ishara

Samsung Innovation Campus capstone, **Topic 8 · AI Sign Language Communication Assistant**.

Ishara is the campus desk. A student asks in their own words. The question stays on screen, and a 3D guide signs the reply. It can sign basic words for now. The student answers on camera or by typing, confirms it, and the conversation stays on this device.

**Live desk:** [open Ishara](https://ip-172-31-10-244.tail37baa4.ts.net:8448/)

## Film

<video src="https://github.com/Ayush672k/isl-counter/raw/feature/conversation-view/docs/demo/Ishara-capstone.mp4" poster="https://github.com/Ayush672k/isl-counter/raw/feature/conversation-view/docs/demo/signing.jpg" width="100%" controls playsinline></video>

Fifty-five seconds. The guide signs the question, the student replies on camera, and the desk stays on this device.

![The guide signs the question](docs/demo/signing.jpg)

![The student replies on camera](docs/demo/camera.jpg)

![The desk](docs/demo/desk.png)

Drag the guide to turn it. Tap to pause. Hands moves in on the sign. Reply with camera reads a gesture, then waits for confirmation.

## Run

```bash
python3 -m app.server      # http://127.0.0.1:8765/
```

The guide is a WebGL 2 mesh adapted from Microsoft Rocketbox (Female Adult 01, MIT). See `app/conversation/Rocketbox.txt`.

## Project record

The build plan, advisor notes and offline workbench (`/lab`) are below and in `docs/advisor/`.

## Read in this order

1. `docs/advisor/PLAN.md` — the 20-day, five-phase build with hard gates (Day 4 scope decision).
2. `docs/advisor/GUIDELINES.md` — the rules: consent, signer-disjoint splits, scoring, claims.
3. `docs/advisor/TEAM.md` — 20 seats, six lanes, daily handoffs, Day 1–14 grid.
4. `docs/advisor/RISKS.md` — ranked stop list with owners.
5. `docs/advisor/FULL-ISL.md` — honest verdict on full live translation + staged path beyond 20 days.
6. `resources/` — the research ledger from before the plan (status.md, tested.md, decision.md …).
7. `CATALOG.md`, `STUDY.md` — sign datasets and code to study (catalog only; nothing shipped).
8. `vendor/` — shallow clones of other people's repos for study only (gitignored, not redistributed).

## Repository map

| Path | What lives there | Committed? |
|---|---|---|
| `config/` | Frozen contract: `intents.json` (clerk messages), `signs.json` (basic recognition labels), `contract.md` (adapter JSON) | yes |
| `pipeline/` | Shared code: `splits.py` (manifest rules + Gate C checks), `metrics.py` (macro-F1 + reject rates), `extract.py` (landmark contract) | yes |
| `app/` | Offline demo app: typed/branching caption matcher + recorded-hand replay (`app/server.py`, `app/replay.py`, `app/ui/`), plus `app/assets/` for cleared clips | yes |
| `scripts/` | Capture, annotation and build drivers | yes |
| `tests/` | Stdlib smoke tests of the scaffold | yes |
| `data/raw/` | Private takes and consent records — never committed | ignored |
| `data/processed/` | Manifests, feature batches, split files (only `.gitkeep` committed) | ignored |
| `data/interim/` | Scratch features/audio | ignored |
| `models/` | Trained weights and exports (ignored; pin versions in `models/README.md`) | note only |
| `build/` | Offline release bundle | ignored |
| `docs/advisor/` | The master plan and guidelines | yes |
| `docs/design/` | Architecture and setup notes | yes |
| `docs/visuals/`, `docs/team/` | Poster, walkthrough, team brief PDF (superseded by `docs/advisor/TEAM.md`) | yes |
| `docs/inbox/`, `docs/ledgers/` | Research notes and API ledger dumps | yes |

## Environment (start here)

See `RUNBOOK.md` for the one-time browser asset and word model builds (Node and NumPy).
On the staged machine, from the repo root:

```bash
python3 -m app.server      # http://127.0.0.1:8765/
python3 -m unittest tests.test_demo_app -v
```

See `docs/demo/DESIGN.md` for the demo specification and `RUNBOOK.md` for the 2-minute script,
interpreter note and offline checks.

Historical scaffold note (not the demo runtime): earlier planning assumed
`python3 -m pip install -r requirements.txt` for MediaPipe, OpenCV, Pillow and local Whisper, and a
live-camera check (`import cv2, mediapipe`). Those packages are **not** installed or needed for the
offline workbench. The new camera runs MediaPipe in the browser, not Python.

## First-day checklist (from PLAN.md Day 1)

- [ ] P1: name all 20 seats against `docs/advisor/TEAM.md`; fix the college office and exam audience.
- [ ] L1/L2: book the fluent ISL partner, accessibility office and local Deaf association; fill the appointment grid with separate train, validation, test and blind-reader slots.
- [ ] L3: draft per-use consent (record, train, display, backup) and withdrawal/deletion procedure.
- [ ] S1: pick the local Whisper size for the target laptop; prove a no-network start with an approved sample.
- [ ] M1/M2/M3: build a synthetic shape-only landmark fixture and a nearest-centroid baseline; mark it **non-evidence**.
- [ ] U1: draw the two-turn screen (clerk message → playback; camera start/stop → gloss or Unsure).
- [ ] E1/E2: adopt the split policy in `pipeline/splits.py` and open the incident log.
- [ ] P1: put **Gate A** on the board — nothing is recorded before the reviewed intents, the reviewed signs and cleared permissions.

## Ground rules (do not violate — see `docs/advisor/GUIDELINES.md`)

- **Consent first.** No filming and no clips in the repo until cleared per use: record, train, display, backup.
- **Signer-disjoint splits.** A signer is in exactly one of train / validation / test. Test signers never appear in development. `pipeline/splits.py` rejects violations.
- **Never invent a sign.** The fluent ISL lead verifies every label and every message; the six missing dictionary words (fee, receipt, form, admission, queue, cash) are handled only by a fluent signer, never faked.
- **Label every claim.** Results are TARGET until measured; a paper's number is never quoted as ours.
- **Zero calls to the lab's dictionary API** from build/runtime code (10-call daily cap, permissions reserved). Their pages are a separately credited demo only.
- **"Unsure" is a real output.** No default guess, no previous result kept after a failure.
- **Stop recording on any request.** Withdrawal beats completing the exchange.

## Commands

```bash
python3 -m app.server                   # conversation: /, offline workbench: /lab
python3 -m unittest tests.test_demo_app -v   # demo contract/integration tests (stdlib, offline)
python3 tests/test_scaffold.py          # run scaffold smoke tests (stdlib only)
python3 pipeline/splits.py              # validate data/processed/manifest.csv + Gate C counts
python3 pipeline/extract.py             # dump the landmark extractor shape contract
python3 pipeline/metrics.py preds.csv   # macro-F1 + IDLE/UNKNOWN reject rates from predictions
```

This repo is the plan, the reading list and the local clones. It does not store datasets
(INCLUDE alone is 56.8 GB). `vendor/` is gitignored. Our notes are the markdown files.
