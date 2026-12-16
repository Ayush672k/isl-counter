# Worker rules · Topic 8

Read [PLAN.md](PLAN.md) for the scope and [TEAM.md](TEAM.md) for owners. These rules apply to people, automated workers and generated code. If a task conflicts with consent, test isolation or the agreed vocabulary, **stop that task and notify its lead**. Never quietly substitute another dataset, service or claim.

## 1. Work in small, checkable pieces

- Take one ticket: `owner · input version · allowed paths · expected behavior · failure case · check · recipient`. Only P changes shared interfaces; only L plus a fluent partner approve language. Refer conflicts to them rather than guessing.
- First write a failing example, then implement the smallest change. Return changed paths, exact run command, environment, observed output, failed checks and remaining uncertainty. A notebook screenshot, mock or proposed number is not a passing test.
- Keep fixtures obvious and out of the release. Models may suggest text aliases, not certify ISL, sign consent, recruit participants, upload recordings or contact a provider independently. Never give a model participant data, private paths or credentials.
- Do not change someone else's lane, `vendor/`, test manifests or the scope to fix a local failure. Do not download entire corpora. Consult `vendor/INCLUDE/README.md`, `vendor/sl-hwgat/readme.md` and `vendor/speech-to-isl/README.md` for ideas, not turnkey code or rights.[4][6]

## 2. Rights and privacy come before capture

**L owns permission; E may block release.** Use adult volunteers, accessible explanations in their preferred language, a clear audience and a way to decline or withdraw. Obtain site permission and follow college review requirements. Use mock transactions, blank cards and fictional details. Never request real IDs, payment details or roll numbers.

| Use | Required proof before use |
|---|---|
| Film, record audio, derive landmarks | Document specific consent, purpose, storage, access, retention deadline, withdrawal route and approved site. Confirm before the session. Allow breaks and stopping without penalty. |
| Model training vs held-out evaluation | Separate allowed uses for collection, features, training, testing, model retention and who may see raw takes. Test-only does not mean training. |
| Local playback, examiner screening, backup video, public upload | Check each separately, including distribution of app bundles and slides. A private showing is not permission to publish. Default to **no** for any missing grant. |
| Third-party source | Record explicit rights for the exact material and intended use. Licence of code, model weights, videos and metadata may differ. No reply or missing licence is not permission.[7][9] |

Keep signed forms and the ID key separate from an access-controlled, encrypted media store outside Git. Restrict developers to approved development data; keep test material with E. Pseudonymous landmarks are still sensitive. No public drives, hosted notebooks, cloud transcription, chat attachments or identifiable logs. `.gitignore` is not access control. Inspect staged files and the release archive. Use random filenames, not names or labels.

At the counter show camera/mic state; activate only for an explicit turn. Clear buffers, transcript and prior output on reset, timeout or cancellation. No recordings by default. Use a separately consented research mode for evaluation. On withdrawal stop use, quarantine affected IDs and derivatives, involve the custodian in deletion/retraining or retirement, invalidate affected reports and log closure. E checks deletion of working copies and backups against the agreed date.

## 3. Rights and quota for the external demos

- **Budget for this build: zero calls.** The dated record says **10 calls/day per endpoint**. On **2026-12-13**, `islp/generate` used **2/10**, `islr/recognise` used **1/10**: three calls total that date. The counters show **used**, not remaining. Neither a reset time nor today's allowance can be inferred. The test log says to stop.[2][3]
- No automated checks, retries, polling, class-wide experiments, quota workarounds, CI or runtime calls. If the owner later authorizes a separate study, one P custodian must first check terms and visible counters, reserve a request in a shared dated per-endpoint ledger, record outcome and usage, count failures conservatively and stop on uncertainty, errors or limit. No participant uploads. An exception is never required for the demo.
- The [public dictionary](https://cs.rkmvu.ac.in/~isl/) and [recognition](https://cs.rkmvu.ac.in/~isl/islr/) and [generation](https://cs.rkmvu.ac.in/~isl/islp/) pages are external references. Link to the page, not its MP4s. No scraping, hotlinking, embedding, caching, screen-recording or redistributing restricted files. The footer reserves rights; public `assets/words.json` metadata is not a media licence.[2][4]
- Three inspected clips and one self-clip recognition do not establish accuracy. Avatar rotations were returned, not rendered and validated. Keep avatars outside the product. Only a separate, licensed, blind readability study with independent Deaf ISL viewers could justify reconsideration; never label animation as filmed signing.[1][2]

## 4. Meaning and behavior

**Outbound:** record a fluent person's complete natural message, chosen for meaning, not English word order. Keep face, both hands, torso, non-manual cues and full motion visible; use steady, even lighting and a plain background. No word concatenation, fingerspelling as a hidden workaround, synthesized signs or ASL labels. Let the performer correct the prompt. Have L and a fluent reviewer check the actual exported cut and caption.

**Speech:** push-to-talk → local Whisper transcription → normalize case, whitespace and punctuation only → exact approved phrase/alias match → show candidate and editable transcript → confirm to play. Preserve negation, date and question distinctions. Silence, conflicting intents, absent clip, unsupported language or no unique match means `unsure` or `error`, never nearest word. Test “I do not have an ID” against `HAVE_ID`, “not tomorrow” against `RETURN_TOMORROW`, and **fee, receipt, form, admission, queue, cash** as unsupported inputs. The six were missing titles in the checked list; “Feet” is not “fee”.[2]

**Inbound:** visible countdown, one three-second sign window, then stop. Allow a fresh attempt. Keep camera orientation consistent; mirror only the preview, never silently flip training clips. Never infer a sign from clerk intent, signer ID, prompt order, filename, session, clothing or background. No always-on recognition. No speech synthesis or transaction before explicit confirmation. No previous answer on a failed turn.

## 5. Capture and split protocol

**E assigns people before L records anything.** One person, one stable code across days and roles. Use four training signers, one separate validation signer and two completely unseen test signers. Test signers cannot appear in pilots, playback, training, threshold selection, rehearsals or development reviews. Use different people for final blind reading and scripting. If the pool is smaller, follow the reduced route in [PLAN.md](PLAN.md); never rename repeats as new people.

1. Private manifest fields: `take_id, signer_id, session_id, parent_recording_id, content_hash, split, kind, label_id, variant, device, condition, consent_ref, review_state, exclusion_reason`. Include the source ID on every derivative. No identity key in this manifest. Share aggregate counts with the team.
2. Each signer attends two sessions on different days. Randomize order, balance conditions across classes and remove visible prompt cards. Per session: four fresh performances of each approved sign, ten genuine idle windows (waiting, reading, resting) and ten unknown gestures (handling a bag, adjusting glasses, unrelated signs confirmed outside K). Include moving hands and confusable out-of-set signs, not just empty frames. Reserve unseen unknown gesture families for E. No repeated file copies.
3. At K=12 expect **544 train, 136 validation, 272 test trials** including negatives. Test = 192 known + 40 unknown + 40 idle. For other K compute each person's count as `2 × (4K + 20)`; report actual support. Break sessions into blocks to avoid fatigue. The numbers are budgets, not permission to pressure participants.
4. Before feature fitting, E asserts pairwise disjoint signer IDs, globally unique session groups, parent recordings and content hashes across train/validation/test. Check near-duplicates and multi-camera siblings by parent and provenance. Never split frames, sliding windows, crops, alternate angles, augmentations or re-encodes from the same recording. No random frame or random clip split. A session-only holdout is not signer-disjoint.
5. Predeclare invalid acquisition (e.g. unreadable file or incorrect prompt verified blind to predictions). Log every reason and count; recollect only under that rule and consent. **Tracking loss, hard signs, model timeouts and low scores are not exclusions.** Count them and report technical failures separately. Unresolved labels go to the fluent reviewer, not a model. No post-result relabelling or selective retakes.

## 6. Recognition contract and freeze

- One shared extractor for saved and live inputs. Start with MediaPipe left/right hands plus shoulders, elbows and wrists. Keep hand shape, position relative to torso, direction and timing. Center on shoulder midpoint, scale by shoulder width, keep explicit missing-point masks and resample to 32 time steps. Reject unreliable tracks rather than hallucinating motion. Version the landmark order, handedness, scale safeguards and mask rule.
- Fit learned transforms on training only. Baseline: nearest training class centroid on flattened normalized sequences with a validation distance cutoff. Candidate: small temporal 1-D CNN, pooled features, K sign outputs plus background learned from training-only negatives. No test data in normalization, augmentation, early stopping, class selection or calibration.
- **`unsure` is a real output**, not a positive sign. Return it for no hands, invalid tracking, predicted background, a low top score or a small top-two margin. On validation, choose cutoffs satisfying both false-accept limits, then maximize known macro-F1; break ties in favor of fewer unknown accepts. If none pass, mark failed. A score is not a calibrated probability of correctness.
- E freezes vocabulary, split digest, preprocessing, seed, package versions, device, weights, thresholds, test protocol, speech settings and clip hashes on Day 12. Store one reproducible command per step. E runs the locked system and baseline once on the same test trials. No interim feedback. A change after seeing results needs **fresh unseen people** for a new independent claim. Keep the first result.

## 7. Score the first attempt, before correction

Store a private row per planned trial: pseudonymous actor, trial ID, truth, condition, first predicted label or refusal, failure reason, version, timestamps, retries and final disposition. Never use the prediction as truth. Reconcile rows to planned counts before scoring. Technical errors on negatives are not evidence of successful refusal: list them separately and withhold a passing rejection claim until the trial set is complete and functioning.

| Measure | Exact rule |
|---|---|
| Known-sign macro-F1 | On known trials only, for each of the fixed K labels compute `2TP / (2TP + FP + FN)` and average equally. Wrong known prediction = FN for truth and FP for prediction. `unsure`, errors and timeouts on knowns = FN. Never drop rejects or include background as a Kth sign. Zero predicted positives gives zero F1 for a supported sign. Missing truth support invalidates a full-K claim. |
| Rejection | Unknown FAR = unknown gesture trials outputting **any** known label / all unknown trials. Idle FAR uses only idle trials. Count before confirmation. Report both as fractions and percentages; never pool them. Also show known reject rate, errors and a confusion table with unknown/idle rows and unsure/error columns. |
| Reliability | Report pooled and per-signer macro-F1, per-class support, precision, recall, F1 and both baselines alongside their candidates. Include split counts, conditions and failure examples. Two test signers are a pilot, not a population estimate. Don't treat correlated frames as independent samples. |
| Speech routing | Four speakers absent from development, two fresh renderings of each of six supported intents per speaker (48), plus five unsupported/ambiguous turns each (20). Include noise, silence and negation. Compare canonical-text-only matching with approved aliases on the **same Whisper transcripts**. Score audio → correct first ID, not word error rate or corrected clicks. Report by language; a Hindi claim needs its own full set. |
| Clip meaning | Randomize six clips independently for each of two Deaf ISL viewers who have not seen the scripts. Hide captions, filenames, choices and prompts. Ask for the meaning in their preferred language; an independent fluent assessor uses a prewritten rubric for action, object, question/polarity and time. Record first paraphrases, disagreements and count correct per clip. No leading replays or coaching. |
| Live exchange | Five tasks per unseen signer after the locked benchmark. Success = intended clerk clip understood and intended isolated reply confirmed within one retry overall, no typed rescue, wrong final answer or coaching. Report first-pass, retry, assisted and failed counts. Test unknown refusal separately. |
| Latency | Use a monotonic clock on the event laptop. Time stop → visible candidate/refusal and confirm → first displayed video frame separately. For each segment sort ≥30 timings and use rank `ceil(0.95 × n)` (1-based); also report median, timeouts, cold starts and the separate three-second capture period. No hiding failed turns. |

**Small test for the evaluator before real data:** all known trials rejected must score zero macro-F1, not disappear. One accepted unknown among ten is exactly 10%, which **fails** a strict `<10%` gate. A split containing the same signer under two sessions must fail. Run these as fixtures, never release metrics.

## 8. Evidence and citations

Use one of the following tags beside every quantitative or qualitative claim, including slides and model summaries:

- **TARGET** — proposed gate in [PLAN.md](PLAN.md); no observed result yet.
- **OBSERVED EXTERNAL** — date, page, exact input type and output, observer and limitation. The dated Hello check was the lab's own studio sample, not our evaluation.[2]
- **AUTHOR-REPORTED** — author, title, year, stable URL/DOI, dataset, protocol, metric, table and licence in research notes only. **Never put someone else's accuracy on a slide.** Do not blend the differing FDMSE figures in the notes, promote feasibility estimates into metrics or quote human agreement as model quality.[3][4][6][9]
- **MEASURED HERE — validation / locked test / live pilot** — label the partition, model/build ID, baseline, sample and participant counts, numerator/denominator where applicable, conditions and link to reproducible aggregate output. State failed gates too.
- **NOT MEASURED / BLOCKED** — missing evidence, reason, owner and next check. Do not fill with a guess, a borrowed metric or a zero.

For every borrowed idea, dependency or asset, log `creator · title · URL/DOI · version/commit · access date · used for · licence/permission reference · required credit · modifications`. Cite next to the claim and include a credits list. Mark a search-only item “listed, not verified”; verify the original before reliance. E checks the exported slides against trial rows and the rights ledger; L verifies wording. P releases only the approved subset.

## Sources

- [1] [resources/decision.md](../../resources/decision.md)
- [2] [resources/tested.md](../../resources/tested.md)
- [3] [resources/status.md](../../resources/status.md)
- [4] [resources/parts.md](../../resources/parts.md)
- [6] [STUDY.md](../../STUDY.md)
- [7] [resources/ask.md](../../resources/ask.md)
- [9] [CATALOG.md](../../CATALOG.md)
