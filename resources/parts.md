# Every stage, and the real example

Checked 2026-12-13 by opening the page. "Runs" means the application page loaded and said what it does. It does not mean a sign was submitted and a correct word came back.

## 1. One ISL sign to a word

[cs.rkmvu.ac.in/~isl/islr](https://cs.rkmvu.ac.in/~isl/islr/)

Webcam or a recorded clip, one gloss at a time. The page says continuous signing will not work. Built by Suvajit Patra under Soumitra Samanta, RKMVERI. Footer: all rights reserved, 2024–26.

This is the recognition half of the capstone, already demoed on 2,002 everyday signs. Their paper's signer-disjoint accuracy is 95.67% on FDMSE-ISL, and 98.28% after they pretrain there and fine-tune on INCLUDE. Those are their splits, not a number to copy onto your slide.

Training code, MIT: [suvajit-patra/sl-hwgat](https://github.com/suvajit-patra/sl-hwgat). Local clone: `vendor/sl-hwgat`. The README's pipeline is MediaPipe keypoints, then the transformer. The demo application is the website above, not a second GitHub repo.

## 2. English text or speech to an ISL animation

[cs.rkmvu.ac.in/~isl/islp](https://cs.rkmvu.ac.in/~isl/islp/)

The page says it converts English text or voice into experimental ISL animations, and it showed a usage counter of 0/10. The write-up calls the output a virtual signer, and says the generation work is still underway. Two papers sit behind it: a gloss-driven production system (IJCAI 2026) and continuous production from isolated signs (IEEE ICSCC 2025).

This is a working page of the speech-to-sign stage. It is an animation, not a recording of a deaf signer. Use it to show the stage exists. Do not make the avatar the thing you ship if a recorded clip is allowed.

## 3. A video for each word

The same lab's homepage, [cs.rkmvu.ac.in/~isl](https://cs.rkmvu.ac.in/~isl), has a search box for a dictionary of 2,002 glosses, each with a video. There is no separate dictionary URL. `dictionary.html` returns 404. The videos are inside that page.

The dataset behind them is FDMSE-ISL: 40,033 videos, 20 deaf signers, three cameras, 60 fps, research use on request. [dataset.html](https://cs.rkmvu.ac.in/~isl/dataset.html).

Talking Hands, 1,344 signs, remains a second dictionary. Their terms still reserve the files. [talkinghands.co.in](https://talkinghands.co.in/).

## 4. Landmarks

MediaPipe, Apache-2.0. The HWGAT README extracts landmarks with `pose_feature_extract.py --m mediapipe` before training. OpenHands does the same and ships INCLUDE checkpoints: [openhands.readthedocs.io](https://openhands.readthedocs.io/en/latest/). The project is unmaintained. The docs include a "predict on a video" section.

## 5. Speech to text

Not a sign model. Whisper, or the browser's speech API, is the input to stage 2. The RKMVERI generation page already accepts voice, so a separate speech demo is not the missing piece.

## 6. A sentence, not one word

[manavdhamecha77/iSign-t5-pose-to-text](https://huggingface.co/manavdhamecha77/iSign-t5-pose-to-text) is the ISL pose-to-English model. Six T5 checkpoints. The card has no BLEU. Papers on this task sit around BLEU-4 3 to 8. This stage has weights. It does not have a demo that looks finished.

The Hugging Face Space `abhinav965108/islim-indian-sign-language` is a runtime error (launch timed out). `Kaushik066/indian_sign_language_translation` was asleep. `sureshkrishna22/Real_time_Indian_Sign_Language` crashes on an old Gradio API. Those are not examples.

## What is still not an example

- A counter vocabulary (roll number, fee, form) as its own demo. The 2,002-word list may contain some of those words. That has not been checked sign by sign.
- A student app that does both directions on one screen. The two RKMVERI pages are separate.
- Permission to copy their dictionary videos into your app. The demo page says all rights reserved. Linking to their demo in the presentation does not need a letter. Embedding the files does.
