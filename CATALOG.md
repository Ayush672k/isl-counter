# Catalog

Status key: **opened** = page or repo read this session. **listed** = search result only, not opened. Dates are last push or publication, not "still maintained."

Dataset files are not in this repo. Links only.

## Use these

### INCLUDE — closed-set word videos
- Page: https://zenodo.org/records/4010759 (**opened**)
- Code: https://github.com/AI4Bharat/INCLUDE (**opened**, 43 stars, pushed 2021-07-26)
- Local clone: `vendor/INCLUDE` (shallow)
- What it is: 4,292 videos, 263 word signs, deaf students at St. Louis School for the Deaf, Adyar. Author split 3,475 train / 817 test. INCLUDE-50 is 766 / 192. Zip is 56.8 GB. Download script on the Zenodo page, not here.
- Their reported accuracy, their split: 94.5% INCLUDE-50, 85.6% full 263. Do not reuse the number.
- Code path: MediaPipe Hands + BlazePose keypoints, then a transformer. Pretrained flag exists. README training command uses Python 3.6 / TF 2.4 / CUDA 10.1, which will not run unchanged on a current machine.
- Gap: not a counter vocabulary. No sentence translation.

### Sooryak12 — what a student word model actually became
- https://github.com/Sooryak12/Indian-Sign-Language-Recognition (**opened**, 65 stars, pushed 2025-07-20)
- Local clone: `vendor/Sooryak12-word`
- Started from INCLUDE-50, then dropped it. Final vocabulary is three phrases: Hello, How are you, Thank you. LSTM on pose points, 2.3 MB. Their real-time test: 84% on 24 videos of friends. No license file seen.
- Lesson: a small vocabulary plus your own videos, not the full 263.

### Talking Hands — signs to learn from, not files to ship
- https://talkinghands.co.in/ (**opened**)
- 1,344 signs on video, Deaf signers, free lessons, dictionary search. License to embed the files in an app was not stated. Do not scrape.

### AI4Bharat ASSIST — why a workplace/counter domain
- https://sign-language.ai4bharat.org/ (**opened**)
- Microsoft AI for Accessibility grant, 2021. Their survey: 56% said the worst communication problem is at work, 78% use sign at work. No model download on the page.

## Research benchmarks — read, do not train on these for the capstone

### iSign
- https://exploration-lab.github.io/iSign/ (**opened**)
- https://aclanthology.org/2024.findings-acl.643.pdf (**listed**)
- IIT Kanpur + ISLRTC + Microsoft. Tasks: video→English, pose→English, English→ISL pose, isolated gloss via CISLR, word presence, semantic similarity. 118k+ video–sentence pairs claimed.
- BLEU-4 of 69.3 in that paper is human agreement on 593 checked English lines, not a model score.
- Code link https://github.com/exploration-lab/iSign returned 404 when opened.

### CISLR
- Paper: https://aclanthology.org/2022.emnlp-main.707/ (**opened**)
- ~4,700 words. Method is one-shot transfer from ASL because each word has almost no video. Download not found. Wrong set for a Keras model.

### ISLTranslate
- Paper: https://aclanthology.org/2023.findings-acl.665/ (**opened**). The old link `.436` is a different paper. Corrected 2026-12-13.
- Code: https://github.com/Exploration-Lab/ISLTranslate (**opened**, HTTP 200)
- 31,222 ISL–English pairs. The model baseline on their test split is BLEU-4 6.09. The figure 48.93 is agreement between the dataset’s own English labels, not a translation score.

## Speech → picture, not recognition

### jigargajjar55
- https://github.com/jigargajjar55/Audio-Speech-To-Sign-Language-Converter (**opened**, 153 stars, pushed 2026-05-16)
- Local clone: `vendor/speech-to-sign-avatar`
- Browser speech API + NLTK + Blender 3D character. Demo https://youtu.be/YiHhD0QGrno. This is the popular hearing→deaf student app. It is an avatar, not a deaf signer's video. Do not ship the puppet. The speech-in half (browser STT, phrase lookup) is the part worth reading.

## Alphabet cameras — crowded, several are not ISL

### Arshad221b
- https://github.com/Arshad221b/Sign-Language-Recognition (**opened**, 267 stars, pushed 2023-06-12)
- Not cloned. Kaggle Sign Language MNIST is American fingerspelling. The README calls it Indian. Do not train on it.

### imRishabhGupta
- https://github.com/imRishabhGupta/Indian-Sign-Language-Recognition (**listed**, 221 stars, pushed 2020-10-01)
- Alphabet recognizer. Not opened past the search card.

### MaitreeVaria
- https://github.com/MaitreeVaria/Indian-Sign-Language-Detection (**opened**, 49 stars, pushed 2023-05-06)
- Local clone: `vendor/MaitreeVaria-mediapipe`
- MediaPipe landmarks → a small network. Training data is a Kaggle still-image set. Static gestures, not words.

### VIT student paper
- https://arxiv.org/pdf/2304.10256 (**opened**)
- CNN for still letters, LSTM + MediaPipe Holistic for short phrases, plus a text-to-sign section. 2023. The figure is the alphabet.

## Official bodies

### ISLRTC
- https://www.islrtc.nic.in/ (**opened** — homepage only)
- Dictionary launch is real. https://www.islrtc.nic.in/isl-dictionary returned the homepage, not a dictionary. https://indiansignlanguage.org/ was bot-blocked, not confirmed.
- App shell: https://github.com/ISLRTC/iOSApp (**listed**, 0 stars, pushed 2023-09-12)
- X, opened post: 23 Jun 2026 MoU with IIT Kanpur to compile an ISL dataset and work on translation. Not a student download. https://x.com/islrtc/status/2069348388412510294

### NIELIT SignVert
- X post only: https://x.com/NIELITIndia/status/2022555222728667359 (13 Feb 2026)
- Described as gesture recognition + speech-to-ISL visualization + ISL-synced lessons. No code link in the post.

## Social notes already opened

- Reddit, INCLUDE-50 + MediaPipe, and why not to flip signs: https://old.reddit.com/r/learnmachinelearning/comments/1hpocgy/feedback_needed_indian_sign_language_recognition/
- Reddit, "this is a one-week college project": https://old.reddit.com/r/IndiaTech/comments/1lk8y4u/indian_student_makes_sign_language_interpreter_i/
- Reddit, no good pretrained weights: https://old.reddit.com/r/Btechtards/comments/1xl7uru/need_a_pre_trained_model_of_sign_language/
- LinkedIn search did not open (login wall).

## GitHub scale

Search `indian sign language recognition`: 971 repos. Star leaders are alphabet / OpenCV. Search `speech to indian sign language`: 410 repos. Search `indian sign language mediapipe`: 444 repos. Cards only, except the rows above.

## Not found yet (the other lanes are on this)

- Hugging Face models and datasets for ISL
- Kaggle datasets, and which of them are ASL mislabeled as ISL
- Papers With Code / ACL anthology code links that actually resolve
- License of INCLUDE videos and of Talking Hands
- A working CISLR or iSign download
- Google / ASL production systems only where the method transfers (landmark models, unsure threshold), not as a dataset
