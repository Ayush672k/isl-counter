# Layout and contracts · Day 0 setup

The advisor's `docs/advisor/PLAN.md` says paths for build artifacts were *proposed, not existing*.
This file fixes them. Nothing in `app/` exists yet — these are the contracts the lanes build against.

```
isl-counter/
├ config/
│  ├ intents.json      clerk messages (6)       owner L → S, U     frozen Day 2
│  ├ signs.json        recognition labels (12+) owner L → M, E     frozen Day 2
│  └ contract.md       adapter JSON                owner P2          frozen Day 8
├ pipeline/
│  ├ splits.py         manifest.csv rules, leakage checks, Gate C counts
│  ├ metrics.py        macro-F1 over K, IDLE/UNKNOWN false-accept rates
│  └ extract.py        landmark extractor shape contract (shared live + offline)
├ app/
│  ├ server.py         localhost HTTP app, serves one screen, no network calls
│  ├ speech_path.py    mic → local Whisper → alias table → candidate intent | unsure
│  ├ sign_path.py      "Start sign" → 3 s webcam window → MediaPipe → model → gloss | unsure
│  ├ ui/index.html     one screen: message playback · captions · camera · confirm/retry/type
│  └ assets/clips/     cleared message clips only (never unapproved or vendored footage)
├ scripts/
│  ├ capture.py        session A/B recording driver, take IDs, consent flags
│  ├ annotate.py       clip → manifest row (signer, session, parent, split)
│  └ bundle.py         build offline bundle + sha256 manifest
├ data/
│  ├ raw/              original takes (ignored)
│  ├ processed/        manifest.csv, features, split files (ignored except .gitkeep)
│  └ interim/          scratch
├ models/              weights (ignored) + README registry table
├ tests/               stdlib smoke tests (run without any install)
├ build/               offline release bundle (ignored)
└ docs/
   ├ advisor/          PLAN, GUIDELINES, TEAM, RISKS, FULL-ISL  (the master docs)
   ├ inbox/, ledgers/  research evidence
   ├ visuals/, team/   earlier poster, walkthrough, team-brief PDF
   └ design/           this file
```

## Contracts that must not drift

1. **Labels.** `config/signs.json` is the source of truth. `k_target` is 12; the advisor's Day 2
   stretch is 16 only if signer coverage is confirmed. No label is added mid-test.
2. **Intent text.** `config/intents.json` gives display text and approved aliases; clips only
   resolve when `approval == "approved"` and `clip_id` is set.
3. **Adapter JSON.** Every turn from either path is one object (see `config/contract.md`).
   `status` is `candidate | unsure | error`; only candidates carry `label_id`; stale `turn_id`s
   are ignored; a failure leaves no previous result on screen.
4. **Manifest schema.** `data/processed/manifest.csv` columns are defined in `pipeline/splits.py`:
   `take_id, clip_id, label_id, is_negative, signer_id, session, parent_recording, split,
   consent_status, approved_by, sha256, notes`.
5. **Splits.** Signers are disjoint across train / validation / test. Test signers never appear in
   development. The validator rejects any violation. Parents (one recording session) may not straddle test.
6. **Extractor shape.** `pipeline/extract.py` is the single source for frame count, feature dim,
   normalization and masks. The live capture code imports the same config — parity test Day 11.
7. **Gate C counts** (pre-flight for the locked test, at K=12 from PLAN.md): 384 train + 96
   validation known trials, 160 train + 40 validation negatives, four training signers minimum.
   `pipeline/splits.py` checks the counts from the manifest.

## What is deliberately absent on Day 0

- No trained model, no downloaded dataset, no whisper weights, no clips.
- No call to any dictionary API page (10-call daily cap; nothing to embed or hotlink).
- No avatar, no translation layer, no second language tests.

Those start only after Gate A (reviewed intents + signs + cleared permissions + appointments).
