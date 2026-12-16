# Topic 8 · A college document counter in 20 days

**What the room should see:** A clerk asks “Do you have your student ID?” The student watches a fluent signer ask that question, signs **NO** once, and sees “No” for confirmation. The clerk asks for a different document. An unrelated movement produces **Unsure — try again or type**, not a guess. No internet, no hidden operator, no automatic decision about a student.

**Scope:** one college office, document enquiries, private student demonstration. One selected message out; one isolated gloss (a label for a sign) back per turn. A whole filmed message may contain several signs. We retrieve that performance intact; we neither construct ISL sentences nor read continuous signing. English first. Hindi is optional only with its own tests. No clinic, fees workflow, lip reading or avatar.[1][5]

**Read next:** [TEAM.md](TEAM.md) assigns each day. [GUIDELINES.md](GUIDELINES.md) defines permission, splits, scoring and the release checks. [RISKS.md](RISKS.md) gives stop decisions. Day 1 means kickoff. All counts and thresholds below are **targets**, not results. Paths for build artifacts are proposed, not existing files.

## Why this build differs from the earlier page demo

- The repo is a source catalogue, not a trained counter. The **85/100** in the status note is a feasibility judgment about a capstone, not accuracy. The README's roughly 40 signs are a longer-term ambition.[3][5]
- On **2026-12-13** the team inspected three studio clips, got glosses and avatar rotations for two text inputs, and got Hello back for the lab's own Hello clip. No unseen signer, readable avatar or student app was established. The dated log is the evidence, not a live quota reading.[2][4]
- The checked `assets/words.json` had **2,002 titles**. **fee, receipt, form, admission, queue, cash** were absent as exact titles, not absent from ISL. Matching titles convey no reuse rights. Filming just those six would not license the rest or yield natural counter messages. Replace the earlier page-first plan with **our own six messages and a separate recognition corpus**. No bulk dataset request, no server dependency.[2][7][8]

## Freeze this small contract first

```text
[Speak / type] → [local Whisper or text] → [one intent or unsure] → [clerk confirms] → [approved clip + caption + replay]
[Start sign]   → [3 s webcam window]     → [MediaPipe + local model] → [one gloss or unsure] → [confirm / retry / type]
```

Use one laptop, one local Python process and one browser screen on localhost. Preload models and clips. Keep the two paths independent: never restrict the model to the anticipated answer. No video stitching, cloud service, general-purpose language model or new dataset required. The reusable ideas are keypoints over time and speech-to-playback, not vendor labels or weights.[6][9]

| Proposed intent ID | Meaning to film, not an ISL script | Example next turn, not a forced answer |
|---|---|---|
| `NEED_HELP` | Do you need help? | YES / NO |
| `HAVE_ID` | Do you have your student ID? | YES / NO |
| `SHOW_ID` | Please show your student ID. | WAIT / HELP |
| `SHOW_DOCUMENT` | Please show the document. | WHICH / WAIT |
| `RETURN_TOMORROW` | Please come back tomorrow. | TOMORROW / WHY |
| `WAIT_HERE` | Please wait here. | THANK_YOU / HOW_LONG |

**Candidate reply labels (12):** YES, NO, WAIT, HELP, WHICH, TOMORROW, WHY, THANK_YOU, HOW_LONG, TODAY, WHERE, DOCUMENT. These English handles are not instructions for how to sign. The fluent lead must verify each as one local, visually distinguishable sign; replace multi-sign or ambiguous candidates before freezing. Use the whole face and body in playback. If the recognition features miss a necessary facial contrast, change the vocabulary, not the meaning. Aim for **12**, allow **12–20** only if booked coverage supports every label by Day 2. Never add labels mid-test.

| Owner → consumer | Deliverable and invariant |
|---|---|
| L → S, U | `config/intents.json`: stable ID, display text, language-specific approved aliases, local clip ID, approval status. Only approved clips resolve. No names, paths to personal storage or releases in Git. |
| L → M, E | `config/signs.json`: ordered labels, meanings, accepted variants and exclusions. Private `manifest.csv` links each take to signer, session, parent and split. The playback performer is not a test signer. |
| S, M → U | Each adapter returns `turn_id, status, label_id, score, reason, elapsed_ms, version`. Status is `candidate`, `unsure` or `error`; only candidates have a label. Score can be null. Ignore stale turn IDs; never retain the previous result after failure. |
| E → P | `protocol.md`, a locked split digest, private trial rows, aggregate `results.md`, rights check and a pass/fail sheet. No raw media in the submission unless separately cleared. |

P = delivery, L = language & capture, S = speech, M = landmark model, U = user interface, E = independent evaluation. At each gate P records **pass / reduced scope / stop**, evidence and owner. Failed lanes take the fallback below; independent work continues. Never borrow a test signer to save a deadline.

## Phase 1 · Days 1–2 · Secure the people and freeze the task

**Lead L with P and E.** Risk: a full team but nobody qualified to sign or review. Settle this before collecting a single take.

| Day | Work and handoff |
|---|---|
| Day 1 | P fixes the counter, laptop and demo audience. L contacts a Deaf ISL partner, college accessibility office and interpreter/trainer network; book paid or otherwise agreed participation, access support and backups. E drafts consent, retention, split and scoring rules. S/M/U agree on the adapter and fake, visibly labelled UI fixtures. |
| Day 2 | L and fluent partner rehearse the meanings, choose variants, approve the six messages and K labels. E reserves signer IDs, test speakers and blind readers before capture. P signs the versioned contract, data budget and route decision. |

**Gate A — before recording:** six reviewed intents, K ≥ 12 reviewed signs, site clearance, approved accessible consent process, named custodian and confirmed appointments for **4 train + 1 validation + 2 unseen test signers**, a permitted playback performer (may be a training signer) and **2 independent Deaf ISL viewers** not involved in scripting. Obtain individual opt-in before each use. If bookings or rights are uncertain, start the reduced route now; Day 4 is the last full-route decision.

## Phase 2 · Days 3–6 · Prove one exchange, then film

**Lead L with S/U; M checks the camera.** Risk: unusable framing or a clip that means something else. Pilot before repeating.

| Day | Work and handoff |
|---|---|
| Day 3 | Film one cleared message and pilot three signs plus idle and unrelated gestures with a training signer. Run one typed intent → approved playback; extract both hands and upper-body landmarks on the demo laptop. Record framing, lighting, motion and missing tracks. |
| Day 4 | Have the language partner review the pilot; correct framing or meanings. S runs local Whisper → alias table → confirm → one clip, plus one refusal. U adds replay, retry, cancel and typing. P closes Gate A or declares the narrower deliverable. |
| Day 5 | L films the remaining messages as complete natural performances; review and caption each. Start randomized session A for train/validation with negative trials. E keeps the final readers and test signers away from development. |
| Day 6 | Finish session A. S loads all six mappings and rejection cases. U exercises the offline player. M exports one reproducible feature batch with masks. L verifies every clip ID and permitted use. |

**Gate B — before scaling:** 6/6 permitted, language-reviewed local clips play and replay offline; all six canonical strings route correctly; all six missing-title probes reject; at least one real microphone turn works; session A has four takes per label and ten trials of each negative type per development signer. Missing files and no hands produce no positive answer. If a clip fails, disable that intent until replaced; never pad the count with dictionary videos.

## Phase 3 · Days 7–12 · Train and lock both directions

**Lead M with E and S.** Risk: memorizing people or background. E owns the split and sees the final data first.

| Day | Work and handoff |
|---|---|
| Day 7 | Begin session B on a different day with changed clothing, lighting or camera position; collect fresh idle and unknowns. M fits a nearest-centroid baseline on session A training data. S tests noisy speech and negation. |
| Day 8 | Finish B. L checks labels and missing consents; E audits identity, session, duplicate and parent overlaps. M freezes the shared live/offline extractor; U connects timed capture to the adapter. |
| Day 9 | Train a small temporal 1-D CNN on the team's MediaPipe sequences, K signs plus background. Score baseline and candidate on validation only. S compares exact-string lookup with approved aliases on development speech. |
| Day 10 | Review validation confusions, rejects and per-class counts. Correct training data issues with L, not with guesses. Tune rejection on validation only. Run a development-only blind review of the clips with someone other than the final viewers. |
| Day 11 | Run a clean offline rebuild and compare live versus saved predictions for the same permitted input. Test ambiguous speech, camera loss and idle windows. E finalizes the unseen prompts, predeclared exclusions and latency script. |
| Day 12 | M exports chosen model, baseline, ordered labels, extractor, masks, thresholds and versions. S freezes Whisper, aliases and clips. E seals the protocol and hashes. P records validation metrics and the actual claim allowed. |

**Gate C — before any final signer trial:** at K=12, **384 train + 96 validation known** and **160 train + 40 validation negatives**, zero split collisions, reloadable model, identical label decisions on ten replay checks. Validation target: **macro-F1 ≥ 0.80**, unknown false acceptance **<10%**, idle false acceptance **<5%**. This is a readiness check, not a final score. If no model qualifies, freeze the best documented prototype for a diagnostic test only; keep manual reply as default. No post-test threshold hunt.

## Phase 4 · Days 13–16 · Integrate and test unseen people

**Lead E for trials, U for integration.** Risk: tuning on the exam. E withholds predictions and feedback until all locked trials finish. Integration can change presentation, not inputs, scoring or prompts.

| Day | Work and handoff |
|---|---|
| Day 13 | E runs session A with both unseen signers on the locked capture path, without showing predictions. Keep coded trials sealed. U integrates speech, playback and sign adapters with development volunteers only. |
| Day 14 | U ships one offline screen on the target laptop, real devices and pinned assets. P runs three scripted exchanges and a deliberate refusal. E checks that the capture code and model match Day 12; no mocks in release mode. |
| Day 15 | E records unseen session B in changed conditions, runs the held-out speech set and obtains independent clip paraphrases without captions or prompts. Keep first answers; report retries separately. |
| Day 16 | E runs the locked baseline and candidate on the complete test set once, unseals results, computes the scorecard below and publishes counts plus confusions. M and S receive results only now. |

**Gate D — Day 14 integration:** three complete offline exchanges without restart; one unknown refused; replay, retry, type and reset work; denied mic or camera gives an explicit alternative. **Day 16 evidence:** every test row accounted for, all split checks pass, baseline beside model, no silent exclusions. Failed scorecard rows force the matching downgrade; the deadline does not move.

## Phase 5 · Days 17–20 · Verify the experience and present

**Lead P with E and U.** Risk: a good clip score hides a poor interaction. Test complete turns separately from the locked benchmark.

| Day | Work and handoff |
|---|---|
| Day 17 | With the two held-out signers, run five live counter scenarios each, after the formal test. Include replay, refusal and correction. Collect accessible feedback and timings. No training, prompting the right sign or folding these trials into the test score. |
| Day 18 | Rehearse with room noise, imperfect lighting, no network, missing devices and an absent asset. Measure latency on the event machine. Fix presentation or packaging only; isolate any behavior change as a new, untested version. |
| Day 19 | A non-builder launches from the runbook, twice from cold start. E reproduces the tables from saved predictions, checks slide claims and permissions. Prepare a clearly marked, separately cleared backup recording or text walkthrough. |
| Day 20 | Verify hashes and permissions, demonstrate a live success and a safe failure, show the actual counts and limits, hand over the offline bundle, instructions, credits and retention/deletion record. Answer “not measured” where applicable. |

**Gate E — release:** two clean offline starts, no restricted asset, no test leakage, scorecard signed by E and P, permitted clips approved by L, and a working fallback. Otherwise present only the passing subset. The system never approves documents or executes a transaction.

## Scorecard for the full claim

Use [GUIDELINES.md](GUIDELINES.md) for denominators. Every row is a proposed release criterion; a small participant pool supports a pilot claim only.

| Question | Pass on new people / event machine | If missed |
|---|---|---|
| Can the camera identify one sign? | K ≥ 12; known-trial macro-F1 ≥ 0.80 on two unseen signers. At K=12: 192 known trials, 16 per class. Report per-signer scores, baseline and reject rate. | Label camera experimental; manual replies first. |
| Can it decline? | Unknown accepts <10% (at most 3/40); authentic idle accepts <5% (at most 1/40). Both must pass separately. | No default camera suggestions; show the failure. |
| Can the clerk reach the right clip? | Before correction, ≥44/48 in-scope spoken turns correct and ≤1/20 out-of-scope turns mapped. Report by speaker; compare exact-match baseline. | Typed menu first; do not claim dependable speech. |
| Do the messages mean what we say? | Two independent Deaf ISL viewers each recover the core meaning of all six clips without text: 12/12, no polarity or time reversals. | Remove failed clips. Re-film and seek fresh blind review before restoring. |
| Is it usable in the room? | ≥8/10 complete live exchanges with at most one retry, no manual rescue or unresolved wrong answer. Report assisted completions separately. On ≥30 trials per direction, p95 ≤2 s sign-stop → result and ≤3 s speech-stop → candidate; confirm → first frame ≤1 s p95. | Report actual times; call it turn-based, not real-time, if slow. |

## If people or permission fall through

1. **Day 2 warning, Day 4 decision.** A fluent performer and playback rights but insufficient recognition signers: deliver the reviewed clip menu with Whisper, typed reply cards and optional consented research prototype. With fewer than two unseen test signers, no full signer-generalization claim. If only repeat sessions exist, label them **same signer, different session**.
2. **No display rights:** do not play, embed or ship those files. If recognition consent exists independently, show only the isolated-sign experiment plus text. For outbound reference, a human may open the [lab's public dictionary page](https://cs.rkmvu.ac.in/~isl/) separately and identify it as their work. Do not call its APIs.[2][4]
3. **No fluent ISL partner or no authorized sign material:** P immediately alerts the mentor. Deliver a speech/typing and refusal prototype with labelled placeholders, plus a separate public-page reference if available. This is **incomplete Topic 8**, not an ISL demonstration. Seek a scope decision, not an invented sign, avatar or covert switch to another topic.
4. **Late failure:** keep the last authorized working version, disable unproven branches, and show actual failed gates. A manual selection, replay or backup video must be identified as such. A withdrawal overrides every release gate.

## Sources

- [1] [resources/decision.md](../../resources/decision.md)
- [2] [resources/tested.md](../../resources/tested.md)
- [3] [resources/status.md](../../resources/status.md)
- [4] [resources/parts.md](../../resources/parts.md)
- [5] [README.md](../../README.md)
- [6] [STUDY.md](../../STUDY.md)
- [7] [resources/ask.md](../../resources/ask.md)
- [8] [resources/plan.md](../../resources/plan.md)
- [9] [CATALOG.md](../../CATALOG.md)
