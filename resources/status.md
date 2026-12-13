# Topic 8, scored after the live test

The product is still the counter. One gloss at a time. Not open translation.

The test is `tested.md`. Three studio clips were real signs. Text "where is the college office" came back as Office, College, Where. Their own Hello clip was recognized as Hello. The avatar was not watched. Six counter words are missing.

| Question | Out of 100 | Why |
|---|---|---|
| Researched | **90** | Both directions were called, not only listed. The avatar is the remaining hole. |
| Already works, on their site | **75** | The behavior ran. One recognition clip, their own studio, and no look at the avatar, so not 90. |
| Possible, as a capstone | **85** | Show their pages, and add only the six missing words. Was 80 before the calls came back. |
| Possible, as our own app with their clips | **70** | The files are the right shape. The footer reserves them. |
| Possible, with no email and no new filming | **45** | Their pages can be opened in the room. An offline app cannot play those clips. |
| Possible, as open ISL translation | **20** | Unchanged. Sentence scores stay around BLEU-4 3 to 8. |

The old "prebuilt 50" mixed their working demo with our empty screen. Those are split above.

## Next step

Do not send the dataset letter. The 40,033 videos are not what the demo needs.

1. Leave their servers alone today. Generation is at 2/10 and recognition at 1/10.
2. Tomorrow, one animation only. Watch it. If a person cannot read the avatar, the exam uses their dictionary video, not the avatar.
3. The only words still worth an email, or a camera, are fee, receipt, form, admission, queue, and cash. Everything else in the counter list is already a title in their 2,002.
4. Our screen comes after that. Speech to text, then their gloss if the word is in the list. Do not hotlink the mp4s into the app until they allow it. Opening their page does not need a letter.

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

## Not ours yet

| Left | Why |
|---|---|
| fee, receipt, form, admission, queue, cash | Not in the 2,002 titles. See `tested.md`. |
| A look at the avatar | The generator returned bone rotations. Nobody watched them. |
| Our screen | Their two pages are the demo. We have not wrapped them. |
| Permission to put their mp4 inside our app | The clips are good. The footer says all rights reserved. |

## What to build

1. Do not email for the full FDMSE set.
2. Watch one avatar tomorrow, then stop.
3. Film or request only the six missing words.
4. A thin page: speech to text, match a title they already have, and for the exam open their player. Our own player waits on a yes.
5. Keep iSign off the main slide. It is the sentence system, and that demo looks weak.

The code is not the risk. The six words, the avatar, and the licence are.
