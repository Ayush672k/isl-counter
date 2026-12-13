# Topic 8, scored against what we actually have

The product is still the counter. A hearing person speaks. The app plays one recorded ISL clip. A webcam turns about 40 ISL signs into text, with one signer held out and an unsure class. Open translation is a different project.

Two scores, because "researched" and "built" were getting mixed.

| | Out of 100 | Meaning |
|---|---|---|
| Researched | **85** | The isolated-sign system, both directions, is now a page plus MIT code, not only a paper. Sentence translation is still a weak demo. |
| Prebuilt, for this product | **50** | Their public demos already do one gloss each way. Tested in `tested.md`. Your own screen, and six counter words, are still missing. |
| Possible, if a fluent signer will film, or if FDMSE grants the clips | **80** | Both demos answered correctly on a short test. See `tested.md`. The avatar itself was not watched. |
| Possible, with no signer | **35** | A pipeline demo: speech to text, landmarks on screen, an INCLUDE or fingerspelling model. It is not ISL communication. |
| Possible, as open ISL translation | **20** | iSign's pose-to-text weights exist. The published sentence scores sit around BLEU-4 3 to 8. That demo looks broken. |

The prebuilt score moved from about 25 to 30 after the Hugging Face and GitHub dumps. The new finds are pipeline code and ISL weights for someone else's vocabulary. They are not the counter.

## Already on the shelf

**Speech in.** Whisper, or the browser speech API. Nothing to research. Not wired to your phrases.

**Landmarks.** MediaPipe, and the INCLUDE keypoint scripts in `vendor/INCLUDE`. The Kaggle ASL winner is the same shape: landmarks in, one class out, MIT, an 11 MB tflite file (`sign/kaggle-asl-signs-1st-place`). Keep the loop. Retrain it.

**ISL weights that are not your 40 words.**

- OpenHands `checkpoints_v1`, `include_lstm.zip`, 18.8 MB. INCLUDE's 263 words. Apache-2.0 code. Unmaintained.
- [iSign T5](https://huggingface.co/manavdhamecha77/iSign-t5-pose-to-text). Pose keypoints to an English sentence. Already ISL. Six checkpoints. The card publishes no BLEU. This is the sentence model, not the counter.
- INCLUDE video classifier that reports 44% on the authors' test split (`cdsteameight/ISL-SignLanguageTranslation`). Too weak to ship.
- ISL fingerspelling, letters a–z, non-commercial (`kirandevraj/ISL-Fingerspelling`). A fallback for a name, not the product.
- A ViViT Space with 76 ISL classes (`Kaushik066`). It was asleep. The label list was not copied.

**Text to a sign list, as code only.** SignBridge T5, Apache-2.0. Honest BLEU-4 95.13 on English sentences that were not in its training set. The glosses are ASL written in English word order. Copy the trainer. Do not copy `DOCTOR WILL HELP X-YOU`.

**Players.** `vendor/speech-to-isl` is Whisper, then a gloss, then a video file. That is the right shape and it has no ISL clips. The popular 153-star repo plays a Blender puppet.

**Dictionaries you may watch and may not ship.** Talking Hands, 1,344 signs, all rights reserved. ISLRTC's dictionary site did not load from this machine.

## Not built, and no repo removes it

| Left | Why the shelf does not cover it |
|---|---|
| The 40 counter phrases, filmed by a fluent signer | INCLUDE's 263 words are not "roll number" or "fee receipt". Talking Hands cannot be embedded. |
| A model that knows those 40 signs | Every ISL checkpoint above uses a different label set. You retrain. |
| More than one signer, so one can be held out | Sooryak12, the honest student result, finished at 3 phrases filmed with friends. |
| The unsure class and the number on the slide | Papers describe the split. Nobody published it for your counter. |
| One screen with both directions | Spaces exist. The speech-to-sign Space is three emojis. The 76-class Space was asleep. |

## What the social posts changed

They did not raise the prebuilt score. The ASL posts confirm the pipeline: [drxyu/signtalk](https://github.com/drxyu/signtalk) is a real-time ASL translator page that returns 200, and a Reddit user rebuilt WLASL onto Kaggle because half the original links are dead. The only ISL post that names data is the INCLUDE author saying the videos are on Hugging Face. Nobody posted a finished ISL speech-to-sign repo. LinkedIn stayed a login wall, so those snippets are not resources.

## What to build with this shelf

1. Speech to text with Whisper. English is enough. Hindi is a translation call at the end, or skip it.
2. Forty phrases. Film them with one fluent signer. Do not scrape Talking Hands.
3. Play that clip when the text matches. `vendor/speech-to-isl` is the pattern.
4. The other direction: MediaPipe, then the Kaggle landmark loop, trained on your clips. If you only have one signer, say so, and do not invent a held-out number.
5. Keep iSign T5 and the INCLUDE weights as a second screen, labeled with whose data they were trained on. Do not call that screen the counter.

That is a capstone. Step 2 is the one that can still make it impossible. The code is no longer the reason it would fail.
