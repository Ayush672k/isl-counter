# Pipeline catalog

Product language is **Indian Sign Language**. ASL, SignWriting, and other sign languages are allowed in the code: landmark tensors, a classifier loop, a text-to-gloss model, a video player. Their labels, glosses, and videos are not ISL. Do not put an ASL frame in the demo.

Checked against the Hugging Face API on 2026-12-13. Queries `speech to sign`, `sign to speech`, `speech2sign`, `sign2speech`, `speech-to-sign`, and `sign to spoken` returned **zero models**. The Spaces that use those words are listed at the bottom.

**Opened** means the model card or `app.py` was fetched. **Listed** means the API row only.

## Where each kind of model sits

```
English or Hindi speech
        │  Whisper (not a sign model)
        ▼
     text
        │  gloss model — ASL gloss code transfers, the word list does not
        ▼
   gloss or phrase
        │  clip lookup — your filmed ISL, or a licensed dictionary
        ▼
   ISL video out

webcam
        │  MediaPipe — same for every sign language
        ▼
   landmarks
        │  classifier — Kaggle ASL code transfers, INCLUDE / OpenHands labels are the ISL ones
        ▼
   ISL word
        │  optional: iSign T5 turns pose into an English sentence
        ▼
     text
```

## ISL weights — these match the product

| ID | Opened | What it is | Reuse | Do not |
|---|---|---|---|---|
| [manavdhamecha77/iSign-t5-pose-to-text](https://huggingface.co/manavdhamecha77/iSign-t5-pose-to-text) | yes | Six T5 checkpoints, pose keypoints to an English sentence. Tags say Indian Sign Language and `pose-format`. Updated 2026-08-29. 0 downloads on the API that day. | The pose-to-text stage, if you can emit the same keypoint layout. | Treat it as a webcam you drop a stranger in front of. The card publishes no BLEU. |
| [cdsteameight/ISL-SignLanguageTranslation](https://huggingface.co/cdsteameight/ISL-SignLanguageTranslation) | yes | INCLUDE video classifier. Card says 44% test accuracy. MIT. | A reminder that a full INCLUDE classifier is weak. | Quote 44% as your score. |
| [kirandevraj/ISL-Fingerspelling](https://huggingface.co/kirandevraj/ISL-Fingerspelling) | yes | Letters a–z. CC-BY-NC-4.0. Real weights. | A fallback for a name, after the word model says unsure. | Make the alphabet the product. Non-commercial. |
| [Hemg/Indian-sign-language-classification](https://huggingface.co/Hemg/Indian-sign-language-classification) | yes | ViT, card says 99.05% accuracy, dataset **unknown**. Apache-2.0. | Nothing until the images are identified. | Put 99% on a slide. |
| [meghmodi/Indian-Sign-Language-KairoAI](https://huggingface.co/meghmodi/Indian-Sign-Language-KairoAI) | yes | A planning write-up for an alphabet tutor. Not trained weights. | The lesson that a README can look like a model. | Load it. |

Local, not on Hugging Face: `vendor/OpenHands` release `checkpoints_v1`, INCLUDE LSTM and transformer zips. Apache-2.0 code. Labels are INCLUDE's 263 words.

## ASL and other languages — code only

| ID | Opened | Language | What transfers | What does not |
|---|---|---|---|---|
| [Suyash2205/signbridge-t5-base-asl-gloss](https://huggingface.co/Suyash2205/signbridge-t5-base-asl-gloss) | yes | ASL gloss, English word order | Text-to-gloss code. Apache-2.0. Their honest score is BLEU-4 **95.13** on ASLG-PC12 sentences never seen in training (8,771 test; 8.7% of that test was copied from train, and they separated it). T5-base, about 75 minutes on one T4. | The glosses. The corpus keeps English word order, so `TOMORROW` stays at the end. That is not ASL grammar and it is not ISL. `signbridge-t5-small-asl-gloss` is the smaller sibling (listed). |
| [sign/kaggle-asl-signs-1st-place](https://huggingface.co/sign/kaggle-asl-signs-1st-place) | yes | ASL | Landmark classifier. MIT. Files: `model.tflite` (repo is 11 MB) and `sign_to_prediction_index_map.json`. | The ASL label list. Swap in your ISL phrases and retrain. |
| [xiaruize/text2sign](https://huggingface.co/xiaruize/text2sign) | yes | ASL, How2Sign | A diffusion training loop, if you ever generate video. MIT. Duplicate card: `Minhndn191/text2sign`. | The output. 64×64, 16 frames. Do not show it. |
| [tinh2312/SignBart-ASL-1000](https://huggingface.co/tinh2312/SignBart-ASL-1000) | yes | Card says ASL, dataset unknown | Nothing until the data is named. Auto-generated card, accuracy 0.8145, and the base model points at itself. | The number. Siblings `SignBart-ASL-1000-V2`, `V3`, `SignBart-ASL-100`, `SignBart-ASL-100-V2` are listed only. |
| `sign/sockeye-text-to-signwriting` and `sign/sockeye-signwriting-to-text` | listed | SignWriting | Text in, a symbol string out, and the reverse. Useful if you later store signs as symbols. | A video of a person. |
| `signon-project` gloss and PoseFormer models | listed | European sign languages, and one tag `isl` that is **Irish** | Pose-transformer training code. | Any weight with `isl` in the name. Irish, not Indian. |
| `jekunz/translationese-gf-source-isl-target-eng-*` | listed | **Icelandic** | Nothing. | `isl` here is the language code for Icelandic. |

## Listed, card not opened

These came back from the model API. Do not treat them as usable until the card is read.

- `likhith22/vaani-isl-sign-to-text` — image-classification, 2 downloads
- `Parth136/isl-text2gloss-mt5` — translation tag, README returned 404
- `sunilsarolkar/isl-translation-model`
- `gowtham851/indian_sign_language_model`
- `Ranjithkumar-cods/indian_sign_language_detection`
- `anirudh-hegde/indian-sign-language-recognition`
- `olaism/Sign2Text-i3d-model`, `sjstory62/sign2text_model`, `rrrr66254/ASL_Sign2Text`
- `repro-sign/neccam-slt`, `vjremo/motion-s-text-to-sign`

## Spaces that use the words "speech" and "sign"

| Space | What the page actually is |
|---|---|
| [boobalana/speech_to_sign](https://huggingface.co/spaces/boobalana/speech_to_sign) | Opened `app.py`. Whisper, then `{"hello": "🤟", "yes": "👍", "no": "👎"}`. Comment in the file says to replace it with a real model later. Space crashes: `faster_whisper` is not installed. |
| [Kaushik066/indian_sign_language_translation](https://huggingface.co/spaces/Kaushik066/indian_sign_language_translation) | Opened `app.py`. ViViT, 76 classes, weights file `vivit_ISL_pt_6_76classes`. MediaPipe draws the skeleton. Space was asleep, so it was not run. Closest thing to a multi-class ISL demo. Labels not copied out. |
| `sureshkrishna22/Real_time_Indian_Sign_Language` | Runtime error when the page was opened. |
| `amrutha2912/indian_sign_language` | Build failed (`numpy` / `opencv`). |
| `Rymn19/Indian-Sign-Language-Interpreter` | `app.py` returned 404. |
| `AllehellA/nigerian-speech-to-sign` | Nigerian Sign Language. Asleep. Not ISL. |
| `Remostartdev/Sign-to-speech`, `tctnhi/sign-to-speech`, `Shiviansh/sign-to-speech`, `thrijol/sign-to-speech`, `naba-45/signsync-ai-gesture-to-speech-harmony` | Listed by the Spaces search. Cards not opened. |
| `Amirah/sign-language-alphabet`, `Amirah/Sign-Language-Digit` | Listed. Alphabet and digits. |

## What to copy into the ISL pipeline

1. MediaPipe, from the INCLUDE code you already have.
2. The Kaggle ASL tflite **loop** (landmarks in, one class out). Retrain on ISL phrases.
3. SignBridge's **training recipe** if you want text to become a fixed list of signs. Build the list from your counter phrases, not from ASLG-PC12.
4. iSign T5 only if your keypoints match `pose-format`. It is the one model here that is already ISL and already sentence-level.
5. Whisper for the microphone. Language-agnostic.

Do not copy ASL gloss strings, How2Sign frames, Irish weights, or the Icelandic models whose names contain `isl`.
