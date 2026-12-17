# Pipeline / tooling recon — ISL sign→text, 4 days

Date: 2026-12-17 · Scope: faster pose extraction, sentence/lexicon decoding, retrieval, rejection, deployment latency, 2024–2026 ISL repos.
Deliverable for the `isl-counter` 4-day push. Everything below is either **measured on this VM** or **fetched from the source**; project-reported numbers are labelled as such. Nothing is quoted from memory.

Measurement box (unless stated): 2 vCPU Intel Xeon Platinum 8488C, 7 GB RAM, Python 3.9, `mediapipe==0.10.21`, `onnxruntime==1.19.2`, `rtmlib` current, 4 distinct frames of one signer (green-screen ISL frames from `docs/visuals/frame_*.png`) cycled to 24 frames at max side 512 px. This is a CPU proxy for the 8 GB VM / laptop, **not** a Colab T4 number.

---

## 0. Bottom line

1. **Extraction is already near the floor on CPU.** MediaPipe Holistic Tasks costs **40 ms/frame** here, in IMAGE and VIDEO mode alike, and is *insensitive to input size* (384/512/256 px all ~40 ms) because it resizes internally. Every alternative tried was the same or slower: legacy `mp.solutions.holistic` 45.6–45.9 ms; PoseLandmarker-lite + HandLandmarker 43.6 ms; ROI hand crops 42–47 ms; rtmlib Body-17 89 ms; rtmlib Wholebody 180–843 ms. 2 parallel workers gave **0.95×** (no gain — MediaPipe already uses both cores). **The only real lever is fewer frames: skip to the 10 Hz contract before inference (2.5× fewer frames on 25 fps data).** Project reports 8.5 s/clip on Colab (~89 ms/frame for 95 frames); at 40 ms/frame this VM takes 3.8 s for the same 95 frames — check per-frame time on the actual extractor before blaming the model.
2. **Do not spend the 4 days on ASR-style CTC decoders.** Tested `torchaudio.models.decoder.ctc_decoder` (with `flashlight-text`) and `pyctcdecode` on a word-level gloss vocabulary: neither supports gloss tokens cleanly (word boundaries need a silence token; lexicon expects character spellings; unigrams did not constrain). A ~50-line **CTC forward scorer over the list of allowed transcripts** does work and decoded the toy case correctly (greedy `I HELP YOU WATER` → constrained `I HELP YOU`, margin 29.8 nats). That is also your rejection score.
3. **The rejection/unknown problem is cheaper to fix than the accuracy problem**: calibrate a threshold on held-out signers using max-prob / energy / nearest-centroid distance, validate with out-of-vocabulary ISL clips from the other pools, and report reject rate alongside top-1. Conformal packages exist (`crepes`, BSD-3) but a quantile threshold does the job for one week.
4. **Retrieval is the best "other option" beyond a broad-vocab classifier**: 3,095-gloss Bridgeconn dictionary (pose-format `.pose` + DWPose npz already in the dataset), cosine kNN over pooled embeddings, distance-gated "Unsure". No training, no new signer data.
5. **iSign T5 pose→text is the only released ISL sentence-level pose→English checkpoint family found** (6 checkpoints) but the weights carry **no license**, need `pose-format` holistic input, and publish no metric on the card. Treat as an offline experiment only; it should not sit on the demo critical path.

---

## 1. Measured: per-frame cost of extraction options (CPU, 512 px, 24 frames)

| Method | ms/frame | fps | Note |
|---|---:|---:|---|
| MediaPipe HolisticTasks **IMAGE** (project baseline) | 40.7 | 24.6 | `pipeline/extract.py` path |
| MediaPipe HolisticTasks **VIDEO** | 40.2 | 24.9 | same cost, adds tracking |
| HolisticTasks VIDEO, max side 384 | 40.0 | 25.0 | no speed gain |
| HolisticTasks VIDEO, max side 256 | 43.5 | 23.0 | no speed gain |
| legacy `mp.solutions.holistic` VIDEO, cx=1, no face refine | 45.9 | 21.8 | slower |
| legacy `mp.solutions.holistic` VIDEO, cx=0 | 45.6 | 21.9 | slower; complexity 0 doesn't help |
| PoseLandmarker-lite VIDEO (33 kp only) | 15.2 | 65.9 | |
| HandLandmarker VIDEO full frame, 2 hands | 23.3 | 42.9 | |
| PoseLandmarker-lite + HandLandmarker VIDEO full frame | 43.6 | 22.9 | == Holistic, no win |
| PoseLandmarker-heavy + HandLandmarker full frame | 85.7 | 11.7 | |
| PoseLite + 2 ROI(160 px) HandLandmarker VIDEO | 42.8 | 23.4 | ROI crops don't pay off |
| rtmlib `Body` lightweight (RTMPose, 17 kp, no hands) | 89.2 | 11.2 | 2.2× slower than Holistic |
| rtmlib `Wholebody` lightweight (rtmw-dw-l-m + YOLOX-tiny) | 180.5 | 5.5 | 4.5× slower |
| rtmlib `Wholebody` balanced (rtmw-dw-x-l 203 MB + YOLOX-m) | 842.9 | 1.2 | 21× slower |
| cv2 decode 1280×720 | 1.2 | — | decode is not the bottleneck |
| 2 spawned worker processes (Holistic IMAGE) | 68.8 → 72.7 eff. | — | **0.95× speedup — no gain** |

Caveats: 4 unique frames (detection cost is roughly content-independent, but a real clip may differ); desktop Xeon vCPU, not Colab's; rtmlib was not tuned (`intra_op_num_threads`), but 89 ms for a 17-kp RTMPose vs 40 ms for Holistic (face+pose+2 hands) is not a tuning artefact at the 2–4× level.

**Implication.** For 95 frames (3.8 s @ 25 fps): 3.8 s here; 1.5 s at 10 Hz. On Colab, where the project measures 8.5 s/clip, the same 10 Hz cut takes it to ~3.4 s (arithmetic, not measured). If extraction is still 89 ms/frame on Colab, check whether frames are being re-resized larger, an instance is recreated per frame, or the Colab CPU is throttled — VIDEO mode and 2 workers are **not** the fix.

---

## 2. Ranked table

Legend — Fit: **High** = do now, hours; **Med** = one focused session, needs validation; **Low/No** = do not start in 4 days or do not use. Evidence: **M** = measured here; **V** = verified from source (fetched); **P** = project-reported.

| # | Tool / technique | URL | License | Solves | Install / use | Expected gain | Evidence | Fit | Risk |
|---|---|---|---|---|---|---|---|---|---|
| 1 | **Hybrid: 10 Hz frame skipping + VIDEO-mode streaming** (no new dep) | https://github.com/google-ai-edge/mediapipe/blob/master/mediapipe/tasks/python/vision/holistic_landmarker.py | Apache-2.0 (MediaPipe) | Extraction cost; live latency | Read frame → resize max side 512 → `detect_for_video(img, ts)` only for frames at 10 Hz (every 2nd–3rd frame of 25–30 fps). See §5 snippet. | 2.5× fewer frames: 3.8 s → 1.5 s/clip (measured 40 ms/frame); live result latency ≈ 1 frame + model ≈ 60–80 ms instead of 3 s post-hoc | M (40.2 ms/frame VIDEO, 40.7 IMAGE; skip arithmetic), P 8.5 s/clip | **High** | Low; re-check dev accuracy after subsampling (32-step resample already smooths this) |
| 2 | **Constrained CTC transcript scorer** (own, 50 lines, numpy/torch; prototype in §5) | this doc, §5 | your code | Sentence decoding over the 101 CSLTR transcripts / 12–40 sign lists; gives margin for Unsure | `ctc_log_likelihood(logp, seq)` for each allowed sequence; pick argmax; reject if margin < τ or mean_ll/frame < τ₂ | Fixes greedy collapse-to-frequent-token and spurious tokens; recovers exact allowed sequences; margin is a free OOD score | M: toy emissions, greedy `I HELP YOU WATER`, constrained `I HELP YOU` (margin 29.8 nats, runner-up `I WATER YOU` −29.8) | **High** | Needs a trained CTC encoder (exists); tune τ on val; ≤101 candidates so cost is negligible |
| 3 | **Rejection stack**: calibrated threshold on max-prob / energy / nearest-centroid distance + out-of-vocab ISL clips as unknowns | https://github.com/henrikbostrom/crepes (optional) | BSD-3 (crepes) | No negative class; unknown signs; "Unsure" is a real output | Compute `p_max`, `energy = -logsumexp(logits)`, and cosine distance to class centroids on held-out signers; choose the threshold at the val point achieving target false-accept; use the other corpus pools (CISLR/INCLUDE/ISLRTC words not in the 12/27) as unknown validation | Makes "Unsure" quantitative and reportable; no retraining | V/P: closed-set softmax confidently misclassifies unknowns in gesture OSR (49.7–74.3% of unknown samples misclassified with high confidence, arXiv 2402.00822) — do not rely on p_max alone | **High** | Low; need unknown clips (use other pools, signer-disjoint) |
| 4 | **Dictionary retrieval over Bridgeconn ISL lexicon** + `pose-format` reader | https://github.com/sign-language-processing/pose | MIT | Unknown-word fallback; "did you mean" candidates; avoids broad-vocab training | `pip install pose-format`; `Pose.read(open(f,'rb').read())` → `pose.body.data` (51×1×576×3) → select pose+2 hands → same normalization as `pipeline/features.py` → pool encoder → cosine kNN over 3,188 clips / 3,095 glosses | Top-k gloss candidates with a distance gate; no training; worked example of retrieval route | V (MIT, 116★, pose lib, `Pose.read`, `normalize()`); P (Bridgeconn 3,188 clips / 3,095 glosses, ~1 example/gloss, no signer field) | **High** | Med: one example per gloss, studio-vs-webcam domain gap; gate on distance, never present as a trained classifier |
| 5 | **Piper offline Hindi TTS** (optional echo / spoken readout) | https://huggingface.co/rhasspy/piper-voices (`hi/hi_IN/pratham`, `priyamvada`, `rohan`) | Repo MIT; **hi_IN `pratham` MODEL_CARD dataset is CC-BY-NC-SA-4.0** | TTS for reverse direction / accessibility readout; offline | `pip install piper-tts`; `python -m piper.download_voices hi_IN-pratham-medium`; `PiperVoice.load('hi_IN-pratham-medium.onnx').synthesize(text)` | **RTF 0.10** on 2 vCPU (0.19 s for 2.02 s audio), load 0.89 s, 63.5 MB, 22.05 kHz | M (installed, downloaded, synthesised) + V (voices present in HF tree, model card license) | Med | Low tech; non-commercial voice licence — check before any commercial use |
| 6 | **Kokoro-82M Hindi voices** (alt TTS) | https://huggingface.co/hexgrad/Kokoro-82M | Apache-2.0 | TTS alt with permissive weights | `pip install kokoro`; `KPipeline(lang_code='h')`, voices `hf_alpha, hf_beta, hm_omega, hm_psi` | Unmeasured; needs espeak-ng/misaki G2P | V (4 `hi` voice files in repo `voices/`; Apache-2.0) | Low | Not benchmarked on CPU; extra G2P dependency |
| 7 | **faster-whisper small.en INT8 + 6-message constrained match** | https://github.com/SYSTRAN/faster-whisper | MIT | Speech→intent reliability for the 6 frozen clerk messages | `WhisperModel('small.en', device='cpu', compute_type='int8')`; then fuzzy-match transcript to the 6 `config/intents.json` strings (reject if below similarity) | Stops off-script ASR output; removes hallucinated text | V (MIT, 27.5k★; README claims up to 4× faster than openai/whisper, INT8) | Med | Low; latency not measured here (~0.5–1.5 s expected for ≤5 s audio on 2 vCPU) |
| 8 | **MediaPipe Tasks Web (JS) HolisticLandmarker** | https://developers.google.com/edge/mediapipe/solutions/vision/holistic_landmarker/web_js | Apache-2.0 | Optional: move extraction to browser WebGL in the offline laptop demo (Python only classifies) | `@mediapipe/tasks-vision`; `HolisticLandmarker.createFromOptions` with `runningMode: 'VIDEO'` and the `.task` file served locally | Unknown; removes Python-side extraction from the laptop budget | V (docs + npm package) | Low | Med: duplicate feature path, two sources of truth; not needed if 10 Hz ingest meets budget |
| 9 | **iSign T5 pose→text** (6 checkpoints: t5-small/base/large ± motion) | https://huggingface.co/manavdhamecha77/iSign-t5-pose-to-text · https://github.com/manavdhamecha77/Sign-Lang-Trans · paper https://arxiv.org/abs/2609.12993 | **No license declared** on weights or repo; training data iSign is CC-BY-NC-SA-4.0 | Full ISL pose→English sentence generation | Needs `pose-format` holistic poses, z-score normalization, T5 (up to large) | Not quantified on card; paper reports T5-small+motion best BLEU on WSLP 2026 shared task (rank 5) | V (HF API: license None, 6 checkpoints, no metrics on card; repo exists, no license; arXiv abstract) | Low | **High**: unclear licence, heavy dependency (transformers + T5-large), preprocessing mismatch with 300-D rows, unverified accuracy on our data |
| 10 | **sign-language-processing/segmentation** (sign + sentence boundaries) | https://github.com/sign-language-processing/segmentation | MIT | Automatic segmentation of continuous signing | `pip install git+https://github.com/sign-language-processing/segmentation`; needs a model via `MODEL_PATH` or `HF_MODEL_REPO` | Unknown; 5.5 M-param CNN+Transformer | V: `dist/2026` in repo contains only docs (no weights); defaults to `HF_MODEL_REPO` env var → weights not published in repo; trained on DGS | **No** | Blocked: no downloadable weights found; do motion-energy or CTC-blank-run segmentation instead |
| 11 | **rtmlib / RTMPose / RTMW / DWPose** (ONNX, no mmcv) | https://github.com/Tau-J/rtmlib | Apache-2.0 (code); COCO-WholeBody weights non-commercial per README | Faster/GPU pose, one model for body+hands (133 kp) | `pip install rtmlib`; `Wholebody(mode='lightweight', backend='onnxruntime', device='cuda')` | CPU: **slower** (89 / 180 / 843 ms per frame measured). T4: not measured; model is 114–203 MB | M (CPU), V (README, Apache-2.0) | **No** on CPU; only as a T4 side-experiment | Also needs keypoint remap + retraining; new layout breaks the 300-D cache |
| 12 | **torchaudio `ctc_decoder`** (flashlight) / **pyctcdecode** / **kenlm** | https://docs.pytorch.org/audio/2.8.0/generated/torchaudio.models.decoder.ctc_decoder.html · https://github.com/kensho-technologies/pyctcdecode | BSD-3 (torchaudio) / Apache-2.0 (pyctcdecode) | Lexicon-constrained CTC | — | **Poor fit for word-level gloss CTC** (tested): lexicon-free returns `[]` without emitted silence token; lexicon mode emitted a word every frame; pyctcdecode concatenated word tokens and unigrams did not constrain; `kenlm` wheel build failed here | M (tests on this VM) | **No** | Would burn hours; use #2 |
| 13 | **Zero-shot VLM sign reading** | https://arxiv.org/abs/2604.11225 (CVPRW 2026) | n/a | "Just use a VLM" | — | Open-source VLMs far behind supervised ISLR under zero-shot prompting; only large proprietary models get substantially higher | V (abstract) | **No** | Consistent with the project's own blind 9-clip result |

---

## 3. Detail by question

### 3.1 Faster pose extraction — what the numbers say

- MediaPipe Holistic Tasks is already a fused, staged pipeline (palm detector → hand landmarks, face detector → face mesh, pose detector → pose landmarks) with tracking in VIDEO mode. On 2 vCPU it ran at 40 ms/frame and **did not get cheaper with smaller input**, so "lower resolution" is not a lever.
- Removing face mesh (Pose + HandLandmarker separately) does **not** help: 15.2 + 23.3 ≈ 38.5 ms, measured 43.6 ms together. ROI-cropping hands also fails (42–47 ms) because each crop pays a detector + landmarker pass.
- `mp.solutions.holistic` legacy is slower here (45.6 ms even at `model_complexity=0`) — do not switch.
- rtmlib is a fine ONNX toolkit but its wholebody models (RTMW/DWPose, 114–203 MB + YOLOX) are GPU models; measured 2–21× slower than MediaPipe on CPU. If a T4 run is attempted, use `Wholebody(mode='lightweight')` with `onnxruntime-gpu` and `det_frequency` via `PoseTracker`; budget an hour and expect a keypoint-layout change.
- What actually reduces wall time: (a) skip decode→infer to the 10 Hz contract (2.5× on 25 fps); (b) process frames as they arrive (latency hidden under capture); (c) if a corpus has cached rows, never re-extract. Parallel processes do not help on 2 vCPU.

### 3.2 Sentence / gloss-sequence decoding

Findings, tested:
- **ASR decoders are character/phone-oriented.** `torchaudio.models.decoder.ctc_decoder(lexicon=..., tokens=..., lm=...)` (needs `flashlight-text`) requires the silence token to appear in `tokens`; with whole-gloss tokens and no emitted `|`, lexicon-free decoding returns empty `words`; with a lexicon whose spelling is one gloss token, n-best output emitted a word on nearly every frame (garbage). `pyctcdecode.build_ctcdecoder(labels, unigrams=[...])` warned "Unigrams and labels don't seem to agree", treated multi-character labels as subword pieces, did not restrict to the vocab, and produced `'YOUIHELPYOUWATERI'`. `kenlm` (`pip install kenlm`) failed to build a wheel on this box (needs cmake/boost).
- **What works: CTC forward scoring of the allowed transcript list.** Because the closed set is tiny (101 CSLTR sentence transcripts, or 12/27/40 signs), compute `log P(seq | logp)` by the standard CTC forward algorithm for every allowed sequence and take the argmax. It marginalises alignments properly, so a spurious low-confidence token that corrupts greedy decode (`WATER` blip) is outvoted by the sequence as a whole. The same function gives (i) a per-frame mean log-likelihood and (ii) the margin between best and runner-up — both usable as rejection scores. Cost: O(K · T · L) with K≤101, L≈4–8, T≤64 → sub-millisecond in numpy.
- **Lexicon via n-gram LM** would need a KenLM-built ARPA from the gloss transcripts; with only 101 sentences an n-gram LM is nearly vacuous. Skip.
- **Segmentation**: `sign-language-processing/segmentation` (MIT, 5.5 M-param CNN+Transformer, sign + sentence BIO heads, 2026 version) has **no weights in the repo** (`dist/2026/` holds only `README.md`, `EXPERIMENTS.md`; inference resolves `MODEL_PATH` → `HF_MODEL_REPO` env → baked-in dir). Without published weights it is out. Practical fallback for continuous input: motion-energy thresholding (wrist velocity / hand presence from the 300-D rows) + CTC blank-run boundaries from a Viterbi alignment of the winning transcript; both are a few lines on data you already have.
- **Gloss→text**: for the counter product, map the winning transcript directly to the frozen message template — no MT model. For CSLTR-style output, mapping predicted sentence ID → its gloss sequence → curated English string is deterministic and auditable.

### 3.3 Retrieval

- Bridgeconn ISL dictionary: 3,188 clips / 3,095 glosses, mediapipe `.pose` (51×1×576×3) + DWPose npz + JSON, ~1 example per gloss, no signer labels (project notes). Best used as a **retrieval gallery**: `pose-format` reads it, your existing 96-D/136-D normalization + encoder produces embeddings, cosine kNN returns top-k glosses with a distance gate → "Unsure" when the nearest distance exceeds a calibrated threshold. This gives coverage for words outside the 12-sign vocative with zero new training data; it is not a classifier and should not be scored as one.
- Sentence-level retrieval over the 687 CSLTR clips (101 sentences) is the same idea with pooled encoder features — a cheap baseline that is also a natural fallback when CTC confidence is low (rank candidates by both).
- SignSeek (arXiv 2609.03695, Sep 2026) is the current SOTA framing for dictionary retrieval (contrastive training with articulator masking, 266K samples / 5.7K glosses, zero-shot transfer to unseen BSL); no code/weights found in a GitHub search, so cite it as motivation for retrieval+margin, not as a dependency.

### 3.4 Rejection / negative class

- Evidence that max-softmax alone is unreliable: in open-set gesture recognition studies, closed-set softmax classifiers misclassify unknown gestures with high confidence (49.7–74.3% of unknown samples; arXiv 2402.00822, WiFi-BVP features). Expect the same for signs.
- Recommended stack (cheap, all on existing outputs): pose gates already in `pipeline/features.py` (min usable frames, shoulder visibility, hand presence) → classifier score (p_max and energy `-logsumexp(logits)`) → embedding distance (nearest-centroid or kNN) → optional transcript margin from §3.2. Calibrate each threshold on held-out signers at a chosen false-accept rate and report reject rates on knowns and unknowns separately.
- Negative data: mine idle/non-signing windows from existing recordings for `IDLE`, and use **out-of-vocabulary ISL clips from other pools** (CISLR/INCLUDE/ISLRTC words absent from the 12/27 classes) as `UNKNOWN-SIGN` validation. Do not train only on "no hands" negatives — the hard case is "hands up, wrong sign".
- Conformal prediction: `crepes` (BSD-3, 588★) implements split/Mondrian conformal classifiers and prediction sets; use it only if you want distribution-free coverage numbers. A split-conformal threshold on a signer-disjoint calibration set is the same idea in 5 lines.

### 3.5 Deployment / latency budget

- Model inference is milliseconds (project); extraction is the whole budget. At 40 ms/frame and the 10 Hz contract: 30 frames per 3 s window → 1.2 s of CPU for a full window, but streaming means the result is ready one frame after the sign ends (~40 ms + model). A post-hoc 30-frame batch is ~1.2 s, inside the 2 s p95 target on this VM class; a 25 fps 3.8 s clip post-hoc is 3.8 s and **misses** it — another reason to sample at 10 Hz.
- ONNX/INT8: models are already tiny; export (`torch.onnx.export`, `onnxruntime.quantization.quantize_dynamic`) is packaging, not latency. Not benchmarked — do not spend the 4 days here.
- Demo: Gradio (Apache-2.0) is local-first (`share=False` by default), webcam via `gr.Image(sources=["webcam"])`; FastAPI + a static page is equally fine for localhost. HF Spaces free CPU (2 vCPU / 16 GB, sleeps when idle) is usable for a reviewer demo but not for the offline counter; no model weights need to leave the laptop.
- TTS: Piper hi_IN works offline at RTF 0.10 (measured). For the six fixed clerk messages the existing human-recorded clips remain better than TTS; use TTS only if the product needs spoken echo for a blind/low-vision user. Kokoro-82M has four Hindi voices under Apache-2.0 if a more permissive voice is needed, but is untested here. Reverse-direction STT: faster-whisper INT8 (MIT) + constrained matching to `config/intents.json`.

### 3.6 2024–2026 papers / repos that touch this

| Item | What it is | Code / weights | Fit |
|---|---|---|---|
| iSign benchmark (ACL 2024 Findings, https://exploration-lab.github.io/iSign/) | ISL benchmark: SignVideo2Text, SignPose2Text, Text2Sign, gloss recognition | HF dataset `Exploration-Lab/iSign` (CC-BY-NC-SA-4.0) includes `iSign-poses_v1.1_part_*`, videos, CSVs | Poses + text are the useful part for a sentence-level experiment; dataset licence non-commercial; size large |
| iSign T5 pose→text (arXiv 2609.12993, Sep 2026) | T5-small/base/large ± motion features, pose encoder; WSLP 2026 shared task, 5th on SLT leaderboard | HF `manavdhamecha77/iSign-t5-pose-to-text` (no licence); code `manavdhamecha77/Sign-Lang-Trans` (no licence); pose-format input | Low in 4 days; high risk |
| PoseStitch-SLT (arXiv 2511.00270) | Pose-stitching augmentation for low-resource SLT (ISL, ASL) | `Exploration-Lab/PoseStich-SLT`, MIT | Augmentation ideas for the 101-sentence set; not a drop-in |
| Multilingual SLT with pose transformers (WSLP 2025, ACL Anthology 2025.wslp-main.5) | Joint training across German/Greek/Argentinian/Indian; two-stage pretrain→finetune beats naive joint | Paper says code released; link not verified | Confirms pose-only MediaPipe pipelines are standard; no immediate artefact |
| Sanvaad (arXiv 2512.06485) | ISL MediaPipe recognition + voice-to-sign GIF phrases + Streamlit | System paper; no code/weights link verified | Architectural precedent for the two-way counter, not a component |
| SignSeek (arXiv 2609.03695) | Contrastive dictionary retrieval, zero-shot to unseen BSL | No repo found | Motivation for retrieval + margin |
| Sign Language Recognition in the Age of LLMs (arXiv 2604.11225, CVPRW 2026) | Zero-shot VLM ISLR on WLASL300 | Code public per abstract | Evidence against a VLM shortcut |
| OpenHands / INCLUDE (vendored, `vendor/OpenHands`, Apache-2.0) | 263-word INCLUDE classifier | Local checkpoints | Existing fallback; not new |

---

## 4. Top 5 for the next 4 days

1. **Cut extraction to 10 Hz and stream it (½ day).** Change the extractor/replay to feed only 10 Hz frames into a single VIDEO-mode `HolisticLandmarker`, and in the app feed frames as they arrive. Expected: 2.5× fewer frames; live latency ~40 ms/frame instead of a post-hoc window. Re-measure dev accuracy on the subsampled cache.
2. **Add constrained transcript scoring + margin to the CTC model (½–1 day).** Run the §5 function over the 101 train-supported transcripts; report top-1, exact-sequence and WER against greedy on the same 108-val split, and use the margin/mean-LL for "Unsure". Same code works for 12/27/40-sign lists.
3. **Calibrate an Unsure stack with real unknowns (1 day).** Threshold p_max/energy/centroid distance on signer-disjoint calibration; validate with out-of-vocabulary ISL clips from the other pools; report known reject-rate and unknown accept-rate. This directly answers the "no negative class / unknown signs" gap and is defensible in the report.
4. **Wire Bridgeconn retrieval as the fallback (½ day).** `pose-format` → features → kNN over 3,188 clips; show top-3 glosses only when distance is under threshold, otherwise "Unsure". Do not claim accuracy from it.
5. **Freeze the demo path and measure end-to-end (½ day).** Gradio local, Piper hi_IN only if spoken echo is in scope (RTF 0.10), faster-whisper + 6-message matching. Record p50/p95 over ~20 runs; confirm <2 s on the target laptop/VM.

Skip: rtmlib/RTMPose on CPU, torchaudio/pyctcdecode/kenlm decoders, segmentation package (no weights), iSign T5 for the demo path, VLMs.

---

## 5. Quick test commands + verified prototype

All commands below were run in a Python 3.9 venv on this VM (`env -u PYTHONPATH` only needed because of this shell's Hermes path; not needed on Colab).

```bash
# 1) Minimal verified stack (MediaPipe + ONNX Runtime)
pip install "numpy==1.26.4" "opencv-python-headless==4.10.0.84" "protobuf<5" "mediapipe==0.10.21" "onnxruntime==1.19.2"
python -c "import mediapipe, onnxruntime, cv2; print(mediapipe.__version__, onnxruntime.__version__)"

# 2) Holistic VIDEO mode, 10 Hz sampling, one instance (drop-in shape for pipeline/extract.py)
python - <<'PY'
import cv2, mediapipe as mp
from mediapipe.tasks import python as mpp
from mediapipe.tasks.python import vision
opts = vision.HolisticLandmarkerOptions(
    base_options=mpp.BaseOptions(model_asset_path="models/holistic_landmarker.task"),
    running_mode=vision.RunningMode.VIDEO, output_segmentation_mask=False)
lm = vision.HolisticLandmarker.create_from_options(opts)
cap = cv2.VideoCapture("clip.mp4"); fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
step = max(1, round(fps / 10.0)); i = 0; t = 0
while True:
    ok, fr = cap.read()
    if not ok: break
    if i % step == 0:
        h, w = fr.shape[:2]; s = min(1.0, 512.0 / max(h, w))
        if s < 1: fr = cv2.resize(fr, (int(w * s), int(h * s)))
        img = mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(fr, cv2.COLOR_BGR2RGB))
        res = lm.detect_for_video(img, int(t * 1000)); t += 100      # 100 ms tick == 10 Hz
        # res.pose_landmarks / left_hand_landmarks / right_hand_landmarks -> landmarks_to_row(res)
    i += 1
PY

# 3) rtmlib (only if you have a GPU; on 2 vCPU it measured 89-843 ms/frame)
pip install rtmlib
python -c "from rtmlib import Wholebody; wb=Wholebody(mode='lightweight', backend='onnxruntime', device='cpu'); print(wb(__import__('cv2').imread('frame.jpg'))[0].shape)"

# 4) Piper offline Hindi (RTF 0.10 measured; 63.5 MB voice)
pip install piper-tts
python -m piper.download_voices hi_IN-pratham-medium
python -c "from piper import PiperVoice; v=PiperVoice.load('hi_IN-pratham-medium.onnx'); print(sum(len(c.audio_float_array) for c in v.synthesize('कृपया अपना आई कार्ड दिखाइए।'))/22050,'s audio')"

# 5) Optional conformal / CTC decoder experiments
pip install crepes                         # BSD-3
pip install torch==2.4.1 torchaudio==2.4.1 --index-url https://download.pytorch.org/whl/cpu
pip install flashlight-text                # torchaudio ctc_decoder backend (tested: not suited to word-level gloss tokens)
pip install pyctcdecode                    # installed OK; unigrams do not constrain gloss tokens (tested)
```

**Verified prototype — constrained CTC scoring (no dependencies beyond numpy):**

```python
import numpy as np
NEG = -1e30

def _lse(a, b):
    m = max(a, b)
    if m <= NEG / 2: return NEG
    return m + np.log(np.exp(a - m) + np.exp(b - m))

def ctc_log_likelihood(logp, seq, blank=0):
    """log P(seq | logp): (T,V) natural-log probs; CTC forward, alignments marginalised."""
    T, V = logp.shape; L = len(seq)
    if L == 0: return float(logp[:, blank].sum())
    ext = np.full(2 * L + 1, blank, dtype=int); ext[1::2] = seq
    S = len(ext); alpha = np.full(S, NEG)
    alpha[0] = logp[0, blank]; alpha[1] = logp[0, ext[1]]
    for t in range(1, T):
        nxt = np.full(S, NEG)
        for s in range(S):
            v = alpha[s]
            if s > 0: v = _lse(v, alpha[s - 1])
            if s > 1 and ext[s] != blank and ext[s] != ext[s - 2]: v = _lse(v, alpha[s - 2])
            nxt[s] = v + logp[t, ext[s]] if v > NEG / 2 else NEG
        alpha = nxt
    return float(_lse(alpha[S - 1], alpha[S - 2]))

def constrained_decode(logp, candidates, blank=0):
    """candidates: list of token-id tuples; returns (best_index, {mean_ll_per_frame, margin, all})."""
    scored = sorted(((ctc_log_likelihood(logp, list(s), blank), i) for i, s in enumerate(candidates)), reverse=True)
    best, bi = scored[0]; second = scored[1][0] if len(scored) > 1 else NEG
    return bi, {"mean_ll_per_frame": best / len(logp), "margin": best - second, "all": scored}
```

Tested output on a toy 24-frame, 6-token emission where frames are `I`, `HELP`, `YOU` plus a 2-frame low-confidence `WATER` blip:

```
greedy       : ['I', 'HELP', 'YOU', 'WATER']
constrained  : ['I', 'HELP', 'YOU']   mean_ll/frame -0.783   margin 29.78
   I HELP YOU -18.78 | I WATER YOU -48.57 | I YOU HELP -48.79 | I HELP COLLEGE -56.47 | I -93.21
```

---

## 6. Negative results (do not repeat)

- Holistic Tasks IMAGE vs VIDEO: no speed difference (40.7 vs 40.2 ms/frame).
- Smaller input (256/384) for Holistic: no speed gain (internally resized).
- Legacy `mp.solutions.holistic`, even `model_complexity=0`: slower (45.6 ms).
- Splitting Pose + Hands, or ROI-cropping hands: equal or slower (42–47 ms).
- Two parallel extraction processes on 2 vCPU: 0.95× (no gain).
- rtmlib/RTMPose/RTMW on CPU: 2–21× slower than MediaPipe; only plausible on a T4, with a new keypoint layout.
- torchaudio `ctc_decoder` / `pyctcdecode` for word-level gloss tokens: unsupported / non-constraining (tested); `kenlm` wheel build failed here.
- `sign-language-processing/segmentation`: no weights published in the repo; `dist/2026` contains docs only.
- `sign-language-translator` (PyPI, Apache-2.0): Pakistani Sign Language + Hindi text, not ISL — do not use its sign assets.
- VLM zero-shot ISLR: open-source VLMs far behind supervised classifiers (arXiv 2604.11225); matches the project's blind 9-clip failure.

---

## 7. Sources and verification

| Source | Verified how | Status |
|---|---|---|
| mediapipe 0.10.21 tasks API (Holistic/ Pose/ Hand), legacy solutions | installed and benchmarked | measured |
| rtmlib (Apache-2.0, 719★) | GitHub API + README fetched + installed + benchmarked | verified |
| torchaudio 2.4.1 `ctc_decoder` + `flashlight-text` | installed; toy decode run | measured (negative) |
| pyctcdecode 0.5.0 | installed; toy decode run | measured (negative) |
| `kenlm` | pip build failed (no cmake wheel) | measured (negative) |
| pose-format (MIT, 116★) | GitHub page + README fetched | verified |
| sign-language-processing/segmentation (MIT, 19★) | README + `bin.py` + `dist/2026` contents checked | verified (no weights) |
| `Exploration-Lab/iSign` dataset | HF API: CC-BY-NC-SA-4.0, pose parts + CSVs listed | verified |
| `manavdhamecha77/iSign-t5-pose-to-text` | HF API: license None, 6 checkpoint dirs; page fetched; paper abstract fetched | verified (licence risk) |
| `manavdhamecha77/Sign-Lang-Trans` | HTTP 200, README fetched; no licence metadata | verified |
| arXiv 2609.12993, 2512.06485, 2604.11225, 2609.03695, 2511.00270; ACL 2025.wslp-main.5; arXiv 2402.00822 | abstracts/anthology pages fetched | verified |
| Piper `hi_IN-pratham-medium` | voice downloaded, synthesised (RTF 0.10); MODEL_CARD shows CC-BY-NC-SA-4.0 dataset | verified |
| Kokoro-82M (Apache-2.0) | HF API + 4 `hi` voice files listed | verified (not benchmarked) |
| crepes (BSD-3, 588★), faster-whisper (MIT), Gradio (Apache-2.0) | GitHub API | verified (not benchmarked) |
| HF Spaces free CPU 2 vCPU / 16 GB | docs page fetched | verified |
| Bridgeconn statistics, CSLTR/ISL500/INCLUDE numbers | project notes (`sign-language-pose-recognition` skill, `docs/inbox/`) | project-reported, not re-measured |

**Open questions / not verified:** rtmlib throughput on a Colab T4 with `onnxruntime-gpu`; iSign T5 accuracy on our pose layout; Kokoro Hindi latency on CPU; whether the Colab 8.5 s/clip figure is CPU throttling or an extractor detail (worth a 5-minute per-frame timer on the real extractor).
