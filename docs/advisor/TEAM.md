# Who does what · College document counter

**Twenty students are not twenty fluent signers.** Put names against the seats below at kickoff, not against the volunteer slots. Language authority comes from a fluent ISL partner, preferably a Deaf community member. The student liaison organizes the work; they cannot certify it simply by holding a title.

**First call on Day 1:** L1 and L2 approach the college accessibility office, a local Deaf association and ISL educators through approved channels. Explain the six-message private demonstration, recording rights, compensation/access support, opt-out and time commitments. Ask for co-design and interpretation support, not just people to imitate gestures. Get written permissions before capture. No worker or bot sends messages on the team's behalf without authorization.

| Separate bookings, not assumed headcount | Needed when | Protection |
|---|---|---|
| Fluent language partner and cleared on-screen performer | Review Days 1–2; pilot Day 3; filming Days 5–6; development review Day 10 | Performer may be a training signer with separate grants. Never a final viewer or test signer. Arrange a fluent assessor for blind scoring. |
| Four fluent training signers and one different validation signer | Sessions A and B on different days, Days 5–8 | Reserve breaks, backups and a second slot; no substitution across splits. |
| Two further fluent, unseen test signers | Days 13 and 15; live follow-up Day 17 | E controls appointments, prompts and files. No rehearsals, training, clip acting or preview of outcomes. |
| Two independent Deaf ISL viewers | Day 15 | No scripting, clips or answer lists beforehand. Obtain first interpretations without captions. |
| Four new English speakers | Day 15 | No earlier speech development or alias writing. Recruit outside that work. |

**If bookings or permissions slip:** P1 records the fallback on Day 2 and settles it by Day 4 using [PLAN.md](PLAN.md). Do not keep twenty people waiting for external access. Shift M to input-quality checks or a consented research prototype, U to manual reply cards, S to typed mapping, E to usability, rights and honest limits. No invented ISL.

## Reporting lines and Day 1 assignments

**20 seats: P 2 · L 5 · S 3 · M 4 · U 3 · E 3.** The first seat in each lane leads. Each member reports only to their lead. L1, S1, M1, U1 and E1 report to P1 (Ayush or named delegate); P2 reports to P1 and deputizes. No second steering committee. E1 controls test access independently of M; L1 and the fluent partner may veto content; E1 may veto a score or release. P1 may cut scope, not override either veto.

| Seat | Ongoing responsibility | Day 1: hand this over before close |
|---|---|---|
| P1 | Product owner and final decisions | Name all seats, fix the college document desk and exam audience, approve time/budget for partners and put Gate A on the board. |
| P2 | Integration owner and backup presenter | Reserve primary and spare laptop; post the shared adapter contract, build location, offline launch checklist and change log. |
| L1 | ISL liaison and language sign-off | Secure a co-design appointment, take the six meanings and candidate labels to the partner, flag any ambiguous signs. |
| L2 | Recruitment and access | Prepare approved outreach and a coded appointment grid with separate train, validation, test and reader slots; hand test scheduling to E1. |
| L3 | Consent and rights custodian | Draft accessible, per-use permission choices, withdrawal and deletion procedure; confirm site rules and restricted store with E1. |
| L4 | Recording director | Set up a quiet station, neutral background, lighting and arm-span framing; test with an empty scene, not unconsented people. |
| L5 | Annotation and media quality | Draft take IDs, variant notes, clip approval register and export checklist. Prepare randomized prompt blocks with E2. |
| S1 | Speech lead | Select a local Whisper configuration for the target laptop and document a no-network startup test using approved audio. |
| S2 | Intent routing | Draft six IDs, canonical text, aliases and negation conflicts with L1. Keep meaning and spelling separate. |
| S3 | Speech testing | Write development checks for silence, noisy speech, conflicting intents and all six missing titles. Hand only the test design to E3. |
| M1 | Recognition lead | Specify the training-only centroid baseline, small temporal CNN, rejection criteria and model export contract. |
| M2 | Landmark extraction | Specify landmark order, left/right convention, torso scale, time steps and missing masks. Agree camera format with U2. |
| M3 | Model training | Set up a reproducible development run and a shape-only synthetic fixture; mark it non-evidence. |
| M4 | Inference and refusal | Define `candidate`, `unsure`, `error` and reason codes with U1; write test cases for no hands, short capture and stale results. |
| U1 | Screen and interaction lead | Draw the two-turn screen with captions, replay, explicit confirmation, retry, type and reset; collect feedback from L1. |
| U2 | Device capture | Check laptop mic/camera permissions and visible start/stop controls without retaining data. List device-denied behavior for both paths. |
| U3 | Player and accessibility | Make a labelled non-sign fixture; test keyboard access, readable focus, caption space and missing-asset refusal. |
| E1 | Independent test steward | Assign pseudonymous split blocks, restrict access, reserve two unseen signer slots, define no-peeking policy and incident log. |
| E2 | Evaluation and leakage checks | Draft manifest validator, parent/session overlap tests, all-rejected macro-F1 fixture and separate idle/unknown denominators. |
| E3 | User study and evidence | Book independent readers and speakers via L2, prepare blind comprehension rubric, citation log and latency worksheet. |

## Daily operating rhythm

- **09:15 IST, asynchronous:** each member posts `seat | evidence from yesterday | one deliverable today → recipient | blocker + decision needed by`. Post only sanitized links or counts. Never send test clips, forms, contacts or hidden prompts to chat.
- **09:30, ten minutes:** P1 plus five lane leads only. Resolve access and data blockers first. One decision, one owner, one due time per issue. Members pair directly for handoffs. Provide accessible written notes and interpretation as requested.
- **17:30, fifteen minutes:** P2 runs the latest working slice on the exam machine. Each lead posts `green / blocked / reduced · artifact/version · check and actual result · tomorrow's dependency`. E reports trial completion only until unsealing, never scores. P1 records the gate decision and next owner.
- **Immediately, not at stand-up:** stop recording for a consent issue; stop scoring for leakage; disable wrong or unauthorized clips. Notify L1/E1 and P1. Unresolved technical blockers go to P2 the same day. One writer per shared file; P2 merges only after a second person reproduces the check.

## First two weeks · one handoff per lane per day

Each cell is a lane lead's end-of-day output. Keep training and integration moving with labelled fixtures while waiting for consent, never with unapproved footage. The full gates are in [PLAN.md](PLAN.md); the scoring contract is in [GUIDELINES.md](GUIDELINES.md).

| Day | P · delivery | L · language and capture | S · speech | M · recognition | U · screen | E · evaluation |
|---|---|---|---|---|---|---|
| Day 1 | Roster, counter, laptop | Recruitment grid and consent draft | Intent skeleton | Baseline and features spec | Two-turn mock | Split blocks and metric tests |
| Day 2 | Gate A, fallback status | Reviewed K labels, six meanings, appointments | Approved aliases v1 | Freeze input shape | Agree adapter fixtures | Seal roles, blind prompts and exclusions |
| Day 3 | Run pilot handoff | Cleared first clip and three-sign pilot | Route one typed intent | Check pilot masks | Play first approved clip | Audit pilot permissions and IDs |
| Day 4 | Close full/reduced decision | Correct pilot and confirm slots | Local Whisper plus refusal | Verify live extractor | Replay, retry, type, cancel | Check no-hands and unknown fixture |
| Day 5 | Track capacity and gaps | Film messages; begin A | Load approved IDs | Ingest training takes | Add captions and focus | Audit randomized session blocks |
| Day 6 | Gate B, offline slice | Finish A and clip checks | Six routes plus rejections | Feature batch and missingness | Offline player and asset failure | Publish A coverage and rights gaps |
| Day 7 | Protect second sessions | Begin B with changed conditions | Noise and negation tests | Train A baseline | Device fallback tests | Verify session separation |
| Day 8 | Resolve data shortfalls | End B; approve labels | Version development set | Lock shared extractor | Timed capture adapter | Sign development split audit |
| Day 9 | Check model handoff | Resolve flagged variants | Compare canonical vs aliases | Train CNN and baseline | Bind development predictions | Validate metrics from dev rows |
| Day 10 | Cut optional features | Independent development clip review | Resolve alias collisions | Tune validation rejection | Check refusal wording | Check thresholds and error counts |
| Day 11 | Clean offline rebuild | Confirm export rights | Replay held dev speech | Run parity tests | Device loss and reset | Lock final trial script and timing |
| Day 12 | Gate C and hashes | Freeze authorised assets | Freeze speech settings | Export chosen model and baseline | Freeze capture path | Seal protocol and test runner |
| Day 13 | Keep results embargoed | Provide access support through E | Bind frozen speech adapter | Support development inputs only | Connect both paths | Run unseen A; seal outputs |
| Day 14 | Gate D: live rehearsal | Verify captions on actual cuts | Verify local microphone | Check deployed hashes | Ship offline screen | Witness three exchanges and refusal |

## Days 15–20 · reduce the room, protect the evidence

- **Days 15–16:** E1 runs unseen B, E2 scores and audits predictions, E3 runs speech and blind reading with the assessor. L supports access; P handles logistics. Builders get no previews. E1 releases one aggregate scorecard with failures.
- **Days 17–18:** E3 leads live scenarios and timing; U2 tests unplugged devices; P2 owns the offline build. L checks interpretations, S and M explain errors without retuning. P1 removes failed claims.
- **Days 19–20:** P1 speaks, P2 operates and can take over, L1 supports the invited signer if they agree to demonstrate, E1 answers protocol questions. Everyone else stays off the demo floor unless needed. Use a permitted volunteer, not a surprised judge. L3 and E1 own withdrawal and deletion follow-through.
