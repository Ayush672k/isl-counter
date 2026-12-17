# Models / checkpoints recon — ISL sign→text, 4 days

Date: 2026-12-17 · Scope: pretrained checkpoints we can fine-tune or deploy (ISL-specific, multilingual sign, pose backbones, SLT seq2seq), sign/lexicon retrieval models, toolkits, hosted options; licences, input format, vocab, params, run instructions, 4-day fit.
Everything below is either **verified by downloading / loading the artifact on the VM** or **fetched from the source page/API on 2026-12-17**; project-reported numbers are labelled *paper-reported*. Anything I could not check is explicitly marked **UNVERIFIED**. No metric or URL is from memory.

Verification box: 2 vCPU, 7 GB RAM, Python 3.14.9, `torch 2.16.0+cpu`, `transformers 4.57.6` (a venv under `~/.hermes/cache/scratch/venv_t`). Checkpoint sizes are the bytes served by HF/GitHub/W&B on 2026-12-17.

Artifacts downloaded and inspected: `include_small.pth` (INCLUDE/W&B), OpenHands `include_bert.zip`, `include_lstm.zip`, `include_metadata.zip`, `wlasl_bert.zip`, `wlasl_metadata.zip` (all in `~/.hermes/cache/scratch/models/`).

---

## 0. Bottom line

1. **The only ISL-native, pose-input, 263-word checkpoints found with a verifiable contract are the INCLUDE family**: INCLUDE-small transformer (keypoint-only, 3.85 M params, 46.2 MB, 134-D/frame, 263 classes) and OpenHands `include_bert` / `include_lstm` (3.83 M / 1.64 M params, 42.1 / 18.8 MB, 54-D/frame, 263 classes, Apache-2.0). I **loaded INCLUDE-small in torch and ran a forward pass**: strict load (0 missing, 0 unexpected), input `(B,T,134)` → `(B,263)`, **21.8 ms** for `B=2,T=32` on 2 CPU cores. That is the recommended base model to continue-train.
2. **INCLUDE-small is cheap to continue-train.** The whole decoder is a 2-layer, 4-head, 256-d transformer over 134 keypoint features (per-frame pose 25×2 + 2 hands 21×2 = 134). Head `l2` is `(263,256)` and can be resized to your union vocabulary; the paper trained on 4,287 clips/263 signs. The released weight is the `no_cnn` variant, so it consumes keypoints only — no RGB encoder.
3. **Transfer backbone with more vocabulary**: OpenHands `wlasl_bert` (2.10 M params, 23 MB, 3-layer BERT, 2000 ASL classes, 27-point pose input, 120 frames). Same architecture family as `include_bert`, so weights/ideas port directly.
4. **Only released ISL sentence-level pose→text family found: `manavdhamecha77/iSign-t5-pose-to-text`** (6 checkpoints: t5-small/base/large × spatial / +motion). Smallest usable: `t5-small-motion`, 242 MB T5 + 1.1 MB pose encoder. *Paper-reported*, 1,887-example iSign 10 % held-out split: **BLEU 0.298, chrF 14.73, ROUGE-1 8.69, ROUGE-L 7.67** (t5-small-motion); the team's WSLP-2026 SLT entry ranked **5th of 5 listed teams** (official chrF 0.13, ROUGE-L 0.07, **BLEU-4 0.00**). **No licence on the weights** (dataset is CC-BY-NC-SA-4.0, gated). Input is 300-D/frame holistic (pose 33 + hands 21+21, each x,y,z,confidence) or a `.pose` file; JSON list of frames with `keypoints` also accepted.
5. **"Broad vocabulary without training from scratch" is a retrieval problem, and the evidence is strong.** WSLP-2026 ISLR was a **4,361-way one-shot** task (526-clip official test, 9 teams): the winner scored **0.728 top-1**; the findings state the working systems "are retrievers, not 4,361-way classifiers", and every accepted paper used an external ISL/ASL corpus or a CISLR reference bank. One accepted paper reports 0.6825 top-1 / 0.7357 top-10 via PCA-whitened nearest-exemplar retrieval, and measured PCA whitening of a frozen cross-corpus encoder as worth **+18.85 points** on a leave-one-out gallery. CISLR uses the same prototype/one-shot idea over **4,700 words**. For us: the Bridgeconn ISL dictionary (**3,077 glosses, CC-BY-SA-4.0, pose-format `.pose` included**, 7.1 GB) is a ready exemplar bank.
6. **No honest free hosted ISL API.** `iSign-t5-pose-to-text` has no HF inference-provider mapping (API field `inferenceProviderMapping: {}`). sign.mt is now Rylo Translate (free web app, not ISL-verified). `pip install openhands` today installs the *OpenHands coding-agent CLI* (PyPI `openhands 1.16.0`), **not** the sign-language library — install the sign library from GitHub.
7. **Licence correction to `STUDY.md`**: the INCLUDE dataset's Zenodo record lists **CC-BY-4.0**, not non-commercial. INCLUDE code is MIT; the OpenHands checkpoints are Apache-2.0. iSign (and therefore iSign-T5), Uni-Sign, CISLR, SignVerse-2M are CC-BY-NC(-SA); WSLP-2025 dataset is CC-BY-NC-**ND**; Bridgeconn dictionary/bibles are CC-BY-SA.
8. **Input-format bridge is one small function**: our extractors already store the 300-D MediaPipe Holistic superset (`pose 33×4 | LH 21×4 | RH 21×4`), which is exactly the order both INCLUDE (subset → 134-D) and OpenHands (27-point preset → 54-D) and iSign-T5 (full 300-D) expect. Six lines of numpy, no re-extraction.

---

## 1. Ranked top picks

| # | Model / asset | Licence | Input | Vocab | Params / size | Evidence | 4-day fit |
|---|---|---|---|---|---|---|---|
| 1 | **INCLUDE small transformer** (`include-no-cnn`, W&B) | MIT code; weights on W&B (no separate licence); INCLUDE data CC-BY-4.0 | 134-D pose/frame, ≤256 frames | 263 ISL words | 3.85 M / 46.2 MB | paper: 85.6 % top-1 (263), 94.5 % (50); **verified load + forward** | **Best.** Continue-train on union287; base for retrieval encoder |
| 2 | **OpenHands `include_bert`** | Apache-2.0 (code+weights) | 54-D (27 pts), 120 frames | 263 ISL words | 3.83 M / 42.1 MB | config epoch 328 / step 18,094, batch 64, single-GPU | **High.** Alternative head to #1; simpler 54-D pipeline |
| 3 | **iSign-T5 pose→text (`t5-small-motion`)** | none stated (iSign data NC-SA) | 300-D/frame (or `.pose`), 500 frames | open English sentences | 60 M + encoder; 242 MB + 1.1 MB | paper BLEU .298 / chrF 14.73 on 1,887-example iSign 10 % split; WSLP-26 SLT 5th/5, official chrF .13, BLEU-4 0.00 | **High as offline experiment**; only ISL SLT checkpoint |
| 4 | **Bridgeconn ISL dictionary** | CC-BY-SA-4.0 | `.pose` (MediaPipe) + dwpose npz + mp4 | **3,077 glosses**, 2.5 h | 7.1 GB dataset | card + README fetch (2026-12-17) | **High.** Retrieval exemplar bank with no training |
| 5 | **OpenHands `wlasl_bert`** | Apache-2.0 | 54-D (27 pts), 120 frames | 2000 ASL classes | 2.10 M / 23 MB | l2 shape `(2000,96)`; ASL splits `asl100/300/1000/2000` shipped | **Medium.** Transfer init / cross-lingual encoder |
| 6 | **OpenHands `include_lstm`** | Apache-2.0 | 54-D, 120 frames | 263 ISL words | 1.64 M / 18.8 MB | epoch 294 / step 63,719 | **Medium.** Cheap baseline; weaker than BERT on long sequences |
| 7 | **INCLUDE large transformer** (`include-no-cnn`, W&B) | same as #1 | 134-D, ≤256 frames | 263 ISL words | 205.8 MB (4-layer, 512-d) | W&B run `include-no-cnn/1nywb73r` | **Medium.** Only if small underfits union287 |
| 8 | **Bridgeconn ISL Bible corpus** | CC-BY-SA-4.0 | mp4 (parallel English text) | 1,958 videos, 38 h | — | dataset card | **Medium/Low.** Sentence-level corpus; needs segmentation + pose extraction |
| 9 | **Multilingual text encoders** (`sentence-transformers/LaBSE`, `paraphrase-multilingual-MiniLM-L12-v2`, `ai4bharat/IndicBERTv2-MLM-only`) | Apache-2.0 / Apache-2.0 / MIT | text | — | 470.9 M / 117.7 M / — | HF API metadata (`safetensors.total`) | **High for lexicon matching.** For gloss↔phrase mapping, not sign input |
| 10 | **OpenHands `wlasl_bert` + INCLUDE mix via `PoseSelect` presets** | Apache-2.0 | 54-D | 263 ISL ∪ 2000 ASL | — | same weight layout | **Low.** Multi-head resizing adds days of debugging |

*Fit verdicts assume free Colab T4 15 GB + 8 GB VM CPU; no paid APIs.*

---

## 2. Detail cards

### 2.1 INCLUDE small transformer (`include-no-cnn`, 46.2 MB) — primary base

- **URLs**: code https://github.com/AI4Bharat/INCLUDE · weight (W&B) `https://api.wandb.ai/files/abdur-ai4bharat/include-no-cnn/2kuznb3t/augs_transformer.pth` · label map `label_maps/label_map_include.json` · dataset https://zenodo.org/record/4010759 (DOI 10.1145/3394171.3413528).
- **Licence**: code MIT (LICENSE in repo). The W&B weight has no separate licence statement; the underlying dataset is **CC-BY-4.0** (Zenodo API, 2026-12-17, file 1.43 GB).
- **Input**: per-frame vector of **134 floats = 25 upper-body pose (x,y) + left hand 21 (x,y) + right hand 21 (x,y)**. From `dataset.py`: `final_data = concat(pose(50), hand1(42), hand2(42))`, coordinate scale is **pixels** (x × 1920, y × 1080 defaults), zero-padded to `max_frame_len=200`; no normalisation at eval. Order = `pose`, `hand1`, `hand2`; hand1/hand2 are the signer's hands as assigned by `generate_keypoints.py` (nearest wrist logic).
- **Vocab**: 263 words (lowercased alpha-only keys, e.g. `"biglarge"`, `"thankyou"`-style concatenations possible); INCLUDE-50 subset is the paper's rapid-eval set. Train/test split CSVs ship with OpenHands (`Train_Test_Split/train_include.csv` 3,475 rows, `test_include.csv` 817 rows — verified by line counts).
- **Params / size**: **3,848,967 params**, 46,230,805 bytes (file contains Adam state ×3). Verified: `l1 (256,134)`, `l2 (263,256)`, 2 layers, 4 heads, hidden 256, max_pos 256.
- **Evidence** (*paper-reported*, ACM MM 2020 abstract): 4,287 videos, 0.27 M frames, 263 word signs, 15 categories; best model 94.5 % INCLUDE-50, **85.6 % INCLUDE**; that best model used "a pre-trained feature extractor and encoder and only trains a decoder". The released W&B weights are the **`no_cnn`** keypoint-only variant of the small transformer — its exact accuracy is **UNVERIFIED** (not measured here).
- **How to run (verified in this session)**: checkpoint dict keys are `['model','optimizer','scheduler','score']`; load `ck['model']` into the repo's `Transformer` (`models/transformer.py`) with `hidden_size=256, num_attention_heads=4, num_hidden_layers=2, max_position_embeddings=256, input_size=134`, `n_classes=263`.
  - On torch 2.16 + transformers 4.57, `BertLayer` needs `config._attn_implementation = "eager"` set manually if you build `BertConfig` yourself. On `transformers 5.x`, `BertLayer`'s attention forward changed and the repo code **fails** (`IndexError` in `eager_attention_forward`) — pin `transformers<5` on Colab.
  - `torch.load(..., weights_only=True)` fails because `score` holds a `numpy.core.multiarray.scalar`; either `weights_only=False` (we pre-inspected the pickle with an inert stub unpickler: only tensor storages, optimizer state, numpy scalar) or pop `score` first.
  - Result here: `load_state_dict(strict=True)` → 0 missing / 0 unexpected; `forward(torch.randn(2,32,134)).shape == (2,263)`; 21.8 ms CPU.
- **Continue-training**: yes. Replace `l2` with `Linear(256, N_union)`, freeze nothing (3.85 M fits any T4), use their `eval`-style pixel preprocessing, and keep `max_frame_len ≤ 200` (position embeddings 256). To widen vocab cheaply, class-incremental: train head on new classes while replaying INCLUDE rows.
- **Fit**: **best** — ISL-native, keypoint-only, 46 MB, runs on CPU, smallest embedding (256-d, max-pooled) already usable for retrieval.
- **Risk**: released checkpoint is `no_cnn` and its accuracy is unknown; preprocessing quirks (pixel scaling by 1920×1080, no normalisation) must be reproduced exactly; `transformers` version pin; label strings are lowercased/no-spaces.

### 2.2 OpenHands `include_bert` (42.1 MB) and `include_lstm` (18.8 MB)

- **URLs**: https://github.com/AI4Bharat/OpenHands · releases tag `checkpoints_v1` → `include_bert.zip`, `include_lstm.zip`, `include_metadata.zip`, also `wlasl_*.zip`, `autsl_*.zip`, `csl_*.zip`, `gsl_*.zip`, `devisign_*.zip`, `lsa64_*.zip`; arXiv 2110.05877; NeurIPS 2022 D&B "Addressing Resource Scarcity across Sign Languages…" (multilingual pretraining + unified-vocabulary datasets).
- **Licence**: **Apache-2.0** (repo `LICENSE.txt`); paper tells users to check each dataset's own licence (INCLUDE is CC-BY-4.0, WLASL is a research licence).
- **Input**: 75-point MediaPipe Holistic pose → `PoseSelect(preset="mediapipe_holistic_minimal_27")` = indices `[0,2,5,11,12,13,14, 33,37,38,41,42,45,46,49,50,53, 54,58,59,62,63,66,67,70,71,74]` (7 pose + 10 per hand) → 27 pts × (x,y) = **54-D**; `PoseUniformSubsampling(num_frames=120)`; `CenterAndScaleNormalize(reference_points_preset=shoulder_mediapipe_holistic_minimal_27)`; tensor layout `(C=2, T=120, V=27)` → flattened to 54. Config verified in `include/bert/config.yaml` (train pipeline).
- **Vocab**: 263 INCLUDE words. `wlasl_bert` = 2000 ASL glosses (`splits/asl2000.json`, label lists in `splits/asl{100,300,1000,2000}.json`).
- **Params**: `include_bert` **3,826,560** (6-layer, 6-head BERT, hidden 96, max_pos 121, CLS token), 42.1 MB zip-to-unzip ckpt `epoch=328-step=18094.ckpt`; `include_lstm` **1,638,407** (4-layer bi-LSTM hidden 128 + attention), 18.8 MB, `epoch=294-step=63719.ckpt`; `wlasl_bert` **2,103,177** (3-layer BERT, hidden 96, `l2 (2000,96)`), 23.1 MB.
- **Training evidence** (from shipped configs): INCLUDE-bert: Adam lr 1e-4, batch 64, max_epochs 1500 with early stopping (best at epoch 328 = 18,094 steps) — **single-GPU scale**. INCLUDE-lstm: batch 16, best at epoch 294 = 63,719 steps. (I did not extract the published INCLUDE accuracy from the OpenHands paper — **UNVERIFIED** number; configs and epoch counts are verified.)
- **How to run**: clone repo, `pip install -r docs/requirements.txt`; but the library's last push is **2023-03-15** and `pytorch-lightning>=1.5` code is 1.x-era, so expect friction on Colab's Python 3.12 / lightning 2.x. **Warning**: `pip install openhands` now installs an unrelated coding-agent CLI (`openhands 1.16.0`, Python `==3.12.*`); install the sign library only via `pip install git+https://github.com/AI4Bharat/OpenHands` or just copy the ~60-line model definition (pose-flattener + `transformers.BertModel`-style decoder) and load `state_dict`.
- **Fit**: **high** as a drop-in alternative to #1 with Apache-2.0 clarity and a 27-point input (faster, less sensitive to missing hands).
- **Risk**: old dependency stack; requires switching the live extractor/adaptor to the 27-point preset; no verified accuracy on our data yet.

### 2.3 `manavdhamecha77/iSign-t5-pose-to-text` — only ISL pose→English checkpoint family

- **URLs**: https://huggingface.co/manavdhamecha77/iSign-t5-pose-to-text · code https://github.com/manavdhamecha77/Sign-Language-Translation · paper https://arxiv.org/abs/2609.12993 · shared task https://exploration-lab.github.io/WSLP-2026/ · findings https://aclanthology.org/2026.wslp-1.2.pdf.
- **Licence**: **no licence field on the model card** (API `cardData.license = None`); code repo has no licence; the training data (iSign v1.1 Part AD, 18,867 pose samples) is **CC-BY-NC-SA-4.0, gated (`gated: auto`)**, 260 GB total. Treat weights as research / non-commercial and do not redistribute.
- **Input**: pose sequence; `components = POSE_LANDMARKS, LEFT_HAND_LANDMARKS, RIGHT_HAND_LANDMARKS` with `include_confidence=True` → **300 floats/frame** (33 pose + 21 left + 21 right, each x,y,z,confidence). Z-score per feature over time (`normalize_pose`), pad/truncate to **max_pose_length=500**. Optional motion features = 300-D frame differences concatenated → **600-D** (`t5-small-motion`, `t5-base-motion`, `t5-large-motion`). **A JSON file is accepted** (`{"data":[{"keypoints":[...300 floats...]}, …]}` or a list of such frames) — the JSON branch just flattens `keypoints`, so it must already be 300-D in the order above; no face component.
- **Vocab**: open English sentences (iSign annotations, ~118 k pairs corpus-wide; the released model trained on the 18,867-sample Part AD split). Decoding: beam size 4, length penalty 2.0, max 128 tokens (verified in `inference.py`).
- **Params / size**: T5-small 60 M (`t5-small/t5/model.safetensors` 242.0 MB; pose encoder 0.8 MB); `t5-small-motion` 242 MB + 1.1 MB pose encoder; `t5-base-motion` 891.6 MB + 1.4 MB; `t5-large-motion` 2,950.7 MB + 1.7 MB. Repo total 8.18 GB.
- **Evidence** (*paper-reported*, arXiv 2609.12993, Sep 2026): trained with AdamW, batch 16, grad-accum 2, fp16, lr 5e-4, 10 epochs (large: 3) on **dual H100 NVL**; **t5-small-motion BLEU 0.298 / chrF 14.73 / ROUGE-1 8.69 / ROUGE-L 7.67** on a **1,887-example iSign 10 % held-out split**; spatial-only t5-small = BLEU 0.189 / chrF 14.44, t5-base = 0.154 / 12.81, t5-large = 0.132 / 15.59; leaderboard: team entry `manav_dhamecha` ranked **5th of 5 listed SLT teams** (best 0.17), **official chrF 0.13, ROUGE-L 0.07, BLEU-4 0.00**; findings note this "BLEU-4 of zero with non-zero chrF" means n-gram overlap is vanishingly rare. Authors themselves treat the scores as low and diagnostic.
- **How to run**: `inference/inference.py --pose_file x.pose|.json --model t5-small-motion` using `requirements.txt` from the repo; or import `model.py` (pose encoder → projection into T5 embedding space; T5 is fed `encoder_outputs`, so input length is bounded by the pose encoder's 500 frames, not T5's 512).
- **Fit**: **high for an offline experiment**, not for the demo critical path — there is no licence, no metric on the card (get it from the paper), and it has never seen our 12 counter signs. Useful as a *zero-shot sentence prior* and as the initialisation for a 4-day fine-tune on iSign poses (if we get gated access) or on our own small sentence set.
- **Risk**: gated data (manual/auto approval), no licence, T5 training on T4 is slow (~10 epochs on dual H100 in the paper; T4 would need ~hours to days for a full retrain — fine-tune 2–3 epochs on a few thousand samples is plausible), 300-D order mistakes silently degrade output, and 0.13–0.17 chrF means output is mostly wrong for a demo if shown raw.

### 2.4 Bridgeconn ISL dictionary — the broad-vocabulary lever (no training)

- **URL**: https://huggingface.co/datasets/bridgeconn/sign-dictionary-isl
- **Licence**: **CC-BY-SA-4.0** (card).
- **Contents (card-verified)**: **3,077 separate lexical items/glosses**, one gloss per video, **2.5 hours**, segmented sign videos; per sample a WebDataset tar with `mp4`, `pose-dwpose.npz` (DWPose 2-D frames), **`pose-mediapipe.pose` (pose-format)**, and `json` (`filename`, `transcripts`, `glosses`). 7.1 GB dataset; shards `shard_{00001..00002}-train.tar`; loading example with `webdataset` is on the card.
- **Why it matters**: it is exactly the exemplar bank the WSLP-2026 ISLR result describes. Embed each dictionary pose with a trained pose encoder (e.g. penultimate 256-d of the fine-tuned INCLUDE-small, or the pooled `include_bert` embedding), average-pool after z-score normalisation, L2-normalise, and do cosine kNN. Return top-k as candidate glosses, with force/score gating; optionally join to text embeddings (#2.8) to map glosses to the counter's English phrase list.
- **Evidence that this works at large vocab** (WSLP-2026 findings, `aclanthology.org/2026.wslp-1.2.pdf`): ISLR was **4,361-way one-shot** on a **526-clip blind test**, 9 teams; winner **0.728 top-1**. Findings: "The working ISLR systems in this edition are retrievers, not 4,361-way classifiers. External data, another ISL corpus, ASL pretraining, and CISLR as a reference bank are used by every accepted paper." Retrieval scores reported: 0.6825 top-1 / 0.7357 top-10 (PCA-whitened nearest-exemplar cosine retrieval); 67.11 % top-1 / 70.34 % top-10 (ASL-pretrained metric encoder + cross-signer ISL fine-tune); 65.59 % top-1 (frozen Video-Swin + I3D + SignRep with Procrustes); 66.16 % top-1 (vision + gated Qwen2.5-VL experts). Key ablation: **PCA whitening of a frozen cross-corpus encoder is worth +18.85 points** on a leave-one-out gallery; fine-tuning is worth about the same; once fine-tuned, whitening adds +0.38. Zero-shot RGB ensembles without target adaptation: 16.5–18.6 % top-1; raw MediaPipe landmark kNN: 4.56 % top-1 (so whitening/adaptation matters as much as the encoder). CISLR (EMNLP 2022) reports 4,700 words with a prototype-based one-shot learner.
- **Fit**: **high** — zero training, runs on CPU, extends vocab from 263 to 3,077 immediately.
- **Risk**: one exemplar per gloss (single-signer, no variation) → recall drops for different signers; 2.5 h of footage means many glosses are short; CC-BY-SA **share-alike** applies to derived distributions of the data (not to model weights, but check if we ship the embedding index); poses are MediaPipe Holistic (33+21+21) with confidence — same superset we store.

### 2.5 Transfer backbones without ISL labels

- **OpenHands `wlasl_bert`** (Apache-2.0, 2.10 M, 23 MB, 2000 ASL classes, 3-layer BERT, `l2 (2000,96)`; trained 392 epochs/175,670 steps; 54-D 27-point input, 120 frames) — the most practical transfer init; `asl100/300/1000/2000` gloss splits included in `wlasl_metadata.zip`.
- **Uni-Sign** (https://huggingface.co/ZechengLi19/Uni-Sign, **CC-BY-NC-4.0**): pose-only SLT checkpoints for CSL-Daily (Chinese), How2Sign (ASL), OpenASL (ASL), 1.19 GB each; `wlasl_pose_only_islr.pth` 1.19 GB. Pose-only (they ship pre-extracted CSL-Daily poses); 80 GB repo. ICLR 2025, gloss-free. **Fit: low for 4 days** — Chinese/ASL-only text targets, no ISL, NC, 1.2 GB per checkpoint plus their own pose schema (dimension not verified here); only useful as a generic pose-SLT reference.
- **SPOTER** (https://github.com/maty-bohacek/spoter, code Apache-2.0, WACV 2022): pose-based transformer for WLASL/LSA64; repo ships **skeletal feature data** for WLASL100 and LSA64, **no pretrained weights** (releases page only has `supplementary-data`). Useful as a clean reference implementation (pose augmentation, uniform subsampling), not as a checkpoint source.
- **SignFormer** (https://github.com/EtaEnding/Signformer, code Apache-2.0): "Signformer is all you need: Towards Edge AI for Sign Language" — code only, **no releases / weights**; feature-based edge model. Reference only.
- **SignON `slr-poseformer-isl`** — **not Indian**: `isl` in signon-project is **Irish** Sign Language (SignON's language codes are NGT/VGT/BSL/ISL/LSE; the sibling `slr-poseformer-isl` card states "Irish Sign Language", verified; 5.4 GB `best.ckpt`, **no licence**, no inference-provider). Skip.
- **SignCLIP** (EMNLP 2024, arXiv 2407.01264; HF paper page `numTotalModels: 0`) — no released weights; video-text contrastive pretraining; not actionable in 4 days.

### 2.6 Datasets worth wiring during the 4 days

| Dataset | URL | Licence | Size / shape | Use |
|---|---|---|---|---|
| INCLUDE | zenodo.org/record/4010759 | **CC-BY-4.0** | 1.43 GB; 4,287 videos, 263 signs, 0.27 M frames | 263-class base + fine-tune |
| iSign | hf.co/datasets/Exploration-Lab/iSign | CC-BY-NC-SA-4.0, **gated: auto** | 260 GB total; 4 pose parts × 48.3 GB + 2 video parts; 118 k pairs, 105 signers | SLT fine-tune **if** gated access is granted; Part AD = 18,867 samples used by iSign-T5 |
| CISLR | hf.co/datasets/Exploration-Lab/CISLR (gated) | CC-BY-NC-4.0 | 4,700 words, ~1.5 clips/word | one-shot / retrieval benchmark |
| Bridgeconn dictionary | hf.co/datasets/bridgeconn/sign-dictionary-isl | CC-BY-SA-4.0 | 3,077 glosses, 2.5 h, 7.1 GB, pose-format | exemplar bank for retrieval |
| Bridgeconn sign-bibles-isl | hf.co/datasets/bridgeconn/sign-bibles-isl | CC-BY-SA-4.0 | 1,958 videos, 38 h, parallel English text | sentence-level corpus (needs segmentation + pose extraction) |
| WSLP 2025 shared-task data | hf.co/datasets/Exploration-Lab/WSLP | CC-BY-NC-**ND**-4.0 | task MT/WPP/WR; last modified 2025-08 | avoid for derivatives (ND) |
| SignVerse-2M | hf.co/datasets/SignerX/SignVerse-2M | CC-BY-NC-4.0 | 39,197 videos → 2 M clips, 55+ sign languages; **ISL (`ins`): 3,023 video rows**, no glosses, pose-native | self-supervised pretraining only; no labels |
| ISL dictionary (data.gov.in re-encode) | hf.co/datasets/silentone0725/Indian_Sign_Language_Data.gov_Rencoded | CC-BY-SA-4.0 (re-encode) | 75 GB, 10,000 clips, ~1,700 signs; source: data.gov.in ISL dictionary (GODL) | alternative lexicon video pool |
| ISLTranslate | github.com/Exploration-Lab/ISLTranslate | code repo (dataset via request) | 31 k sentence–translation pairs | **no released checkpoints** (repo has code/data scripts only, verified tree) |
| ISL-40 words (proj. source) | hf.co/datasets/vidit031/isl-isolated-40words | `license: other` | 642 clips, 40 glosses | already in use |

---

## 3. Four-day adaptation plan that these facts support

**D0 — adapter + eval harness (half day).** One function `to_model_input(kp300, W, H, target)`:
- INCLUDE-134: `pose[:25, :2] * [W,H]` (interleaved x,y per point) ++ `LH[:, :2] * [W,H]` ++ `RH[:, :2] * [W,H]`; zero-pad frames to 200. Match INCLUDE's hand1/hand2 wrist assignment.
- OpenHands-54: take points at the 27 preset indices from the 75-point concatenation `[pose(33), LH(21), RH(21)]`; subsample 120 frames; centre/scale on the 27-point shoulder reference.
- iSign-T5-300: `[pose 33 × (x,y,z,conf)] ++ [LH 21 × …] ++ [RH 21 × …]`; z-score per feature; truncate/pad 500.

**D1 — continue-train INCLUDE-small on union287** (263 INCLUDE + our 27, plus CSLTR classes if pose-compatible). Resize `l2` to the union size, class-balanced sampling, 20–40 epochs; measured forward is 21.8 ms for 2×32 frames on 2 CPU cores → T4 cost is data-loading bound (minutes per epoch for ~4 k clips). Save the 256-d max-pooled embedding alongside logits.

**D2 — retrieval layer over the 3,077-gloss Bridgeconn dictionary.** Build a `(3077, 256)` L2-normalised embedding matrix from the `pose-mediapipe.pose` files (stream the WebDataset shards; `pose-format` is MIT, pip `pose-format 0.15.0`). Query = kNN cosine on the live clip embedding; gate by distance (`Unsure`) and by max-prob on the 263-way head. This is the evidence-backed path to "broad vocabulary" (WSLP-2026: 4,361-way one-shot at 0.728 top-1 with retrieval + exemplar bank). Optional text bridge: LaBSE / multilingual-MiniLM to map a gloss to the counter's English phrase list.

**D3 — SLT experiment with iSign-T5-small-motion.** Zero-shot on our 101-sentence CSLTR set; then 2–3 epochs of fine-tune on iSign Part AD (18,867 pairs; needs gated acceptance) or on our own sentences. Report BLEU/chrF against phrase templates, and only put it on the demo path if it beats lookup + LLM polish.

**D4 — freeze, record checksums + licenses in the README; demo from CPU-only artifacts** (INCLUDE-small + retrieval needs no GPU: 46 MB + embedding matrix ≈ 3 MB).

---

## 4. Full table of everything else checked

| Asset | What it is | Licence | Input | Vocab / size | Verdict |
|---|---|---|---|---|---|
| `Hemg/Indian-sign-language-classification` | ViT image classifier, **35 classes = digits 1–9 + A–Z** (verified `id2label`), 687 MB repo | Apache-2.0 | RGB frame | letters, not words | irrelevant to words |
| `meghmodi/Indian-Sign-Language-KairoAI` | TFLite landmark classifier for a children's app; **99.96 % test** on its own landmark CSV | none | landmark CSV | alphabet-level | toy; ignore |
| `cdsteameight/ISL-SignLanguageTranslation` | Keras model trained on INCLUDE (Zenodo 4010759); card says **44 % test acc** | MIT | video (Keras) | 263 words | strictly worse than #1 |
| `gowtham851/indian_sign_language_model` | 39.6 MB weights, no card | none | — | — | unknown; skip |
| `g-magdy/indian_sign_language` | 290 MB, no card | Apache-2.0 | — | — | unknown; skip |
| `likhith22/vaani-isl-sign-to-text` | single 606 MB `checkpoint.pt`, no README/config | none | — | — | **UNVERIFIED**; unknown |
| `sakethchalla/isl-model` (+2) | image-classification, ~9 downloads | none | image | — | toy |
| `tinh2312/SignBart-WLASL-100` (+ variants) | BART-based WLASL classifier | none | video features | 100 ASL words, 6.1 MB | ASL, tiny; reference |
| `signon-project/slt-embedding-to-text` | SignON SLT (5 European SLs incl. **Irish** ISL) | none | pose embeddings | 5.4 GB `best.ckpt` | too big, wrong language, no licence |
| `signon-project/slr-poseformer-isl` | PoseFormer for **Irish** SL | none (repo) | pose | 0 downloads | **trap: `isl` = Irish** |
| `sign/mediapipe-vq`, `sign/signwriting-clip` | pose VQ tokenizer (1.9 GB), SignWriting CLIP (1.8 TB repo) | CC-BY-NC-SA / none | pose / SignWriting | — | not useful here |
| `ZechengLi19/Uni-Sign` | gloss-free SLT/ISLR checkpoints | CC-BY-NC-4.0 | 133-point pose | 1.19 GB each; CSL/ASL | low 4-day fit |
| SignLLM (signllm.github.io) | text→sign *production* LLM | — | text | project page says it will **not be open-sourced** | irrelevant (wrong direction, closed) |
| SignGPT (sign-language-processing/sign-gpt; arXiv 2609.21709) | generating sign from text | repo no licence; HF paper `numTotalModels: 0` | text→pose | no weights released | not usable |
| SignCLIP (arXiv 2407.01264) | multilingual video-text contrastive | no weights (`numTotalModels: 0`) | video | — | not usable |
| SignGemma (Google) | ASL→English open model, announced 2025 | not released; no weights found on HF as of 2026-12-17 (**UNVERIFIED** release status) | — | — | monitor; ASL-only |
| `EtaEnding/Signformer` | edge SLT code | Apache-2.0 | features | **no weights** | reference only |
| `maty-bohacek/spoter` | SPOTER (WACV 2022) | Apache-2.0 code; WLASL100/LSA64 features CC-BY-NC-4.0 | pose | **no pretrained weights** | reference only |
| SignON / SignBank / `pose-format` | toolkits | `pose-format` MIT (PyPI 0.15.0, `>=3.8`) | pose | — | **use `pose-format`** to read Bridgeconn/iSign `.pose` |
| `sign-language-translator` (PyPI 0.8.1) | rule-based text↔sign toolkit | Apache-2.0, `python <3.13` | text/pose | **PSL (Pakistan) lexicon only**, no ISL sign→text model | useful utilities only |
| Hosted APIs | — | — | — | iSign-T5 `inferenceProviderMapping: {}`; no sign model found on HF Inference Providers | none honest for ISL |
| sign.mt | free web translator, acquired by Rylo 2025 | proprietary/free web | video/text | 40+ languages claimed; ISL quality **UNVERIFIED** | demo fallback only, not an API you can rely on |

---

## 5. What I could not verify (do not quote as fact)

- Accuracy of the released **no_cnn** INCLUDE small/large weights on INCLUDE-263/50 (paper numbers 85.6 / 94.5 come from the CNN-feature-extractor model).
- Published INCLUDE accuracy of OpenHands `include_bert` / `include_lstm` (paper tables not extracted this session; configs and epoch counts were).
- That `pip install git+…/OpenHands` works on Colab's Python 3.12 (last commit 2023-03; old lightning stack). Budget 1–2 h or copy the model class.
- iSign-T5 actual quality on our CSLTR-101 and on counter phrases (never run on our data).
- SignGemma release status and any ISL support; sign.mt's ISL quality.
- Whether any HK/tracker of iSign gated access is instant for our HF account (gated: auto — likely instant, not tried because we did not authenticate).

---

## 6. Quick reference: exact numbers to plan with

- INCLUDE-small: **3.85 M** params, `(256,134)`→2 layers→`(263,256)`, **46.2 MB**, 22 ms CPU per 2×32-frame batch.
- OpenHands: `include_bert` 3.83 M / 42.1 MB / 54-D / 263; `include_lstm` 1.64 M / 18.8 MB; `wlasl_bert` 2.10 M / 23.1 MB / 2000 classes / 54-D.
- iSign-T5: t5-small-motion **242 MB + 1.1 MB**, 300→600-D input, 500-frame cap, 128-token output, beam 4; paper BLEU 0.298 / chrF 14.73 on 1,887 iSign examples; WSLP-26 SLT chrF 0.13 (5th of 5 listed), BLEU-4 0.00.
- Bridgeconn: **3,077 glosses**, 2.5 h, 7.1 GB, CC-BY-SA-4.0, `.pose` + dwpose npz per sample; shards `shard_{00001..00002}-train.tar`.
- WSLP-2026 ISLR: **4,361-way one-shot**, 526-clip blind test, 9 teams, best **0.728 top-1** (retrievers; PCA-whitened cross-corpus encoder + exemplar bank).
- INCLUDE dataset: 4,287 videos, 0.27 M frames, 263 signs, 15 categories, 1.43 GB, **CC-BY-4.0**.
- sha256 (first 16 hex) of the downloaded files: `include_small.pth` c25f7e8a4eb6f119 · OpenHands `include_bert` ckpt 1adfd406a727656b · `include_lstm` ckpt 64120471b35926ec · `wlasl_bert` ckpt 4c5f0a606b76f32a. Re-download URLs: `https://api.wandb.ai/files/abdur-ai4bharat/include-no-cnn/2kuznb3t/augs_transformer.pth`, `https://github.com/AI4Bharat/OpenHands/releases/download/checkpoints_v1/{include_bert,include_lstm,wlasl_bert,include_metadata,wlasl_metadata}.zip`.
