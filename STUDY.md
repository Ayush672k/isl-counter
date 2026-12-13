# Study these first

Written 2026-12-13 after the four research lanes. Full tables are in `docs/inbox/`. This page is the order to read them. Numbers below are the authors' numbers on the authors' splits.

## 0. Status

The score for topic 8, and the folder of posts, is in `resources/`. Read `resources/status.md` before the long dumps.

## 1. The two pieces of the capstone

**Sign → text.** Start in `vendor/INCLUDE` (already cloned). The pipeline is MediaPipe keypoints, then a small model. The videos stay on Zenodo (56.8 GB). Do not download them yet.

The closest ready weights are OpenHands, Apache-2.0, trained on INCLUDE:

https://github.com/AI4Bharat/OpenHands/releases/tag/checkpoints_v1

`include_lstm.zip` is 18.8 MB. Code clone: `vendor/OpenHands`. The README says the project is not maintained. Read it. Do not drop it in unchanged. The labels are INCLUDE words, not a counter vocabulary.

**Speech → a real sign.** `vendor/speech-to-isl` (`notdip/speech-to-isl`, 61 KB) is Whisper, then a gloss, then a fuzzy match, then a video. That is the right shape. `vendor/speech-to-sign-avatar` is the popular one (153 stars) and it plays a Blender puppet. Read the speech half. Do not ship the puppet.

`vendor/speech-to-sl-kapoor` is the 2021 IIIT-H paper's code for speech → signer poses. Research code, not a clip player.

## 2. Word datasets that are actually words

| What | Where | Why it matters |
|---|---|---|
| INCLUDE | Zenodo 4010759, code in `vendor/INCLUDE` | 263 words, deaf students, the standard split. Their accuracy: 94.5% on 50 words, 85.6% on 263. Session-disjoint tests score lower. |
| FDMSE-ISL | Paper https://arxiv.org/abs/2407.14224, code `vendor/sl-hwgat`, request page https://cs.rkmvu.ac.in/~isl | 2,002 words, 40,033 videos, 20 deaf signers, signer-disjoint. Their top-1 is 93.86% on that split. Data is requested, not a direct download. |
| Silent Voice tensors | https://ieee-dataport.org/documents/silent-voice-mediapipe-holistic-landmark-tensors-261-indian-sign-language-words-derived | INCLUDE already turned into `(60, 225)` landmark tensors, 95 MB. Their 1D CNN: 94.55% on 642 held-out clips, seed 42. Licence follows INCLUDE and is non-commercial. |
| CISLR | https://huggingface.co/datasets/Exploration-Lab/CISLR, stub repo `vendor/CISLR` (7 KB) | ~4,700 words, about 1.5 videos each. Their top-1 is 16.8%. A dictionary, not a training set. |
| Sanket | `vendor/sanket` | 50-sign INCLUDE baseline, AGPL-3.0, updated 2026-12-13. Says it is not a translator. |

## 3. How to test a small vocabulary

- `vendor/isl-lowdata-slr` — signer-independent splits and how many clips per word you need.
- `vendor/isl-isolated-40words` — a 40-word list with where each clip came from and what licence it carried. Use it as a checklist, not as a dataset drop.
- `not-good-keeper/compact-vit-sign-language` — not cloned (129 MB). The write-up is the one that shows INCLUDE accuracy collapsing when frames from the same recording session cannot leak into the test set.

## 4. Do not train on these

- Kaggle sets with the most votes (`datamunge/sign-language-mnist`, `prathumarikeri/indian-sign-language-isl`, `vaishnaviasonawane/indian-sign-language-dataset`) are letter images. The first is American. `prathumarikeri` takes the digit 0 from an ASL set.
- `Arshad221b/Sign-Language-Recognition` (267 stars) trains on that American MNIST and calls it Indian.
- Hugging Face `signon-project/slr-poseformer-isl` is Irish Sign Language.
- Hugging Face repos named INCLUDE from Cohere are text benchmarks.
- iSign code repo `exploration-lab/iSign` is a 404. The dataset on Hugging Face is gated, non-commercial, no redistribution.
- Talking Hands (1,344 signs) is all rights reserved. You may watch and link. You may not put a clip in the app.
- ISLRTC dictionary site linked from their homepage is https://divyangjan.depwd.gov.in/islrtc/ — it did not load from this machine. data.gov.in has a catalogue under the Government Open Data License. That licence is on the catalogue, not a clearance to copy every video.
- NIELIT SignVert has a demo post and no paper, repo, or weights.
- Sentence translation on iSign tops out around BLEU-4 3 to 8 in the papers that publish a model score. That task is not the capstone.

## 5. ASL and other sign languages, as code only

The product stays ISL. A landmark classifier, a text-to-gloss trainer, and a video player can come from ASL. The signs cannot. Each model found on Hugging Face is in `docs/inbox/05-pipeline-models.md`.

The three that are worth opening while you write the pipeline:

- [sign/kaggle-asl-signs-1st-place](https://huggingface.co/sign/kaggle-asl-signs-1st-place) — MIT, landmarks to one word. Retrain it. Do not keep the ASL labels.
- [Suyash2205/signbridge-t5-base-asl-gloss](https://huggingface.co/Suyash2205/signbridge-t5-base-asl-gloss) — English text to a gloss list. Their honest BLEU-4 is 95.13 on sentences that were not in training. The glosses are ASL-in-English-word-order, not ISL.
- [manavdhamecha77/iSign-t5-pose-to-text](https://huggingface.co/manavdhamecha77/iSign-t5-pose-to-text) — this one is already ISL. Pose keypoints to an English sentence. Six T5 checkpoints.

There is still no speech-to-sign model on Hugging Face. The Space with that name is an emoji dictionary.

## 6. Where the long notes are

- `docs/inbox/01-papers.md` — papers, the split behind each number, and whether the code URL returned 200 or 404.
- `docs/inbox/02-code-hubs.md` — GitHub, Hugging Face, Kaggle, with the alphabet-versus-word label.
- `docs/inbox/03-social.md` — Reddit threads and X posts that name a project.
- `docs/inbox/04-adjacent.md` — licences, MediaPipe, OpenHands weights, what not to ship.
- `docs/inbox/05-pipeline-models.md` — every Hugging Face model and Space from the speech/sign search, and which stage of the pipeline it can sit in.
- `docs/inbox/06-platform-dump.md` — the API dump: every tagged Hugging Face model and dataset, the sign Spaces, and the GitHub repos the search actually returned. Cards were not all opened.
- `docs/inbox/07-social-repos.md` — X and Reddit posts that name a repo or a dataset, and the LinkedIn snippets that could not be opened.
