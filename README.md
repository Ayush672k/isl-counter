# ISL counter assistant

Samsung Innovation Campus capstone, **Topic 8 · AI Sign Language Communication Assistant**.
A **college document counter**: the clerk speaks one of six frozen messages, the app plays a
fluent signer's recorded performance; the student signs **one** of twelve signs, the app
shows the gloss with an explicit **Unsure — try again or type**. One laptop, offline, localhost.

This is **not** a general ISL translator and not continuous signing recognition. The advisor's
assessment of what "full live ISL" would take is in `docs/advisor/FULL-ISL.md`.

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
| `config/` | Frozen contract: `intents.json` (6 clerk messages), `signs.json` (12 recognition labels), `contract.md` (adapter JSON) | yes |
| `pipeline/` | Shared code: `splits.py` (manifest rules + Gate C checks), `metrics.py` (macro-F1 + reject rates), `extract.py` (landmark contract) | yes |
| `app/` | The single laptop application (speech → playback; webcam → gloss), plus `app/assets/` for cleared clips | yes |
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

```bash
# python deps — venv is ignored; pin exact versions in requirements.txt once chosen
python3 -m pip install -r requirements.txt   # mediapipe, opencv-python, numpy, pillow, local Whisper (CPU)

# check what the laptop has before promising anything
python3 -c "import cv2, numpy, mediapipe; print(cv2.__version__, mediapipe.__version__)"
```

`requirements.txt` is minimal and CPU-only: `numpy`, `opencv-python`, `pillow`, `mediapipe`,
`openai-whisper` (or `faster-whisper`). Nothing at runtime calls the network; Whisper runs a
local model file shipped in the offline bundle.

## First-day checklist (from PLAN.md Day 1)

- [ ] P1: name all 20 seats against `docs/advisor/TEAM.md`; fix the college office and exam audience.
- [ ] L1/L2: book the fluent ISL partner, accessibility office and local Deaf association; fill the appointment grid with separate train, validation, test and blind-reader slots.
- [ ] L3: draft per-use consent (record, train, display, backup) and withdrawal/deletion procedure.
- [ ] S1: pick the local Whisper size for the target laptop; prove a no-network start with an approved sample.
- [ ] M1/M2/M3: build a synthetic shape-only landmark fixture and a nearest-centroid baseline; mark it **non-evidence**.
- [ ] U1: draw the two-turn screen (clerk message → playback; camera start/stop → gloss or Unsure).
- [ ] E1/E2: adopt the split policy in `pipeline/splits.py` and open the incident log.
- [ ] P1: put **Gate A** on the board — nothing is recorded before six reviewed intents, twelve reviewed signs and cleared permissions.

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
python3 tests/test_scaffold.py          # run smoke tests (stdlib only)
python3 pipeline/splits.py              # validate data/processed/manifest.csv + Gate C counts
python3 pipeline/extract.py             # dump the landmark extractor shape contract
python3 pipeline/metrics.py preds.csv   # macro-F1 + IDLE/UNKNOWN reject rates from predictions
```

This repo is the plan, the reading list and the local clones. It does not store datasets
(INCLUDE alone is 56.8 GB). `vendor/` is gitignored. Our notes are the markdown files.
