# Astra GPU results · 2026-12-17

**MEASURED HERE — public development data only.** [Plan](ASTRA_GPU_PLAN.md) · [aggregate results and checkpoint SHA-256s](astra-gpu-metrics.json) · [previous ISL500 baseline](../phase1/ISL500_BASELINES.md). No change to the product, release gates or frozen extractor. No new evaluation of User013–015 or private recordings.

## What improved

- **CSLTR:** 67/108 correct folders (62.0%, macro-F1 0.574) with three tiny networks and constrained decoding, up 29 clips / 26.9 points from the prior 38/108 TCN. Exact glosses 68/108; WER 131/383 = 0.342. This is mostly recognition of known phrases, **not translation or signer-independent evaluation**. Unconstrained greedy CTC from the same ensemble got only 23/108 exact (21.3%), WER 191/383 = 0.499, still better than prior greedy 3/108, WER 0.867. Prior figures: `CSLTR_RESULTS.md` and `gpu-scripts/csltr_{phrase_clf,ctc}.py` in the scratch hub.
- **ISL500:** on the previous rejection split, the new model and features scored 50/61 vs SVM 35/61. Counting rejects as failures gives 50/81 (61.7%). The separate, predeclared all-track experiment got 69/81 (85.2%, F1 0.850), with at least one hit for every label. This does **not** justify force-classifying missing hands in the counter.
- **Broader words:** prefer a single `word40-tiny` over the bigger Transformer. Across three seeds, mean 74.7%, macro-F1 0.651. Seed 37 had highest top-1 (119/157); seed 23 had highest macro-F1 (0.664) and at least one hit for 35 labels. These are development comparisons, not independent tests. The three-model word average was slower without beating the best single model. Sentence-to-word fine-tuning added just one hit over the same-width scratch run (116 vs 115).
- **Fast phrase option:** `phrase-joint-tiny` seed 17, head only, 63/108 at 1.50 ms CPU. Across three seeds, head mean 57.7%; fusion mean 58.6%, F1 0.530, WER 0.382; greedy mean WER 0.518. Individual seed differences of a few clips are not reliable. Models often fit every training example. No claim of statistical significance or deployment readiness.

## Split and vocabulary audit

- **CSLTR** (101 folders; uniform chance 0.99%): same sorted JSON filenames, Python `Random(0)`, shuffle each folder in insertion order, dev first `max(1, round(.2*n))`. 579/108, no signer IDs. **99** train folders; `i dont agree` and `no need to worry dont worry` occur only in dev. All 108 stay in denominators. One or two dev clips per folder. No exact float32 pose overlap; related takes and repeated signers remain possible. Sorted dev filenames, newline-joined SHA-256 `14590088bc6e5370341f311453c09d81b378f94c532c2ab95e824d817f1184e8`.
- The CSV has 100 distinct gloss sequences: two folders share `WHAT YOU DO`, so gloss exact and folder hits can differ. Of 170 tokens, 116 occur once across folder transcripts; 168 appear in training (`DONT`, `NO` absent). CTC has 171 outputs including blank. **Not 170 independently evaluated signs.** Greedy collapses repeats then removes blank. Head looks up the folder transcript. Lexicon maximizes CTC log-probability over train-supported folders only; fusion adds 0.45 times that log-probability to each folder logit. Ties for identical transcripts use first maximum. Chance for a random one of these 99 options is 1/99 conditional on support. No comparable uniform chance for greedy sequence WER.
- **Word27** (chance 3.70%): train User001–009, dev 010–012. `gate` calls the unchanged `features_from_frames(...,480,480,steps=32)` for eligibility only (154/61); `all` and `tiny` use every track (243/81). Same source poses but a different feature representation from the SVM.
- **Word40** (chance 2.50%): 404/157. ISL500 243/81 as above, INCLUDE 114/29 by filename group, CISLR 47/34 by source video ID, ISLRTC dictionary 0/13. Non-ISL500 `signer` values are filenames, dictionary or category tags, **not verified identities**. Only the ISL500 portion is signer-disjoint. Training covers 40 labels, eight with one training example; dev covers 39 (`home` missing). Seed 37 hit 34 labels: ISL500 68/81, INCLUDE 29/29, CISLR 18/34, dictionary **4/13**. Source/style shortcuts and near-duplicates are plausible.
- No train/dev group or exact pose hash collision; all 642 metadata SHA-256s distinct. **Sensitivity check:** 29 mixed dev items share a metadata perceptual hash with training (24 INCLUDE, four ISL500, one CISLR). Without them, unchanged seed 37 scores **93/128 (72.7%, F1 0.623)** and `word27-tiny` 67/77 (87.0%, F1 0.869) after dropping four. pHash equality does not itself establish duplication. See `phash.json` in run root.
- **INCLUDE transfer:** strict state load, 263-way pretrained head (chance 0.38%), zero additional training. On the 16 overlapping labels in non-INCLUDE dev, 0/42 ISL500 and 0/15 CISLR, 4/57 top-5. Same pipeline on potentially pretraining-exposed INCLUDE dev: 17/24 across six represented labels (supported F1 0.754); sanity check only. **Union287** (chance 0.35%) keeps those 263 rows and appends 24 labels after lowercasing and stripping spaces. All layers fine-tuned on only the 40-word training slice. 95/157, F1 0.477 over the 39 represented dev labels, 0.065 over 287. INCLUDE dev may overlap original pretraining. Retention of other labels is unknown. No evidence for 263- or 287-word coverage.

## MEASURED HERE — fixed final epochs, all candidates

15 T4 training jobs (1,080 epochs; 174.85 s summed training loops), one pretrained probe, two ensembles. Macro-F1 uses all output classes with unsupported labels scored zero; source-level F1 in JSON uses supported truths only. `-trio` averages logits of seeds 17/23/37; time shown is **summed member cost**, not additional training. Other seeds are 17 unless suffixed. Secondary decoders reuse the head row's training. Times are not extraction times.

| Run · decoder | Train/dev | Correct · top-1 | Macro-F1 | Gloss edits/tokens = WER · exact | T4 s total / epoch | CPU / T4 ms | Params |
|---|---:|---:|---:|---:|---:|---:|---:|
| include263 · head | 0/57 | 0/57 (0.0%) | 0.000 | — | — | 32.48 / 1.99 | 3,848,967 |
| phrase-base · head | 579/108 | 55/108 (50.9%) | 0.459 | 176/383 = 0.460 · 56/108 | 15.77 / 0.197 | 2.75 / 1.53 | 623,373 |
| phrase-joint · head | 579/108 | 60/108 (55.6%) | 0.511 | 159/383 = 0.415 · 61/108 | 14.67 / 0.183 | 7.36 / 1.66 | 645,432 |
| phrase-joint · greedy | 579/108 | — | — | 222/383 = 0.580 · 16/108 | — | 8.70 / 1.76 | 645,432 |
| phrase-joint · lexicon | 579/108 | 58/108 (53.7%) | 0.459 | 161/383 = 0.420 · 59/108 | — | 3.61 / 2.31 | 645,432 |
| phrase-joint · fusion | 579/108 | 63/108 (58.3%) | 0.512 | 137/383 = 0.358 · 65/108 | — | 3.66 / 2.23 | 645,432 |
| phrase-joint-tiny · head | 579/108 | 63/108 (58.3%) | 0.512 | 160/383 = 0.418 · 64/108 | 14.69 / 0.184 | 1.50 / 1.47 | 191,928 |
| phrase-joint-tiny · greedy | 579/108 | — | — | 200/383 = 0.522 · 21/108 | — | 1.53 / 1.69 | 191,928 |
| phrase-joint-tiny · lexicon | 579/108 | 57/108 (52.8%) | 0.472 | 161/383 = 0.420 · 58/108 | — | 1.93 / 2.03 | 191,928 |
| phrase-joint-tiny · fusion | 579/108 | 62/108 (57.4%) | 0.516 | 153/383 = 0.399 · 63/108 | — | 1.96 / 2.06 | 191,928 |
| phrase-joint-tiny-s23 · head | 579/108 | 63/108 (58.3%) | 0.526 | 160/383 = 0.418 · 64/108 | 14.50 / 0.181 | 1.54 / 1.52 | 191,928 |
| phrase-joint-tiny-s23 · greedy | 579/108 | — | — | 202/383 = 0.527 · 22/108 | — | 1.54 / 1.56 | 191,928 |
| phrase-joint-tiny-s23 · lexicon | 579/108 | 55/108 (50.9%) | 0.448 | 163/383 = 0.426 · 56/108 | — | 1.93 / 1.93 | 191,928 |
| phrase-joint-tiny-s23 · fusion | 579/108 | 63/108 (58.3%) | 0.521 | 148/383 = 0.386 · 64/108 | — | 2.04 / 2.21 | 191,928 |
| phrase-joint-tiny-s37 · head | 579/108 | 61/108 (56.5%) | 0.508 | 150/383 = 0.392 · 62/108 | 15.03 / 0.188 | 1.48 / 1.50 | 191,928 |
| phrase-joint-tiny-s37 · greedy | 579/108 | — | — | 193/383 = 0.504 · 20/108 | — | 1.52 / 1.61 | 191,928 |
| phrase-joint-tiny-s37 · lexicon | 579/108 | 63/108 (58.3%) | 0.542 | 134/383 = 0.350 · 64/108 | — | 1.96 / 1.96 | 191,928 |
| phrase-joint-tiny-s37 · fusion | 579/108 | 65/108 (60.2%) | 0.551 | 138/383 = 0.360 · 66/108 | — | 1.97 / 2.07 | 191,928 |
| phrase-joint-tiny-trio · head | 579/108 | 66/108 (61.1%) | 0.545 | 152/383 = 0.397 · 67/108 | 44.23 / 0.553 | 4.78 / 4.36 | 575,784 |
| phrase-joint-tiny-trio · greedy | 579/108 | — | — | 191/383 = 0.499 · 23/108 | — | 4.69 / 4.75 | 575,784 |
| phrase-joint-tiny-trio · lexicon | 579/108 | 59/108 (54.6%) | 0.501 | 147/383 = 0.384 · 60/108 | — | 5.14 / 4.80 | 575,784 |
| phrase-joint-tiny-trio · fusion | 579/108 | 67/108 (62.0%) | 0.574 | 131/383 = 0.342 · 68/108 | — | 5.26 / 4.86 | 575,784 |
| phrase-tiny · head | 579/108 | 56/108 (51.9%) | 0.452 | 178/383 = 0.465 · 57/108 | 12.99 / 0.162 | 1.43 / 1.34 | 180,813 |
| union287 · head | 404/157 | 95/157 (60.5%) | 0.065 | — | 36.16 / 0.904 | 60.26 / 1.85 | 3,855,135 |
| word27-all · head | 243/81 | 68/81 (84.0%) | 0.832 | — | 4.57 / 0.065 | 3.00 / 1.43 | 594,883 |
| word27-gate · head | 154/61 | 50/61 (82.0%) | 0.792 | — | 2.95 / 0.042 | 3.09 / 1.47 | 594,883 |
| word27-tiny · head | 243/81 | 69/81 (85.2%) | 0.850 | — | 4.99 / 0.071 | 1.90 / 2.28 | 166,531 |
| word40-all · head | 404/157 | 115/157 (73.2%) | 0.601 | — | 7.36 / 0.105 | 3.16 / 1.50 | 599,888 |
| word40-ft · head | 404/157 | 116/157 (73.9%) | 0.613 | — | 7.27 / 0.104 | 3.18 / 1.44 | 599,888 |
| word40-tiny · head | 404/157 | 116/157 (73.9%) | 0.628 | — | 8.22 / 0.117 | 1.30 / 1.38 | 169,040 |
| word40-tiny-s23 · head | 404/157 | 117/157 (74.5%) | 0.664 | — | 7.91 / 0.113 | 1.81 / 1.34 | 169,040 |
| word40-tiny-s37 · head | 404/157 | 119/157 (75.8%) | 0.663 | — | 7.77 / 0.111 | 3.37 / 1.33 | 169,040 |
| word40-tiny-trio · head | 404/157 | 118/157 (75.2%) | 0.651 | — | 23.89 / 0.341 | 11.38 / 4.16 | 507,120 |

## Method, speed and reproduction

- 300-D Holistic input capped at 600 frames. Interpolate missing observations, normalize upper-body xy around shoulders, append global hand wrists, wrist-relative 3D finger shapes scaled by palm size and two hand masks. Trim with padding around hand activity, resample to 80/48 steps (phrase/word); tiny takes every second sample. Four residual temporal blocks, 128 channels (tiny 64), max and half-window means. Time warp, channel dropout, noise; AdamW, cosine, smoothed CE, optional 0.25 × CTC. 80 phrase / 70 word epochs; `word40-ft` initializes encoder from `phrase-base`. Transformer uses separate 200×134 interleaved pixel features, 40 epochs for union. Final epochs, not best snapshots. FP32.
- Colab Tesla T4 PyTorch 2.14.1+cu130; separate two-vCPU Colab 2.14.1+cpu, two threads. All checkpoints reloaded and every dev prediction matched on CPU, including CTC outputs. Warm batch one, 20 warm-up + 100 timed calls, median, CUDA synchronized, resident tensors, model and indicated decoder, excludes preprocessing/I/O. p95 in JSON. CPU contention was substantial (e.g. union p95 371 ms); not laptop timings. Epoch times include periodic evaluation/checkpoint writes but not cache loading, setup or transfers.
- Actual CPU array-to-output medians, including preprocessing: word27 tiny 7.50 ms, word40 tiny seed 37 4.28 ms, phrase trio fusion 8.37 ms. Prior pose extraction dominates: **estimated** ~8.5 s for a word or ~7–8 s for a sentence plus these milliseconds, not a measured live end-to-end result. Use CPU measurements only as a rough laptop proxy. Next: time live tracking on the actual device, validate `unsure` with negatives, verify signer/recording groups, then lock a fresh evaluation. More independent signers and multiple contexts per gloss matter more than adding output rows.
- Artifacts: `~/.hermes/cache/scratch/isl-colab/gpu-runs/<run>/` → `train.log`, `metrics.json` (per-clip predictions, GPU and GPU-host CPU timings), `cpu-replay.json` (separate CPU timings used here), `model.pt`, `split.json`, `RESULT.md`, scripts and `bundle.zip`. Drive: `MyDrive/isl-colab/gpu-runs/astra-20261217/<run>.zip` plus `replay.json` and `evidence.zip` (code and logs). No private clips. Use only trusted bundles. From the hub: `python3 gpu-scripts/astra_predict.py gpu-runs/phrase-joint-tiny-trio/bundle.zip PUBLIC_POSE.json --mode fusion`; use `--mode head` for all-track words. This diagnostic always picks a class in classification mode.
- Re-run: place `csltr_poses.zip`, `isl40_poses.zip`, `features.py` and vendor `label_map_include.json` as `include.json` under `/content/isl/` (only the map renamed); `csltr_glosses.csv`, `isl40_metadata.csv` and `include_small.pth` under `/content/`. Run `colab exec -s astra-gpu -f gpu-scripts/astra_prepare.py`, then from hub `bash gpu-scripts/astra_run.sh phrase-base phrase-joint phrase-tiny phrase-joint-tiny word27-gate word27-all word27-tiny word40-all word40-ft word40-tiny`; separately `astra_include_run.sh include263 union287`, `astra_seed_run.sh phrase-joint-tiny-s23 phrase-joint-tiny-s37 word40-tiny-s23 word40-tiny-s37`, `astra_trio_run.sh phrase-joint-tiny-trio word40-tiny-trio`. Wrappers refuse existing result directories. `astra_replay.py` expects separate CPU cache from `astra_cpu_prep.py` and uploaded bundles; `astra_audit.py` verifies metrics locally. GPU nondeterminism can change results.

Research inputs used 2026-12-17: [vidit031 isolated 40-word pool](https://huggingface.co/datasets/vidit031/isl-isolated-40words) (source-specific research terms), [ISL-CSLTR](https://data.mendeley.com/datasets/kcmpdxky7p) (public corpus, original gloss spellings), [AI4Bharat INCLUDE](https://github.com/AI4Bharat/INCLUDE/tree/df348f4a640060d4d39f02556d9f96851e8c46c7) (MIT code, label map, adapted small Transformer and pretrained weights). Public cache use does not establish redistribution rights. Check each source license before release.
