# Topic 8 without a fluent signer on the team

**Yes, build it.** Change the exam claim from “we tested an ISL conversation” to **“we built a captioned college counter and tested an isolated ISL word recognizer on public recordings.”** The public recordings already contain signing. They can supply labelled examples and a test set. They cannot tell us whether the interface works for a student at this desk. Get mentor agreement to that narrower claim now, not on Day 20.[1][10]

**The best starting point is `ISL500/ISL-DATA`, not an LLM.** Its precomputed landmarks cover **most of the proposed labels** across 15 user folders. A conservative subset is **1,367 files, 29.21 MB** before negatives. Keep **all six** clerk messages as English captions, **zero** as approved ISL playback. There is one promising whole-sentence *alias*, with a concrete polarity problem to investigate.[4][5][12]

**Evidence status · 16 Dec 2026.** I checked public metadata, filenames, split lists, model cards, Space source and papers. I did not run inference, train, judge signs, upload video or obtain permissions. All counts below are inventory, not accuracy; scores are other people's results. This is a proposed alternative to the full gates, not a pass or a change to the configs.[1][2][3]

## What to put on the laptop

1. **Clerk:** type or push to speak → local English Whisper → exact, tested English alias or `unsure` → edit/confirm → large caption. A clerk can read back or repeat it. Keep negation and dates; “not tomorrow” must not become `RETURN_TOMORROW`. Disable untested Hindi aliases. Never set a pending clip to approved just to make the text path work.[2][5]
2. **Student:** buttons and typing always available. In a separate **public clip experiment**, choose a randomized held-out example by opaque ID → classify motion → display one tentative English label or **Unsure — retry or type** → confirm → optional offline system voice reads just that word. No speech before confirmation, sentence completion, document decision, or narrowing answers based on the question. Clear stale turns.[2][3]
3. **First demo:** show “Do you have your student ID?”; play a rights-cleared recorded example if permitted, otherwise run its landmarks without displaying the person. Reveal prediction and dataset label separately. Show an out-of-set example, then a manual correction. Say “recorded input, inference running now,” not “live conversation.” Show failures as they occur. Keep scored test inputs out of rehearsals; use a separate demo pool or disclose post-test examples.
4. **Optional webcam:** only after matching the dataset extractor. Explicit start/stop, three-second window, no retention. Test camera loss, empty frame and tracking failure. A teammate imitating a clip is neither ISL ground truth nor an unseen fluent signer. Without live evidence leave camera suggestions off by default.[2]

### Which replies actually exist?

Counts use literal gloss names ignoring case and spaces/underscores, not inferred synonyms. INCLUDE = paths across train + validation + test. Aggregate = listed MP4s. ISL500 = **strict** session-and-clip filename pattern below, not every matching file. Dictionary = isolated filename in the `silentone0725` re-encode, **not** product clearance.[19][20] A dash means no such match in that column, not “there is no such sign.”[4][12][16]

| Proposed reply | ISL500 H5 | INCLUDE | 40-word aggregate | Dictionary entry | Decision |
|---|---:|---:|---:|---|---|
| `YES` | 136 | — | 17 | yes | Use |
| `NO` | 134 | — | 17 | yes | Use |
| `WAIT` | 138 | — | — | yes | Use |
| `HELP` | 136 | — | 16 | yes | Only “help” |
| `WHICH` | 143 | — | — | yes | Only “which” |
| `TOMORROW` | 136 | 14 | — | yes | Use |
| `WHY` | 140 | — | — | Why (Sign 1/2) | Use |
| `THANK_YOU` | 139 | 21 | 39 | yes | Use `Thankyou` |
| `HOW_LONG` | — | — | — | — | Type; not `Time` or `Long` |
| `TODAY` | 131 | 14 | 17 | yes | Use |
| `WHERE` | 134 | — | 17 | yes | Use |
| `DOCUMENT` | — | — | — | yes | Type; not `Paper` |

Use the frozen label set. Do not add labels by fiat. If a larger experiment is essential, **OFFICE** and **STUDENT** are actual additional ISL500 labels, not translations of missing ones. Freeze a new version and recompute support and negatives first. Do not count `Waiter` as WAIT or `Card` as student ID. Gated CISLR/iSign coverage was not assumed.[11][12][26]

### Which messages can go back in ISL?

**Six text routes; no verified signed messages.** I compared all configured texts and aliases with the sentence-folder names and `ISL Corpus sign glosses.csv` in the ISL-CSLTR Kaggle mirror. No canonical text matched. Only one alias did. This is not an exhaustive search of all signing on the internet.[5][24]

| Clerk intent | What could be shown, besides the exact English caption |
|---|---|
| `NEED_HELP` | “Can I help you?” is a configured alias and corpus sentence. **Hold**: its folder even contains `cannot help.MP4` alongside `can i help you.mp4`. A filename is not a translation. If original alignment, rights and review later pass, caption the corresponding source sentence, not “Do you need help?”[5][24] |
| `HAVE_ID` | `Student` and `Identity_Card` are dictionary lookups, not the possession question. |
| `SHOW_ID` | `Show` or `Identity_Card` does not deliver the instruction. |
| `SHOW_DOCUMENT` | `Document` exists in the dictionary but is neither the complete request nor a multi-user training set. |
| `RETURN_TOMORROW` | `Tomorrow` is a useful optional keyword; not the action “come back.” |
| `WAIT_HERE` | `Wait` is a keyword; it does not specify “here.” |

**Optional reference panel only:** after rights checks, let the user open one credited, intact word example at a time, labelled “dictionary example, not this sentence.” Never autoplay a word chain as ISL. A separate lab page link is fine; no MP4 hotlinks, copying or API calls. The old Hello result used the provider's own clip, the avatar wasn't assessed, and 85/100 was a planning opinion.[6][7][20]

## Download order and licence decisions

**First, metadata only.** Record release, upstream terms, attribution, intended uses (features, training, evaluation, examiner display, redistribution, weights), retention and restrictions. Public access is not blanket consent. Keep sensitive derivatives local and out of Git. Confirm academic use with the college for this sponsored capstone; if ambiguous, use the CC BY fallback. No footage, landmarks or model bundle go into a public Space by default.[2]

| Priority | Exact source · approximate decimal sizes | Use and limits |
|---|---|---|
| 1 | `ISL500/ISL-DATA` · both `MappingFiles/PersonDependent*.csv` **11.64 MB** together; allow-listed H5 positives + proposed negatives **38.14 MB** | Card: **research and academic use only**; not CC BY. No general redistribution grant assumed. Verify file schema and rights before using. The separate `bsenselab/ISL500` CC BY 4.0 card has no training payload; its licence does not migrate.[11][12][25] |
| 2 | `openai/whisper-tiny.en` · **151.06 MB** `model.safetensors` plus tokenizer/config | Apache-2.0 Hub card. English audio only. Cache one compatible format, check offline startup. MediaPipe code is Apache-2.0; check the specific task assets separately if adding video.[29][30] |
| Fallback | AI4Bharat **INCLUDE**, Zenodo **4010759**, not a presumed HF mirror. **4,292** videos, **263** glosses, **56.8 GB** full. `Greetings_1of2.zip` through `Greetings_2of2.zip` plus `Days_and_Time_1of3.zip` through `Days_and_Time_3of3.zip`: **5.90 GB** combined.[15][17][18] | **CC BY 4.0** data: credit creators, source and licence, note changes; consider privacy independently. Train e.g. HELLO, GOOD_MORNING, THANK_YOU, YESTERDAY, TODAY, TOMORROW. Only three are current replies. Label as a different clip benchmark: TODAY and TOMORROW each have just **one** listed test example; filenames don't establish new signers.[16] |
| Inspect, don't pool | `vidit031/isl-isolated-40words` · `metadata.csv` **230,543 bytes**; **642** MP4s, repo ~**196 MB** | Six overlaps. Research/education aggregate, `other`, mixed upstream terms and aliases. YES and NO each include 15 ISL500 and 2 CISLR files. Mixing it into either parent's evaluation risks duplicate leakage.[19] |
| Sentence research only | **ISL-CSLTR** `10.17632/kcmpdxky7p.1` · **8.91 GB** ZIP | Mendeley **CC BY 4.0**, reports **700 videos, 100 sentences, 7 signers, 1,036 word-level images**, not 1,036 verified distinct glosses. The v1 Kaggle mirror says **CC BY-SA 4.0** and I counted **687 MP4s** in its sentence folders. Its index is a lead, not proof of original file identity; the original archive range request failed.[22][23][24] |
| Defer | `Exploration-Lab/CISLR` · gated, **1.59 GB** incl. **1.17 GB** video ZIP; `dataset.csv` **240,480 bytes** | ~4,700 words, sparse examples. Hub lists **AFL-3.0**; authors' README says **CC BY-NC 4.0** for data. Resolve conflict and access conditions before use; don't inherit code rights or bypass via copies.[26][27] |
| Defer | `Exploration-Lab/iSign` · gated v1.1 files ~**228 GB** including ~**57.9 GB** video parts | Hub **CC BY-NC-SA 4.0** plus research-only/no further sharing or uploading conditions. Not a seed download or a way to clear other people's videos.[28] |
| Reference only | `silentone0725/Indian_Sign_Language_Data.gov_Rencoded` · ~**78 GB** | **MIT** tag on re-encode; card refers back to government terms. Verify original resource, performer and intended reuse rights. Don't generalize that tag to other mirrors, ISLRTC or the lab.[20][21] |

## Reproducible small experiment

**Inventory, not a trained model.** Pin `ISL500/ISL-DATA` revision `bf1fc5a65ce5ccccdd25eba01f55558db2ccbf32`. The card's “~7,500 videos” is not an H5 count. The metadata response can truncate in later directories. I reconciled all **86,760** MediaPipe H5 paths with the union of the two mapping files after dropping fold headers and stripping local prefixes. **All 15 user IDs occur in both files.** The supplied split is person-dependent; do not reuse it to claim unseen users.[11][12][13][14]

Selection rule for E to reproduce before any download:[12]

```text
From each mapping row ending .h5, keep only the last two path components.
Require full match: ISL_DATA_USER(0[01][0-9])/([A-Za-z]+)__session([0-9]+)__clip([0-9]+)\.h5
Require user 001–015 and exact case-sensitive word in:
Yes No Wait Help Which Tomorrow Why Thankyou Today Where
Prepend Landmarks/MediaPipe/; join to pinned Hub filenames, sizes and LFS sha256.
Example: Landmarks/MediaPipe/ISL_DATA_USER001/Yes__session105__clip014.h5
```

Use the same filename rule with the other words in the table below for negatives. Download only the allow-list with `hf_hub_download(repo_id="ISL500/ISL-DATA", repo_type="dataset", revision=REV, filename=path)` after clearance. Do not execute scripts or load untrusted pickled checkpoints from a model card.

A broader match on the literal word before `__` gives **1,508** distinct paths and distinct advertised LFS hashes. Quarantine **141** alternate-format paths until their parents are understood; don't guess labels from embedded paths. Every strict class occurs under every user ID. Distinct hashes do **not** rule out trimmed copies, leakage or bad labels. Check decodability, near-duplicates, user identity assumptions and source-session grouping before locking.[12]

| Proposed partition | Known H5 | Other glosses used only in that partition | Other H5 |
|---|---:|---|---:|
| Train · USER001–010 | 812 | Hello, Student, Office | 245 |
| Validation · USER011–012 | 224 | Please, Teacher, Paper | 67 |
| Locked test · USER013–015 | 331 | What, Waiter, Yesterday | 101 |

Counts are pre-QA from the same filter, not trials already run. E owns test files. Keep each user, original and derivatives together; resolve crossed groups or stop. Call this **held-out dataset user IDs**, not a live test. These negatives are other ISL words, not idle or ordinary gestures.[12][2]

**Build the smallest model first.** Inspect one training H5 for keys, axis order, coordinates, timing, missingness and handedness. Preserve hand shape and location relative to shoulders, use masks and 32 time steps. Compare nearest training centroid + distance threshold against a small temporal 1-D CNN with background. Fit transforms on train only. Reject bad tracks, background, low confidence or narrow top-two margin. Tune cutoffs only on validation. Never feed the filename, user, clerk intent or original prompt into inference. If H5 extraction cannot be reproduced from video, demo H5 inference only or re-extract all permitted video with one pinned extractor; don't join incompatible landmark layouts.[2][3]

## Can a model turn signing into a sentence?

**Yes on some clips; no universal translator.** A text-only LLM has no video input. It can rephrase a transcript or guess from glosses. `NO` does not specify “I don't have an ID”; the clerk's preceding question is not visual evidence. A video-capable VLM sees sampled frames and may recognize signs, but cost, parameter count and fluent English are not tests of what it saw. A specialist can learn motion → language directly from aligned examples; it still needs the right language, preprocessing, boundaries and domain. Voice is simply text-to-speech after that step.[31][32][38]

**Reported elsewhere, not predictions for this build:**

| Test | What was measured | What it does not establish |
|---|---|---|
| General VLMs on ASL | Hu et al., Table 1, zero-shot **How2Sign** translation BLEU-4: Gemini 2.5 Pro **1.41**, GPT-5 **0.10**, Qwen2.5-VL-7B **0.11**. Javorek et al., Table 1, **WLASL300** isolated ASL, 668 test clips, eight frames, exact top-1: Gemini 2.5 Pro **23.65%**, GPT-5 **15.57%**, Gemini 2.0 Flash **2.65%**.[31][32] | Different tasks; neither is an ISL score. No comparable ISL evaluation for these general models verified here. Don't pay for a larger model on this evidence. |
| Multilingual and Google work | **YouTube-SL-25** lists **209 h** Indian signing; full multilingual pretraining gives **4.2 → 15.4 BLEU** zero-shot → fine-tuned on ASL How2Sign, not an ISL result. Google announced **SignGemma** as strongest at ASL → English; no downloadable ISL checkpoint, licence or ISL score verified here.[33][34] | Training coverage isn't evaluated support. Don't plan around an announcement or infer rights to underlying YouTube videos. |
| Fingerspelling | Google **FSboard** (CC BY 4.0 dataset): ByT5-Small on landmarks **11.1% character error rate** on held-out ASL fingerspelling, 15 test signers. The dataset listing was updated in 2025; the paper is from 2024.[35][36] | Spelling characters, not recognizing ISL vocabulary or sentence meaning. |
| Isolated ISL | **CISLR** I3D one-shot prototype, v1.0-a, 2,285 test examples: **16.81% top-1**, **20.04% top-5**. INCLUDE authors report **85.6%** on 263 classes and **94.5%** on INCLUDE-50.[37][17] | Different vocabularies, supervision and splits. No webcam or ten-class forecast. |
| ISL sentences | **iSign** Table 6, pose + T5-base **1.47 BLEU-4**; 69.3 is human/reference agreement, not that model. **ISLiM** reports **5.84 corpus sacreBLEU-4** on 6,304 iSign test clips, random 90/5/5 split. Mean **398 ms** on 57 phone inputs excludes capture and keypoint extraction.[38][39] | Neither is a reliable new-user desk interpreter. ISLiM code is Apache-2.0, samples included, trained checkpoints separate; verify weight terms independently.[40] |

Top-1 counts exact first choices. BLEU rewards overlapping text sequences, **not percent understood**. Character error and word error (WER) measure edits at different units; don't convert one into the other. One missed “not” can reverse an otherwise fluent sentence. Test any future decoder on shuffled clips and no visual input as well as on real held-out clips.[10]

### What actually exists on the Hub?

These are card/source checks, **not live tests**. Space states can change.

- `manavdhamecha77/iSign-t5-pose-to-text` is real: six checkpoints, ~**8.18 GB** total. The `t5-small` safetensors + pose encoder are ~**243 MB**; use the matching `pose-format` processing, projection, tokenizer and motion convention, not an arbitrary H5 or raw MP4. The card refers to iSign terms, gives **no independent weight licence or BLEU**. The paper's 1.47 is **not** this upload's score. Don't bundle it.[41][28]
- `cdsteameight/ISL-SignLanguageTranslation`: MIT card, ~**253 MB** Keras file, **44%** testing accuracy claimed, insufficient protocol for a counter claim. `Kaushik066/indian_sign_language_translation` was sleeping; its configured `app_swin.py` uses **Swin**, not the older ViViT script. Of **76** labels only **TODAY** and **TOMORROW** match. Apache-2.0 Space tag, ~**126 MB** weight file, not a licence for every clip.[42][43]
- `Siddhartha121220/isign-translator-demo` was listed running: webcam → pose/video features → English. Its code requests `model.pt` from `Siddhartha121220/isign-v7-production` using an HF token; anonymous model access was not verified. `abhinav965108/islim-indian-sign-language` was in runtime error and depends on external weights. No clear reuse grant or counter test verified for either Space.[44][45]
- For actual voice examples, `Shiviansh/sign-to-speech` was listed running: **ASL**, 100 WLASL words one at a time → SPOTER → optional Qwen3-1.7B phrasing → voice. Space licence `other`, WLASL non-commercial academic use. `Remostartdev/Sign-to-speech` was paused: MIT-tagged app prompting LLaVA-NeXT-Video then online gTTS, not a validated ISL system. Speaking a guess just makes the guess audible.[46][47]

**Host locally.** CPU laptop first for the landmark model and cached tiny Whisper; run one at a time if needed. A small GPU is optional for training or a separately licensed pose-decoder experiment. More compute cannot supply missing labels. On HF, CPU Basic lists 2 vCPU/16 GB and no hourly fee, **but new Gradio/Docker compute Spaces require a paid plan**. Static hosting is free for client-side code; only use a public-safe, cleared build. Neither needs to be on the demo path.[48][49]

**Our accuracy and latency: unknown.** Measure file → result and camera stop → result separately, including decoding and tracking; also report the capture window, cold start and end-to-end time. Keep the old **targets** of p95 ≤2 s after sign stop, ≤3 s after speech stop, ≥30 timed turns per measured direction on the event laptop. Do not quote an H5 time as webcam latency.[1]

## Synthetic data: a later experiment, not a missing signer

Start with training-only resampling, mild timing changes, tracking dropout or coordinate noise. Preserve parent IDs; don't silently mirror, reverse motion, swap hands or change facial cues. Compare real-only vs real + augmented with identical untouched real validation/test users, including per-class error and rejection. More copies do not create more independent signers.[2]

A licensed pose generator or rigged avatar could vary viewpoint or render an already supported sign. English words alone do not supply handshape, orientation, contact, facial grammar, reference in space or transitions. A model can learn the renderer instead of human signing. Do not generate HOW_LONG or DOCUMENT and certify them with the same generator/recognizer. Keep synthetic data labelled, segregated and out of test and public-facing playback.

**Generation quality:** iSign's English → pose baseline reports **DTW 22.69** (motion alignment distance), not a readable-video guarantee or the reverse of the Hub T5. Patra et al. report **47.20 gloss BLEU-4** on synthetic SynICS-20k and **4.33/5** expert ratings over 240 prompts with text visible. Neither a back-translator nor text edit rate (TER) measures blind understanding. No comparable TER or generic “GEN accuracy” is claimed here. Without independent fluent Deaf viewers, naturalness, regional fit and comprehension remain unmeasured.[38][50]

## Replace the fallback, not the evidence standard

**Recommended edits only.** Keep the original full route for a future partnered study. Split PLAN's “no partner **or** no material” branch: no partner **with lawful labelled material** permits this offline benchmark; no usable rights means text-only and **incomplete Topic 8**. If the mentor requires validated two-way ISL, that requirement is blocked. The outreach and consent drafts are not permissions.[1][2][8]

| When | Replacement gate and stop rule |
|---|---|
| **A · Days 1–2** | P gets mentor acceptance; L switches from outreach/filming to source rights and label audit, E freezes the selection rule and user groups. Version an explicit public-data protocol, K=10, six caption-only routes. No fake consents, approvers or signer bookings. If terms fail, switch to INCLUDE and change the claim. |
| **B · Days 3–6** | M proves one training file through extraction and prediction; S/U demonstrate six caption routes, unsupported inputs, manual replies and reset. E verifies hashes, split coverage, error accounting and no label hints. If schema parity fails, remove webcam, not the benchmark. |
| **C · Days 7–12** | Train baseline and CNN. Make a separate validator for source, version, rights, user, session, parent, hash and counts; don't weaken the existing 4/1/2 capture gate. Freeze code, model, thresholds and protocol Day 12. No random clip split. |
| **D · Days 13–16** | E runs locked baseline and candidate once. Report first-attempt top-1, fixed-K macro-F1 (known rejects/errors count as misses), per-user and per-label support, confusion, known reject rate and unknown accepts/all out-of-set clips. Keep ≥0.80 macro-F1 and <10% other-gloss accepts as **targets only**. Report failures. Idle, everyday gestures and live users are **not measured**, not passes. |
| **E · Days 17–20** | Two offline cold starts, device failure, manual recovery, timing and rights audit. Test speech separately with consent if available; otherwise report only typed routing. Retire the 12/12 blind readings and 8/10 live exchanges from this scorecard as **blocked**. Present limitations and reproducible aggregate results, not identifiable inputs. |

**Risk register change:** replace the recruitment countdown with L's rights veto, E's split/duplicate veto, M's extractor and domain-shift check, U's manual-first fallback, and P's block on unearned claims. Preserve withdrawal, no outside APIs, no test tuning and no automatic decisions. The original signer gates still apply to any later claim about actual users.[2][9]

**Say:** “Our offline prototype suggests one of ten dataset labels or abstains. The clerk's six messages are captions. Here are the results on held-out dataset users.” Only say this after the run. **Don't say:** “We translate conversations, understand every ISL signer, or have proved accessibility.”

## Sources

[1] [PLAN.md](PLAN.md)

[2] [GUIDELINES.md](GUIDELINES.md)

[3] [LAYOUT.md](../design/LAYOUT.md)

[4] [signs.json](../../config/signs.json)

[5] [intents.json](../../config/intents.json)

[6] [tested.md](../../resources/tested.md)

[7] [status.md](../../resources/status.md)

[8] [TEAM.md](TEAM.md)

[9] [RISKS.md](RISKS.md)

[10] [FULL-ISL.md](FULL-ISL.md)

[11] [ISL-DATA · research terms and file layout](https://huggingface.co/datasets/ISL500/ISL-DATA)

[12] [Pinned ISL-DATA file sizes and LFS hashes (large JSON)](https://huggingface.co/api/datasets/ISL500/ISL-DATA/revision/bf1fc5a65ce5ccccdd25eba01f55558db2ccbf32?blobs=true)

[13] [PersonDependentTrain.csv](https://huggingface.co/datasets/ISL500/ISL-DATA/resolve/bf1fc5a65ce5ccccdd25eba01f55558db2ccbf32/MappingFiles/PersonDependentTrain.csv)

[14] [PersonDependentTest.csv](https://huggingface.co/datasets/ISL500/ISL-DATA/resolve/bf1fc5a65ce5ccccdd25eba01f55558db2ccbf32/MappingFiles/PersonDependentTest.csv)

[15] [AI4Bharat · INCLUDE label map](https://raw.githubusercontent.com/AI4Bharat/INCLUDE/master/label_maps/label_map_include.json)

[16] [INCLUDE · train, validation and test paths](https://github.com/AI4Bharat/INCLUDE/tree/df348f4a640060d4d39f02556d9f96851e8c46c7/train_test_paths)

[17] [INCLUDE · Zenodo 4010759](https://zenodo.org/records/4010759)

[18] [INCLUDE · files and CC BY grant](https://zenodo.org/records/4010759/export/json)

[19] [vidit031/isl-isolated-40words](https://huggingface.co/datasets/vidit031/isl-isolated-40words)

[20] [silentone0725/Indian_Sign_Language_Data.gov_Rencoded](https://huggingface.co/datasets/silentone0725/Indian_Sign_Language_Data.gov_Rencoded)

[21] [Original government dictionary listing](https://www.data.gov.in/resource/indian-sign-language-dictionary-till-january-2024)

[22] [ISL-CSLTR · Mendeley v1](https://data.mendeley.com/datasets/kcmpdxky7p/1)

[23] [Mendeley · file metadata](https://data.mendeley.com/public-api/datasets/kcmpdxky7p/files?folder_id=root&version=1)

[24] [Kaggle mirror v1 · sentence folders and ISL Corpus sign glosses.csv](https://www.kaggle.com/datasets/drblack00/isl-csltr-indian-sign-language-dataset)

[25] [bsenselab/ISL500](https://huggingface.co/datasets/bsenselab/ISL500)

[26] [Exploration-Lab/CISLR](https://huggingface.co/datasets/Exploration-Lab/CISLR)

[27] [CISLR · authors’ dataset terms](https://github.com/Exploration-Lab/CISLR)

[28] [Exploration-Lab/iSign](https://huggingface.co/datasets/Exploration-Lab/iSign)

[29] [openai/whisper-tiny.en](https://huggingface.co/openai/whisper-tiny.en)

[30] [MediaPipe code](https://github.com/google-ai-edge/mediapipe)

[31] [Hu et al. · AttnSign, Table 1](https://aclanthology.org/2026.findings-emnlp.1435.pdf)

[32] [Javorek et al. · WLASL300, Table 1 (preprint)](https://arxiv.org/pdf/2604.11225)

[33] [Tanzer & Zhang · YouTube-SL-25, Tables 1 and 4](https://arxiv.org/pdf/2407.11144)

[34] [Google I/O 2025 · SignGemma announcement](https://developers.googleblog.com/google-io-2025-developer-keynote-recap)

[35] [FSboard · ByT5 baseline](https://arxiv.org/pdf/2407.15806)

[36] [Google · FSboard dataset](https://kaggle.com/datasets/googleai/fsboard/data)

[37] [Joshi et al. · CISLR, Table 4](https://aclanthology.org/2022.emnlp-main.707.pdf)

[38] [iSign · Findings ACL 2024, Table 6](https://aclanthology.org/2024.findings-acl.643.pdf)

[39] [Ahmed & Mishra · ISLiM, Tables 1, 2 and 6](https://aclanthology.org/2026.wslp-1.3.pdf)

[40] [ISLiM · code and sample data](https://github.com/ahmedshoaib/ISLiM)

[41] [manavdhamecha77/iSign-t5-pose-to-text](https://huggingface.co/manavdhamecha77/iSign-t5-pose-to-text)

[42] [cdsteameight/ISL-SignLanguageTranslation](https://huggingface.co/cdsteameight/ISL-SignLanguageTranslation)

[43] [Kaushik066/indian_sign_language_translation · active Swin entry point](https://huggingface.co/spaces/Kaushik066/indian_sign_language_translation/blob/5c76eb953a68eccc63c1780b7f7f7ea3a0d6259a/app_swin.py)

[44] [Siddhartha121220/isign-translator-demo · webcam code](https://huggingface.co/spaces/Siddhartha121220/isign-translator-demo/blob/main/app.py)

[45] [abhinav965108/islim-indian-sign-language](https://huggingface.co/spaces/abhinav965108/islim-indian-sign-language)

[46] [Shiviansh/sign-to-speech](https://huggingface.co/spaces/Shiviansh/sign-to-speech)

[47] [Remostartdev/Sign-to-speech · code](https://huggingface.co/spaces/Remostartdev/Sign-to-speech/blob/main/app.py)

[48] [Spaces · creation rules and hardware](https://huggingface.co/docs/hub/spaces-overview)

[49] [HF · hardware table](https://huggingface.co/pricing)

[50] [Patra et al. · ISL production, Table 3 and §4.7](https://ijcai.org/proceedings/2026/0823.pdf)

## Card-combination architecture (reply)

**Ayush is right about the interface.** I made the first build too complicated by treating recognition as a prerequisite. If a person taps a card, we already know which token they chose. No camera, video download or classifier is needed. If they sign instead of tapping, something must observe motion. For an offline experiment, recorded landmark sequences can replace raw video.

**What the model could learn:** the strict ISL-DATA subset has 1,367 isolated performances but exactly **150 distinct (user ID, label) pairs** (15 × 10), and **no paired sequences of independent signs and counter meanings**. INCLUDE and CISLR are also isolated-word resources. The separate ISL-CSLTR sentence/gloss table is real, but not a training set for this ten-card counter language.[12][15][24][26] Combining clips creates examples of our rules, not evidence of ISL grammar. A decision tree would imitate the rule author. An n-gram could eventually suggest the next button from actual consented selections; it would not translate them.

**Build a phrase board.** Clerk speaks or types → confirms one of six full English captions. Student taps one or more labelled cards → exact lookup → editable English preview → confirm → offline voice. Example: `NO` + `THANK_YOU` offers “No, thank you.” `NO` alone stays “No.” Never infer “I don't have ID.” For `WAIT` + `TOMORROW`, ask the user to rephrase or type rather than guess. Keep undo and clear. These are app shortcuts, not ISL word order.

**Drop reverse gloss translation.** `HELP`, `TOMORROW` and `WAIT` could be optional keyword highlights; none conveys the whole message. The ten cards cannot even distinguish asking about an ID from asking to see it. English glosses are labels, not signed output. Some readers may find them useful; we cannot claim Deaf users understand them. If permitted, a dictionary clip or animated replay of one real H5 trajectory illustrates an existing example, not a newly invented sign. A still loses motion; a skeleton may lose finger, facial or depth cues. Keep illustrations out of the core build until rights and fluent comprehension checks pass.[5][11][20]

**Short plan — estimates for a working prototype, assuming access and a ready laptop:**

- **Day 1:** agree with the mentor whether a phrase board counts. Freeze six captions, ten buttons and an explicit list of supported combinations. No data download for typed mode.
- **Days 2–4:** wire the board, `openai/whisper-tiny.en` and local TTS. Test every mapping, negation, unknown combinations, undo, reset and offline restart. Gate: no silent substitutions or unconfirmed speech. **Stop here for the four-day board** if approved.
- **Days 5–9, only if recognition matters:** clear `ISL500/ISL-DATA` academic-use terms, fetch the pinned mappings and H5 subset above. Days 5–6: verify schema and user groups, run nearest-centroid. Days 7–8: compare a small temporal CNN, tune rejection on validation and freeze. Day 9: run the locked split once; report macro-F1, unknown accepts and latency. If rights or results fail, retain manual cards and report the gap.

Claim **captioning and user-selected spoken replies**, plus isolated recorded-sign classification only if tested. Not continuous signing, two-way ISL translation or validated accessibility. If Topic 8 requires those, a board alone does not meet it.
