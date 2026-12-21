# Can we build full live Indian Sign Language translation?

**Ayush — build the live conversation at one desk. Don’t promise an interpreter.** Two people can exchange real messages on one laptop in 20 days **if** the signer, consent and test gates pass. Current methods also support research prototypes that translate signed clips, find sentences in a stream or generate signing. I found no published evidence here that one system can do all three reliably for unfamiliar ISL users, in both directions, at conversational speed. A multi-month effort can test that gap in one domain; it cannot promise to close it.[1][13][18]

**Why 40 or 400 labels wouldn’t solve it:** In “I can bring the form tomorrow, not today,” the system must find the turn, separate transitions from signs and recover which day is negated. Movement changes with neighbouring signs; expression, gaze and spatial references can carry meaning. The reverse system must express that distinction naturally, not just replay the dictionary entries for FORM, TOMORROW and TODAY. This is an English example, not an ISL script.[12][19]

The Topic 8 row is `8 | Accessibility | AI Sign Language Communication Assistant | Hearing-impaired users face communication barriers | Computer Vision, Deep Learning`. It asks for assistance, not unrestricted translation.[5]

**This is a scope recommendation, not a build result.** The repo is a catalogue, not a working translator.[7] Its own Hello check used the provider’s clip; the avatar wasn’t assessed. Neither a feasibility score nor available pose-to-text checkpoints validate a new live signer.[6][9][10]

## What the evidence actually buys us

**AUTHOR-REPORTED — research notes only, checked 16 Dec 2026.** These are strong examples and informative baselines, not a universal leaderboard or our slide numbers. Replace the shorthand “BLEU-4 3 to 8” with the task and split below; that range is neither a floor nor a ceiling.[2][8][9]

| Direction and test | What the authors measured | What the counter still needs |
|---|---|---|
| ISL → English, earlier baselines | Joshi et al., **ISLTranslate** (2023), Tables 4–5: **6.09 BLEU-4**, 3,122 test pairs out of 31,222. **iSign** (2024), Table 6: **1.47** for pose + T5-base. The often-quoted **48.93** and **69.3** compare dataset text against human translations, not model predictions.[11][12] | A sentence pair comes with a clip. A live camera does not supply where the sentence ends. |
| ISL → English, stronger models | Ahmed & Mishra, **ISLiM** (2026), Tables 1–2: **5.84 corpus sacreBLEU-4**, **5.85** under their comparison scorer, **7.76 mean sentence BLEU-4** on 6,304 test clips. Random 90/5/5 clip split, **not** held-out signers. Roy Chowdhury & Sanyal, **SpaMo-OF** (2025), Table 1: **8.58 BLEU-4** on their curated **iSign-10k** subset.[13][14] | Different scoring and selection. Neither establishes that a stranger’s “I **don’t** have it” is safe to relay. ISLiM’s **398 ms** mean phone inference on 57 samples excludes camera and keypoint extraction (Table 6).[13] |
| ISL → English, hidden source videos | Singh et al., **WSLP 2026** Tables 2, 4: best translation **chrF 0.17** on the organizers’ scale. **0.980 macro-F1** was a different task: is a supplied word present? Shrestha & Zhang’s runner-up: **chrF 0.16, BLEU 0.00** as printed; repeating one fixed sentence without looking got **chrF 0.14** (Table 8).[15][16] | A fluent English output may barely depend on the signing. Test the model with the video shuffled or removed. |
| ASL → English, instructional clips | Jang et al., **NeurIPS 2026**, Tables 6–7: **24.6 BLEU-4** on How2Sign after 2,700 hours of pretraining and target fine-tuning; **13.6** zero-shot there. Same paper, Table 8: **26.8** on German weather signing after fine-tuning.[17] | Encouraging for domain adaptation. ASL and German Sign Language are not ISL; those scores do not transfer. |
| ASL → English, **untrimmed** How2Sign | Dang et al., **StreamSLST** (2026 **preprint**), Table 1 and §§D.5–6: mBART **23.84 localization F1** (finding signed sentences), **2.00 BLEU-4** on matched spans across temporal overlap thresholds. Median wait from sentence end to window end **5.9 s**, p90 **11.8 s**; A100 inference **229.2 ms/window** excluding pose extraction.[18] | Fast computation can still mean a long wait. Different model, inputs and scoring: **do not subtract this from 24.6** to estimate a streaming penalty. |
| English → ISL production | Patra et al., **IJCAI 2026**, Table 3 and §4.7: **47.20 gloss BLEU-4** from a recognizer reading generated poses on synthetic SynICS-20k. Three certified experts rated 240 prompts **4.33/5** on average **with input text visible** alongside avatar and stick figure.[19] | Real progress, not blind comprehension. It does not show what a Deaf viewer understands without the answer on screen. |

BLEU-4 rewards overlapping word sequences up to four words, with a brevity penalty; corpus scoring and averaging sentence scores differ. chrF measures character overlap. F1 balances precision and recall **for the specific event tested**. None is “percent of conversations understood.” A paraphrase can score poorly; dropping “not” can leave most words intact. Count **who did what, which document, negation, date and numbers** independently, before correction.[2][13][15]

## The 20-day call

| Proposal | Decision |
|---|---|
| Make it feel like a conversation | **Yes.** Show two linked exchanges using existing controls: clerk asks about ID → complete filmed ISL question → student signs NO → confirms → clerk independently chooses the next message. Then show an unsupported gesture, refusal and type/retry. No forced answer, continuous capture, saved history or extra model. Score each exchange separately.[1][2] |
| Enlarge the vocabulary | **Conditional yes by Day 2; no after freeze.** Prefer 12. If L verifies distinct single signs and every booking covers them, consider 16. The plan already allows up to 20; don’t chase the README’s roughly 40 now.[1][7] |
| Recognize signed phrases | **No new inbound phrases in the assessed build.** Outbound **yes already**: six complete, approved recordings can each contain multiple signs. Two separately confirmed replies are two turns, not sentence recognition.[1][2] |
| Add an avatar, LLM translation layer or external API | **No.** Keep local English speech/typing → approved alias → clerk confirmation → intact clip. No guessed connective words, stitched signs, remote calls or unreviewed signing. Hindi needs its own tests.[1][2][4] |

**TARGET — cost of four extra labels.** Seven signers × two sessions × (four takes per label + 20 negatives) gives **952 trials at 12**, **1,176 at 16** (+224) and **1,400 at 20**. At 16, require **512/128/256 known** train/validation/test plus unchanged **160/40/80 negatives**. If time is short, cut labels before freeze, never people, negatives or second visits.[1][2]

Keep 4/1/2 signers, two independent Deaf viewers, Day 4 fallback, Day 12 lock and Day 16 one-shot scoring. Keep every gate, including known macro-F1 ≥0.80, unknown accepts <10%, idle accepts <5%, 12/12 blind interpretations and ≥8/10 live exchanges. A three-second capture **plus** p95 ≤2 seconds after stop is a turn budget, not simultaneous translation. Failed recognition means manual replies first; no fluent partner or authorized material means incomplete Topic 8, not invented ISL.[1][2][3]

## After submission: what to fund, in order

**Planning estimates, not measured requirements or guaranteed learning curves.** Start a new consented study, not a silent extension of the test set. Pay a Deaf ISL co-lead with veto power, fluent annotators and independent viewers; add video/sequence ML, speech/NLP, accessible interface, privacy and evaluation leads. Keep identifiable data and landmarks in approved restricted storage, not Git or hosted notebooks. Check licenses separately for recordings, derivatives, weights and display. iSign access is gated and research/non-commercial; verify current terms before use. No dataset or model rights are assumed here.[2][3][20]

### 1 · Weeks 1–6: recognize whole replies beyond the basic signs

Ask the partner for natural ways to express meanings such as “I forgot my ID” and “Can I bring it tomorrow?” These are prompts, not ISL word orders. Learn **basic signs and a few multi-sign reply classes**, one deliberately started and stopped turn each. Vary wording, include near-misses and new out-of-menu phrases. Do not require pauses between individual signs. Keep the approved outbound videos.

- **Budget:** 12 fluent signers (8 train / 2 validation / 2 fresh test), two one-hour visits each = **24 booked signer-hours**. Four takes per class per visit plus ten idle and ten unknowns gives **1,728 known + 480 negative** windows, about **3.1 recorded hours** at five seconds each. Use the same capture rule for every class so duration settings cannot reveal the answer. Allow longer natural turns; pilot fatigue and rebook rather than rush. Laptop CPU for landmarks and centroid baseline; one 12–24 GB GPU if needed for a small temporal model.
- **Proposed pilot gate — advance only if** the frozen classifier beats the centroid on the same unseen people, all-class **and phrase-only** macro-F1 each reach 0.80, both rejection limits hold and no polarity/time reversal survives confirmation. Count cross-group confusions and rejected knowns. Account for all 96 held-out phrase attempts in aggregate and per-signer results. Otherwise keep the menu. Passing earns **fixed-phrase recognition**, not translation.

### 2 · Months 2–4: remove the button inside a consented conversation

Target **20–30 signers, 30–50 hours of uncut desk interactions**, roughly 50–100 reviewed signs and 20–30 meanings. Mark turn boundaries, transitions, pauses, repeats, repairs, incidental movement and unknowns. Keep complete conversations, people and source recordings disjoint across splits. Compare a causal boundary detector + phrase model against the same model with human-cut turns. If ordered gloss labels exist, test a sequence model with CTC (learns alignment without hand-timing every sign); glosses are not English sentences.

Measure boundary F1 at a fixed overlap, missed/duplicated turns, false activations per idle hour, first stable text delay, revisions and p95 end-to-confirmation. Pre-register error and delay limits with users; compare live completion and repair time to push-to-sign. If performance collapses without known boundaries, keep push-to-sign. This is **continuous desk-intent detection**, not free dialogue.

### 3 · Months 4–12+: test novel sentences, first offline, then live

Start with one domain, roughly **200–500 reviewed sign concepts** and **30,000 aligned ISL–English utterances** (~50 hours of usable signing at six seconds each). Recruit across signers, locations and variants; keep uncut source context and reserve unseen people, sites and meaning combinations. Annotate natural translations, non-manual cues and references in space, not just English labels. Budget for double review of critical contrasts. At iSign’s illustrative three hours per 100 validations, even one comparable pass would be **~900 reviewer-hours**.[12]

Compare retrieval, shuffled/no-video controls and a pretrained hands/face/body encoder plus text decoder. Add RGB hand crops only with permission; test held-out combinations such as familiar documents with new dates. Report corpus sacreBLEU with configuration, chrF, blind bilingual adequacy, critical-field errors and task success versus typing. Only then test bounded-lookahead streaming on untouched conversations, including abstention, latency and correction. If output ignores the video or reverses meaning, stop at assisted retrieval.[12][16][18]

For broader coverage, plan for a partner institution and **hundreds of hours, 100k+ reviewed pairs and many more signers**, not a magic threshold. Original iSign alone reports **118,228 pairs, 252 hours**; its 40k vocabulary column counts **text**, not 40k verified ISL signs. ISLiM reports ~90 GPU-hours for its full training run. Start with one 24–48 GB GPU for compact adaptation, profile first, then budget multiple runs; Jang’s preprint describes four A6000s for its larger training setup. These are scale references, not local hardware tests.[12][13][21]

**Reverse direction is a parallel research project.** Grow the filmed library first. Separately obtain licensed sentence-level performances paired with text, timing, face, gaze and hand motion. Test text → ISL planning → motion → rendering against fluent video on identical meanings. Randomize, hide captions and prompts, ask independent Deaf viewers for first paraphrases, and count reversals and repair effort. No blind evidence of comprehension means no avatar release. Keep typing and human interpreter access for consequential or unsupported conversations.[2][19]

## Recommended edits — not applied

- **PLAN.md:** retain scope. Add the linked exchange to Day 14 rehearsal, explicitly outside the locked score, and record the chosen K and trial budget on Day 2.[1]
- **TEAM.md:** no new team. L1/L2 verify capacity, E1 signs off counts, P1 freezes K; P2/U1 rehearse the exchange using existing controls. No extra demands on test signers.[3]
- **GUIDELINES.md:** add one claims rule: “Playback, isolated recognition, fixed-phrase classification, continuous detection and open translation are separate claims. Passing one never certifies the next.” Keep research numbers off exam slides.[2]

## Sources

[1] PLAN.md — [open](PLAN.md)

[2] GUIDELINES.md — [open](GUIDELINES.md)

[3] TEAM.md — [open](TEAM.md)

[4] RISKS.md — [open](RISKS.md)

[5] ../../resources/decision.md — [open](../../resources/decision.md)

[6] ../../resources/tested.md — [open](../../resources/tested.md)

[7] ../../README.md — [open](../../README.md)

[8] ../../STUDY.md — [open](../../STUDY.md)

[9] ../../resources/status.md — [open](../../resources/status.md)

[10] ../../docs/inbox/05-pipeline-models.md — [open](../../docs/inbox/05-pipeline-models.md)

[11] [ISLTranslate · Findings of ACL 2023](https://aclanthology.org/2023.findings-acl.665.pdf)

[12] [iSign · Findings of ACL 2024](https://aclanthology.org/2024.findings-acl.643.pdf)

[13] [ISLiM · WSLP 2026](https://aclanthology.org/2026.wslp-1.3.pdf)

[14] [SpaMo-OF · WSLP 2025](https://aclanthology.org/2025.wslp-main.7.pdf)

[15] [Shared task findings · WSLP 2026](https://aclanthology.org/2026.wslp-1.2.pdf)

[16] [Shared-encoder contrastive grounding · WSLP 2026](https://aclanthology.org/2026.wslp-1.13.pdf)

[17] [Lost in Translation, Found in Embeddings · NeurIPS 2026](https://mm.kaist.ac.kr/pubs/pdfs/jang26b.pdf)

[18] [From Clips to Streams · 2026 preprint](https://arxiv.org/pdf/2611.00055)

[19] [Gloss-driven ISL production · IJCAI 2026](https://ijcai.org/proceedings/2026/0823.pdf)

[20] [iSign · access conditions](https://huggingface.co/datasets/Exploration-Lab/iSign)

[21] [Jang et al. · preprint v1, training setup](https://arxiv.org/pdf/2512.08040)
