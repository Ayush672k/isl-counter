# 02 — Code hubs for Indian Sign Language

Checked 2026-12-13 through API/README/card reads only. No clone, dataset download, or model weight download in this pass. `pushed_at` / `lastModified` are last-write timestamps, not proof of maintenance. "Class" is about the **data the project actually uses**, not its title.

## 1. Method and scale

| Source | Queries | Pages | Count returned |
|---|---|---|---|
| GitHub `/search/repositories` | `indian sign language` | 3 × 100 | 2,990 total |
| GitHub `/search/repositories` | `ISL recognition` | 3 × 100 | 717 total |
| GitHub `/search/repositories` | `INCLUDE dataset sign` | 3 × 100 | 243 total |
| GitHub `/search/repositories` | `speech to indian sign language` | 3 × 100 | 410 total |
| GitHub `/search/repositories` | `islrtc` | 3 requests; only 5 exist | 5 total |
| GitHub `/search/code` | `INCLUDE indian sign language`, `CISLR`, `iSign indian sign language`, `islrtc` | 3 × 100 each | 745,472 / 7,872 / 16,320 / 3,936 (tokenised, very noisy) |
| Hugging Face `/api/models` + `/api/datasets` | `indian sign language`, `sign-language`, `ISL`, `INCLUDE`; limit 50 | 8 calls | 309 unique hits after dedupe |
| Kaggle `/api/v1/datasets/list` + `/view` | 4 searches, 6 pages max; 25 detail records | 14 list calls + 50 detail calls | 119 on the Kaggle web search page; 179 unique across API searches |

Pool size: **1,066 unique GitHub repos** across the repository-search pages. `indian sign language recognition` alone returns **971** repos (verified with a single API call); that is the scale, not a reading list. READMEs were opened for the top 15 by stars and for every repo below whose README mentions INCLUDE, CISLR, iSign, ISLRTC or a paper.

Alphabet repos: **166 of the 1,066** search hits match alphabet / letter / digit / fingerspelling / MNIST tokens in name or description (keyword count, includes W3C and other false positives). Of the 61 repo READMEs/metadata opened, **34** mention alphabet / letter / digit / fingerspelling / MNIST terms (including fallback code and false positives); **12 are classified `alphabet` in the table below, plus the ASL-MNIST leader**. Only 7 alphabet-first repos have 20+ stars and are listed; smaller ones are 4–19-star student projects.

## 2. GitHub — repos kept

Classes: `alphabet` / `word` / `sentence` / `speech-to-sign` / `dictionary` / `mislabeled-ASL` / `other`. Kept: 50 rows — 15 word, 10 speech-to-sign, 12 alphabet, 5 dictionary, 3 mislabeled-ASL, 1 sentence, 4 other. Descriptions are verbatim API text (truncated); notes are README findings.

| Repo | Stars | Pushed | License | API description | Class / why |
|---|---:|---|---|---|---|
| `Arshad221b/Sign-Language-Recognition` | 267 | 2023-06-12 | Apache-2.0 | Indian Sign language Recognition using OpenCV  | **mislabeled-ASL** — README links Kaggle Sign Language MNIST; already cloned |
| `ZechengLi19/Awesome-Sign-Language` | 232 | 2025-11-29 | none | Paper list of sign language, including sign language recognition(SLR), sign language translation(SLT) and othe | **dictionary** — paper/dataset list; ISL entry commented out |
| `imRishabhGupta/Indian-Sign-Language-Recognition` | 221 | 2020-10-01 | MIT | This repository contains the code which can recognise the alphabets in Indian sign language for blind using op | **alphabet** — A-Z self-made still images |
| `jigargajjar55/Audio-Speech-To-Sign-Language-Converter` | 153 | 2026-05-16 | MIT | A web based application which accepts Audio speech or Text as input and converts it to corresponding Indian Si | **speech-to-sign** — browser STT + Blender avatar; already cloned |
| `satyam9090/Automatic-Indian-Sign-Language-Translator-ISL` | 140 | 2020-06-19 | none | I created an application which takes in live speech or audio recording as input, converts it into text and dis | **speech-to-sign** — speech → dictionary → ISL images/GIFs |
| `binbinjiang/SL_Papers` | 135 | 2024-09-22 | none | Latest AI Sign Language Papers & Survey & Review | **dictionary** — paper list; includes iSign code link |
| `shag527/Indian-Sign-Language-Recognition` | 127 | 2023-03-24 | none | A deep learning based sign language recognition system for speech impaired people in India using Bag of Visual | **alphabet** — A-Z + 0-9, bag of visual words |
| `Karthikeyu/Indian-sign-language-recognition` | 97 | 2021-01-17 | MIT | This repository contains python implementation for recognizing Indian sign language (ISL) gestures for deaf an | **alphabet** — A-Z + 1-9, 35 classes, SURF+SVM |
| `Sooryak12/Indian-Sign-Language-Recognition` | 65 | 2025-07-20 | none | Word Level Indian Sign Language Recognition  | **word** — dropped INCLUDE-50 for 3 phrases; already cloned |
| `yatharth77/Indian-Sign-Language-Gesture-Recognition` | 55 | 2022-12-07 | none | Indian Sign Language Gesture Recognition | **alphabet** — 26 English letters, VGG16/HNN comparison |
| `AbhishekSinghDhadwal/Indian-Sign-Language-Translator` | 53 | 2021-05-26 | GPL-3.0 | An Indian Sign Language Translator, created with the aim of achieving near-real time outputs, along with backg | **other** — translator, no usable dataset in README |
| `MaitreeVaria/Indian-Sign-Language-Detection` | 49 | 2023-05-06 | none | This project is aimed at detecting and recognizing Indian Sign Language (ISL) gestures in real-time using the  | **alphabet** — MediaPipe landmarks; already cloned; Kaggle letter set |
| `shoebham/text_to_isl` | 45 | 2026-06-24 | GPL-2.0 | A Summer project that converts text to Indian Sign language through animation | **speech-to-sign** — text → ISL animation via SiGML |
| `CarolDsillva/IndianSignDetection` | 44 | 2025-02-08 | none | This is a python project capable of recognizing and converting Indian Sign Language into words in real-time. T | **word** — README claims real-time words |
| `AI4Bharat/INCLUDE` | 43 | 2021-05-16 | MIT | Code for INCLUDE paper with pre-trained models | **word** — INCLUDE 263 words / INCLUDE-50; already cloned |
| `arpita739/Real-time-Vernacular-Sign-Language-Recognition-using-MediaPipe-and-Machine-Learning` | 38 | 2021-06-06 | MIT | The deaf-mute community have undeniable communication problems in their daily life. Recent developments in art | **mislabeled-ASL** — README section says "Real-Time Prediction of American Sign Language" |
| `Mishra-Shreya/Sanket` | 29 | 2023-03-18 | MIT | Sanket is an Android based Indian Sign Language Mediator App. | **speech-to-sign** — Android Flutter + Blender avatar |
| `Abs6187/ISL_MASTEK` | 27 | 2026-10-20 | none | A comprehensive system for translating Indian Sign Language (ISL) to speech/text and vice-versa, featuring a g | **speech-to-sign** — bidirectional; alphabet recognition + sign animation |
| `zafar142007/Gesture-Recognition-for-Indian-Sign-Language-using-Kinect` | 27 | 2021-11-19 | Apache-2.0 | Indian Sign Language static gesture depth dataset | **alphabet** — 140 static gestures, Kinect RGB+depth; paper |
| `aashoday/sanket` | 21 | 2026-12-13 | AGPL-3.0 | Continuous Indian Sign Language (ISL) recognition and translation. | **word** — 50 isolated INCLUDE signs; held-out claim 0.885 |
| `sakurakhadag/Speech-to-Indian-Sign-Language-Translator` | 16 | 2018-10-30 | none | Created an Automatic Translator, an application which is purposely deployed for deaf people that converts spee | **speech-to-sign** — speech → text → images/GIFs |
| `Tanwar-12/Indian_Sign_Language_Detection-Yolov5` | 15 | 2023-08-15 | none | Creating an Indian Sign Language detection model using YOLOv5 involves training a model to recognize and locat | **other** — YOLOv5 detection, no class list |
| `TheoViel/kaggle_islr` | 15 | 2023-05-04 | MIT | 6th Place Solution for the Google - Isolated Sign Language Recognition Kaggle Competition | **mislabeled-ASL** — Google ASL signs Kaggle competition solution |
| `Tejas-Nanaware/Sign-Language-Tool` | 13 | 2018-08-03 | GPL-3.0 | This project helps you to Learn, Practice and Test Indian Sign Language. Project as a part of Eklavya Summer I | **alphabet** — learn/practice/test tool |
| `aju22/Real-Time-ISL-Translation` | 12 | 2022-10-03 | none | Uses deep learning to translate Indian Sign Language in real-time | **word** — INCLUDE video recognition |
| `Aaron-Paul/Indian-Sign-Language-Translator` | 11 | 2021-01-13 | none | Takes your voice as input and converts it into Indian sign language as well as recognizes Indian sign language | **other** — bag-of-features + speech, Kaggle blog only |
| `VisheshKamble/Vani` | 10 | 2026-06-09 | none | Real Time Indian Sign Language to Speech Translation System | **word** — sign→text/speech, YOLO backend |
| `ayesha-hannure/Indian-Sign-Language-dataset` | 10 | 2020-12-14 | Apache-2.0 | Indian Sign Language Alphabet Dataset | **alphabet** — 26 letters, 12,700 images |
| `shabisht/ISL-Hand-Sign-Recognition` | 10 | 2023-10-31 | none | A real-time Indian Sign Language (ISL) symbol detector for enhanced communication for the hearing-impaired | **alphabet** — digits 0-9 first; Kaggle letter set planned |
| `Uni-Creator/signBridge` | 9 | 2026-11-22 | MIT | A real-time Indian Sign Language (ISL) recognition system powered by a Swin3D + BiLSTM deep learning pipeline, | **word** — 76 classes; Swin3D-S + MediaPipe |
| `Sainava/Sign-Language-to-Speech` | 8 | 2025-08-06 | none | A real-time Sign Language to Speech system using YOLOv11, MediaPipe, and a CNN+LSTM pipeline to convert Indian | **word** — YOLOv11 + CNN+LSTM claim |
| `mitarthpathak/yap-render` | 7 | 2026-12-08 | none | Yap & Render: real-time Indian Sign Language translator. Speak or type, and a 3D avatar signs it back. Camera  | **speech-to-sign** — speech/text → ISL gloss → avatar; A-Z fallback |
| `PranavAngrish/DynamicIndianSignLanguageDetection` | 6 | 2026-01-01 | none | Production-grade ISL recognition system using a novel hierarchical two-stream transformer. Translates static a | **other** — static+dynamic claim; README mixes ISL/ASL |
| `RealSign62/RealSign-Indian-Sign-Language-Dataset` | 6 | 2023-04-28 | CC0-1.0 | This repository contains a collection of images of Fingerspelled Indian Sign Language (ISL) alphabets. | **alphabet** — fingerspelled A-Z, 4 signers, CC0 |
| `rudra496/SignLanguage-Dataset-Hub` | 6 | 2026-12-11 | CC-BY-4.0 | 🤝 SignLanguage Dataset Hub — Curated collection of sign language datasets for ML research. Covers ASL, BSL & m | **dictionary** — 73+ dataset catalog; 3 ISL entries |
| `Sijosaju/Speech-to-Indian-Sign-Language-using-3D-Avatar-Animations` | 5 | 2026-08-11 | none | This repository contains a Speech-to-Indian Sign Language (ISL) translation system that converts spoken words  | **speech-to-sign** — 3D avatar animation |
| `vygrr/ISL-Gesture-Recognition-Static-and-Dynamic` | 5 | 2025-09-05 | none | Realtime Indian Sign Language Recogniton offering both static sign (alphabets/numerals) and dynamic sign (word | **word** — static letters + dynamic INCLUDE words |
| `Shreyash-Gaur/Alphabet_Level_Indian_Sign_Language_Recognition` | 4 | 2024-12-16 | MIT | This project uses TensorFlow Object Detection to recognize and translate Indian Sign Language in real-time. We | **alphabet** — explicit alphabet level |
| `calicartels/Indian-Sign-Language-Detection` | 4 | 2023-11-05 | none | Code for the conference paper titled " A Media-pipe integrated deep learning model for ISL (Alphabet) recognit | **alphabet** — conference paper; explicitly "(Alphabet)" recognition |
| `0sparsh2/Sign-Language-Translator` | 2 | 2025-05-10 | none | This project translates English text into Indian Sign Language by converting English grammar to ISL grammar an | **dictionary** — English→ISL grammar mapping, no-vocab fallback |
| `AbhishekSrivastava-23/hindi-to-isl-translation` | 2 | 2025-06-26 | GPL-3.0 | A natural language processing system that converts Hindi text into grammatically accurate Indian Sign Language | **speech-to-sign** — Hindi text/speech → rule-based ISL video |
| `CarolDsillva/Indian-Sign-Language-Translation-using-DETR-and-NLP` | 2 | 2026-01-08 | none | This repository implements an end-to-end pipeline for translating Indian Sign Language (ISL) into natural Engl | **sentence** — DETR + NLP claim; no data |
| `jashvanthh/Lexisight` | 2 | 2026-11-02 | none | — | **word** — INCLUDE 278 words + CISLR expansion |
| `Akanchha1804/RAG-ISL-Avatar` | 1 | 2026-12-08 | MIT | An AI-powered RAG-based system that translates text and speech into Indian Sign Language (ISL) using intellige | **dictionary** — CISLR gloss retrieval + avatar |
| `Vidit-01/isl-isolated-40words` | 0 | 2026-08-13 | none | Indian Sign Language isolated-word dataset pipeline + MediaPipe/VideoMAE/TCN models | **word** — collection pipeline for 40 target words |
| `Vidit-01/isl-lowdata-slr` | 0 | 2026-09-27 | none | Low-data isolated Indian Sign Language recognition: baselines, Koopman/Hankel-DMD (KDF), PartFormer, and the l | **word** — paper study; signer-independent K-shot protocols |
| `aevlin/ISL-Lens` | 0 | 2026-11-08 | none | — | **word** — 48 trained labels from 100-word vocabulary |
| `not-good-keeper/compact-vit-sign-language` | 0 | 2026-11-26 | none | Compact factorised Vision Transformer for Indian Sign Language recognition, sized for smart-glasses deployment | **word** — 262-word head, 50 deployed; session-disjoint evaluation |
| `notdip/speech-to-isl` | 0 | 2026-09-29 | none | — | **speech-to-sign** — Whisper + LLM gloss → CISLR/iSign clips + fingerspelling |
| `yashraj-n/ishara` | 0 | 2026-11-30 | none | Speech in any language, signed in Indian Sign Language by a 3D avatar | **word** — 582 tracked signs retargeted to avatar |

### README checks that change the classification
- **Top 15 by stars opened**: `abusufyanvu/6S191_MIT_DeepLearning` (276) is an MIT course, `jettbrains/-L-` (179) is a W3C highlights document, `bermufine/dcmp` (79) is a JSON corpus — three false positives in the top 15. The rest are alphabet or speech-to-sign student projects above.
- **Admits Kaggle Sign Language MNIST is the data**: `Arshad221b/Sign-Language-Recognition` (267; README links `datamunge/sign-language-mnist`). `TheoViel/kaggle_islr` uses Google's *ASL* signs competition. `arpita739/...` has a section titled "Real-Time Prediction of American Sign Language". None of these are ISL.
- **INCLUDE / paper / CISLR / iSign named**: `AI4Bharat/INCLUDE`, `Sooryak12`, `aju22`, `vygrr`, `aashoday/sanket`, `not-good-keeper`, `Vidit-01/*`, `jashvanthh/Lexisight`, `ZechengLi19/Awesome-Sign-Language`, `binbinjiang/SL_Papers`, `Akanchha1804/RAG-ISL-Avatar`, `notdip/speech-to-isl`, `yashraj-n/ishara`. `calicartels` has an actual conference paper but the title says "(Alphabet)".
- `Sooryak12` started on INCLUDE-50 and ended with three phrases (Hello / How are you / Thank you), 84% on 24 videos of friends. `not-good-keeper` reports 85.9% top-1 on 50 deployed words under a session-disjoint split and explicitly calls the published 94–95% a split artefact. `aashoday/sanket` is the most recently pushed word baseline (2026-12-13).

### Already-cloned repos — API fields only
| Repo | Stars | Pushed | License | GitHub `size` |
|---|---:|---|---|---:|
| `AI4Bharat/INCLUDE` | 43 | 2021-05-16 | MIT | 120 KB |
| `Sooryak12/Indian-Sign-Language-Recognition` | 65 | 2025-07-20 | none reported | 3,634 KB |
| `jigargajjar55/Audio-Speech-To-Sign-Language-Converter` | 153 | 2026-05-16 | MIT | 13,800 KB |
| `MaitreeVaria/Indian-Sign-Language-Detection` | 49 | 2023-05-06 | none reported | 23,434 KB |
| `Arshad221b/Sign-Language-Recognition` | 267 | 2023-06-12 | Apache-2.0 | 3,366 KB |

Correction to `CATALOG.md`: the GitHub API now reports `AI4Bharat/INCLUDE` pushed **2021-05-16**, not 2021-07-26. No re-clone was done.

## 3. Hugging Face

Query noise is severe: `ISL` mostly matches *Islamic* / *island* repos, `INCLUDE` mostly matches Cohere's multilingual **text** benchmark, `speech`/`sign-language` matches dozens of Arabic/Danish/Nepali/Brazilian sign sets. Cards were opened for every model/dataset below that claims ISL; the verdict column is from the card, not the repo name.

| ID | Downloads | Last modified | Pipeline tag | Level | Card says |
|---|---:|---|---|---|---|
| `ai4bharat/INCLUDE` | 753 | 2024-07-22 | — | word videos | ISL — word clips, CC BY 4.0; card lists 3,816 train / 425 val / 1,009 test metadata rows, not the 56.8 GB video files |
| `Exploration-Lab/CISLR` | 335 | 2024-05-11 | — | word videos | ISL — ~4,700 words; card lists videos + I3D features; AFL-3.0 |
| `Exploration-Lab/iSign` | 1776 | 2024-08-31 | — | sentences / pose | ISL — gated; CC BY-NC-SA 4.0, research only, explicit no commercial use/no redistribution |
| `Hemg/Indian_sign_language_dataset` | 94 | 2024-03-15 | — | still images | name says Indian; card labels are 1-9, A-Z (letters), no provenance |
| `suneetpaul/Indian_sign_language_dataset` | 16 | 2026-09-04 | — | still images | name says Indian; labels 1-9, A-Z |
| `Hemg/sign_language_dataset` | 54 | 2024-03-15 | — | still images | labels 0-9, a-z; no ISL/ASL statement |
| `akritRihal/Indian_Sign_Language_dataset` | 69 | 2024-04-14 | — | still images | labels 0-9, a-z minus h/j/z; no source statement |
| `Vedant3907/Hindi-Sign-Language-Dataset` | 24 | 2024-12-30 | — | still images | Devanagari character fingerspelling (ऋ..ह), not words |
| `Vedant3907/Numbers-Sign-Language-Dataset` | 23 | 2024-12-30 | — | still images | digits 1,10,2..9 |
| `HarshadDeshmukh/Marathi-Sign-Language-Dataset` | 15 | 2025-05-08 | — | still images | Marathi letters, not words |
| `VinayHajare/Marathi-Sign-Language` | 86 | 2025-05-07 | — | still images | Marathi letters; card is a model card |
| `KRISH09bha/Hindi-Indian-Sign-language-dataset-ISL` | 11 | 2026-01-25 | — | still images | ISL claim; 48x48 Hindi characters, mirrors Kaggle krishbhagat/indian-sign-language-hindi |
| `SandhyaPitchika/Hindi-Indian-Sign-language-dataset-ISL` | 9 | 2026-03-16 | — | still images | identical card text to KRISH09bha mirror |
| `Vignesh3816/Indian_Sign_Language_Data.gov_Rencoded` | 551 | 2026-03-17 | — | video | ISL — ISLRTC data.gov dictionary re-encode; ~75 GB H.265; grouped mainly A-Z / 0-9 plus vocabulary; MIT claimed by uploader |
| `silentone0725/Indian_Sign_Language_Data.gov_Rencoded` | 8173 | 2026-02-03 | — | video | same card as above (duplicate upload), 8,173 downloads |
| `suneetpaul/Indian_Sign_Language_Data.gov_Rencoded` | 1551 | 2026-09-04 | — | video | same card as above (duplicate upload) |
| `LIGHTscrn/Indian-Sign-language-landmarks-30frames` | 6 | 2026-01-13 | — | landmarks | claims ISL landmarks; README resolves to "Entry not found" |
| `Nilesh213/ISL` | 5 | 2024-04-30 | — | unclear | no card text; cannot verify ISL |
| `ajeet-123/Indian_Sign_Language` | 7 | 2025-11-30 | — | unclear | card is an Apache-2.0 stub only |
| `Ramkumar-AI-developer/Sign_Language_Video_Key_points_Data` | 12 | 2024-12-03 | — | keypoints | card is a license stub; no ISL/ASL statement |
| `CohereLabs/include-base-44` | 26817 | 2025-04-15 | — | text benchmark | NOT sign language — Cohere multilingual text INCLUDE benchmark (false positive) |
| `CohereLabs/include-lite-44` | 1445 | 2025-04-15 | — | text benchmark | NOT sign language (false positive) |
| `Voxel51/American-Sign-Language-MNIST` | 23339 | 2025-07-15 | — | still images | ASL — 34,627 28x28 Kaggle Sign Language MNIST images |
| `ZahidYasinMittha/American-Sign-Language-Dataset` | 1188 | 2025-08-28 | — | video | ASL — 108,618 videos / 2,208 words |
| `Anmolkhurana88/word_level_model_states_include` (model) | 0 | 2025-11-05 | — | see note | name claims word-level INCLUDE weights; no README, 0 downloads |
| `cdsteameight/ISL-SignLanguageTranslation` (model) | 8 | 2024-05-04 | — | see note | card: ISL, trained on Zenodo 4010759 videos; self-reported 44% test accuracy |
| `Hemg/Indian-sign-language-classification` (model) | 73 | 2024-03-15 | image-classification | see note | ViT image-classification; likely letters (same author as letter datasets), card has no label list |
| `hazardous/swin-tiny-patch4-window7-224_isl-finetuned` (model) | 27 | 2023-02-24 | image-classification | see note | auto-generated card, image-classification; no label list or source |
| `sakethchalla/isl-model` (model) | 6 | 2023-04-15 | image-classification | see note | auto-generated card, imagefolder; no class list |
| `sakethchalla/isl-nodel` (model) | 7 | 2023-04-10 | image-classification | see note | auto-generated card, imagefolder; no class list |
| `sakethchalla/my_isl_model` (model) | 7 | 2023-04-09 | image-classification | see note | auto-generated card, imagefolder; no class list |
| `gowtham851/indian_sign_language_model` (model) | 5 | 2025-07-01 | — | see note | Keras tag, no README |
| `meghmodi/Indian-Sign-Language-KairoAI` (model) | 19 | 2026-05-29 | — | see note | ISL; 135 KB README is a project plan ("Planning & Architecture Phase"), not a trained artifact |
| `g-magdy/indian_sign_language` (model) | 0 | 2024-11-02 | — | see note | Apache-2.0 stub only |
| `B20DCCN728/sign-language-detection` (model) | 0 | 2023-11-08 | — | see note | stub only |
| `AkashKhatri/sign-language-interpretor` (model) | 0 | 2023-12-07 | — | see note | name only; stub card |
| `LEKSHMI/SIGN-LANGUAGE` (model) | 0 | 2023-03-18 | — | see note | no README |
| `Parth-Panchal-284/sign-language-lora-model` (model) | 0 | 2024-02-02 | — | see note | no README |
| `vikranth1111/sign_language_detection` (model) | 0 | 2024-01-30 | — | see note | no README |
| `Niharmahesh/Sign_language_recognition_v1` (model) | 0 | 2024-10-24 | — | see note | ASL — card says "ASL Recognition Model" |
| `chiragdaddy/american_sign_language` (model) | 0 | 2024-11-13 | — | see note | ASL by name; no README |

HF summary: the only clean ISL word-video assets here are `ai4bharat/INCLUDE`, `Exploration-Lab/CISLR` (word clips + I3D features, AFL-3.0), and `Exploration-Lab/iSign` (sentence/pose benchmark, gated, research-only). `iSign` is **not** usable for a commercial counter. The largest cluster of "Indian sign language" images on HF is still letters/digits; the data.gov re-encoded dictionary is the one genuine ISL word-video mirror, at ~75 GB and with primarily alphabet/number directory grouping. Most ISL-named models are auto-generated image-classification cards with no class list, no source and no usable weights.

## 4. Kaggle

No Kaggle CLI was used. Slugs, votes, usability, update dates and sizes come from `https://www.kaggle.com/api/v1/datasets/list` and `/view`; the public search page showed **119** datasets for `indian sign language`. File descriptions come from the dataset cards and search snippets. Usability below is the 0–1 API value.

| Slug | Votes | Usability | Updated | File type | Level | ISL / ASL verdict |
|---|---:|---:|---|---|---|---|
| `datamunge/sign-language-mnist` | 1740 | 0.765 | 2017-10-20 | CSV (28x28 pixels) | letters | YES — canonical ASL alphabet, 24 classes |
| `ash2703/handsignimages` | 64 | 0.812 | 2020-04-07 | JPEG images | letters | YES — converted from Sign Language MNIST (ASL) |
| `sm261998/mnist-sign-language` | 3 | 0.471 | 2020-07-23 | CSV | letters | YES — ASL MNIST copy |
| `raviraamvs/indian-american-sign-language-alphabets` | 4 | 0.062 | 2021-12-21 | images | letters | YES — mixed Indian/American alphabets |
| `vaishnaviasonawane/indian-sign-language-dataset` | 114 | 0.312 | 2020-10-04 | 42,000 image files | letters | unverified; 281 MB, no description; likely letters — do not assume ISL |
| `prathumarikeri/indian-sign-language-isl` | 112 | 0.875 | 2021-06-04 | 42,745 image files | letters | mixed — ISL letters/digits assembled from GitHub/Kaggle; "0" taken from ASL set |
| `manushukla009/indian-sign-language-isl` | 1 | 0.500 | 2024-11-16 | images | letters | mixed — merges prathumarikeri ISL + ASL-09az for "0" |
| `soumyakushwaha/indian-sign-language-dataset` | 64 | 0.875 | 2023-08-15 | 702 image files | letters | ISL gesture images; class list not in card |
| `drblack00/isl-csltr-indian-sign-language-dataset` | 51 | 0.875 | 2024-02-21 | 21,074 files (other, CSV); 9 GB | sentences | ISL — sentence-level SLTR, two native signers |
| `atharvadumbre/indian-sign-language-islrtc-referred` | 23 | 0.875 | 2022-05-10 | 36,000 image files | letters | ISL A-Z + 0-9, 1000 images/class, 250x250 |
| `kshitij192/isl-dataset` | 21 | 0.750 | 2022-03-29 | 24,355 image files | letters | ISL alphabets + numbers, black/white background |
| `daskoushik/include` | 20 | 0.750 | 2023-10-12 | 4,286 files; 57 GB | word videos | ISL — INCLUDE mirror, word level |
| `swaptr/isl-video` | 11 | 1.0/10 | 2026-05-22 | 4,285 files (other, JSON); 57 GB | word videos | ISL — all INCLUDE videos |
| `swaptr/indian-sign-language-mediapipe-holistic-landmarks` | 10 | 1.0/10 | 2026-05-22 | Parquet; 2.7 GB | word landmarks | ISL — INCLUDE frames as GISLR-shaped landmarks |
| `eraakash/indian-sign-language-hand-landmarks-dataset` | 11 | 1.0/10 | 2024-09-16 | 1 CSV; 49 MB | letters | ISL fingerspelling A-Z, ~50k rows |
| `kaushikyh/indian-sign-language-words-with-landmarks` | 3 | 0.875 | 2025-03-18 | 1,166 files; 51 MB | word landmarks | ISL — hand + holistic landmarks; used by Uni-Creator/signBridge |
| `manojkumarcs28/indian-sign-language-greetings-video-dataset` | 3 | 0.875 | 2025-11-20 | 108 files; 64 MB | word videos | ISL — INCLUDE greetings subset |
| `arvindvinod/indian-sign-language-dataset-part-1` | 7 | 0.562 | 2025-07-26 | MP4 in ZIPs; 321 MB | letters + a few words | ISL — 3,000+ clips A-Z, 0-9, "Hello"/"Thank You" |
| `vrajesh0sharma7/sign-language` | 7 | 0.688 | 2026-04-08 | image folders; 2.6 GB | letters | ISL claim — A-Z + 0-9 |
| `priyavshah/indian-sign-language-alphabet-dataset-az` | 0 | 0.500 | 2025-11-14 | image folders | letters | ISL claim — A-Z |
| `rushilverma07/indian-sign-language-alphabet-dataset` | 13 | 0.875 | 2025-02-01 | 32,400 image files | letters | ISL claim — A-Z |
| `sarthakhambir/multimodal-indian-sign-language-dataset` | 1 | 0.412 | 2026-07-21 | RGB / pose / mask JPGs | letters | ISL claim — 79 classes: 26 English + 43 Marathi letters + 10 digits |
| `krishbhagat/indian-sign-language-hindi` | 0 | 0.812 | 2024-10-09 | 48x48 JPGs | letters | ISL claim — 40 Hindi character classes, 48,000 images |
| `dwibonbhargabdeka/isl-dataset-mediapipe-hand-landmarks` | 1 | 0.471 | 2026-05-14 | CSV | letters | ISL fingerspelling — 23 static signs |
| `sujoy2000/indian-sign-language` | 1 | 0.938 | 2023-04-21 | JPG images | letters | ISL claim — 38 classes (26 letters, 10 numbers, space, full stop) |

Kaggle summary: the popular high-vote "Indian" sets are **still letters** (`prathumarikeri` 112 votes, `vaishnaviasonawane` 114, `atharvadumbre` 23, `rushilverma07` 13). The word-level options are the INCLUDE mirrors (`daskoushik/include`, `swaptr/isl-video`, `swaptr/...holistic-landmarks`) and the INCLUDE greetings subset; `drblack00/isl-csltr` is sentence-level (9 GB). `datamunge/sign-language-mnist` (1,740 votes) is **American** fingerspelling — the source of the Arshad221b mislabel. `ash2703/handsignimages`, `sm261998/mnist-sign-language` and `raviraamvs/...` are also ASL. `krishbhagat/indian-sign-language-hindi` is Devanagari character images, not counter phrases.

## 5. Worth reading for the counter

1. `not-good-keeper/compact-vit-sign-language` — the split-leakage ladder and 50-word session-disjoint evaluation; the honest accuracy baseline.
2. `aashoday/sanket` — most recent 50-sign INCLUDE baseline, AGPL-3.0, explicit "not a translator" caveat.
3. `Vidit-01/isl-lowdata-slr` — signer-independent protocols and the K-clips-per-word question that matches a small counter vocabulary.
4. `Vidit-01/isl-isolated-40words` — per-word provenance/licence inventory for assembling a counter word list without inventing vocabulary.
5. `notdip/speech-to-isl` — closest speech→recorded-sign shape: Whisper → gloss → fuzzy word match → video assembly.
6. `satyam9090/Automatic-Indian-Sign-Language-Translator-ISL` — older, simpler speech → dictionary → ISL image/GIF lookup; the phrase-mapping layer only.
7. `ai4bharat/INCLUDE` (HF card + Zenodo 4010759) — the word-video inventory and licence; 263 words / INCLUDE-50.
8. `Exploration-Lab/CISLR` (HF card) — 4,700-word ISL inventory with actual clips and I3D features; check AFL-3.0 terms.
9. `jigargajjar55/Audio-Speech-To-Sign-Language-Converter` — read the browser STT + phrase-lookup half; discard the Blender avatar.
10. `swaptr/indian-sign-language-mediapipe-holistic-landmarks` (Kaggle) — INCLUDE landmarks in the GISLR row shape, useful for a small landmark model.

## 6. Traps

- **ASL wearing an Indian label**: `Arshad221b` (267 stars), `arpita739`, `TheoViel/kaggle_islr`; on Kaggle `datamunge/sign-language-mnist`, `ash2703/handsignimages`, `sm261998/mnist-sign-language`, `raviraamvs/...`. On HF `Voxel51/American-Sign-Language-MNIST` and `Niharmahesh/Sign_language_recognition_v1` are honestly labelled ASL. Do not train on any of these for ISL.
- **Star rank is not relevance**: the 971-repo search is dominated by alphabet cameras, OpenCV notebooks and keyword spam; three of the top 15 star hits are not sign-language projects at all.
- **INCLUDE accuracy does not transfer**: published 94.5% (INCLUDE-50) / 85.6% (263 words) is on the authors' split; shared studio sessions leak near-duplicate frames. Session-disjoint numbers are lower.
- **Licence walls**: `Exploration-Lab/iSign` is gated, CC BY-NC-SA 4.0, research-only, no redistribution — wrong for a deployed counter. ISLRTC data.gov reuse terms are not settled by an uploader's "MIT" tag on the H.265 mirror.
- **"INCLUDE" on HF is usually not sign language**: CohereLabs include-base/lite-44 and the many `namejun12000/...include...` sets are text/recommendation benchmarks.
- **Word-named but letter-filled**: most "Indian Sign Language Dataset" Kaggle/HF entries are 26 letters + 10 digits; `prathumarikeri` even borrows "0" from an ASL set. Confirm the label list before downloading.
- **H.265 / 75 GB**: `Indian_Sign_Language_Data.gov_Rencoded` is a re-encode of the government dictionary, grouped mainly by A–Z / 0–9; decode cost and licence need checking before it becomes a counter asset.
- **Paper- or plan-only 2026 repos**: `Vidit-01/*`, `not-good-keeper`, `mitarthpathak/yap-render`, `yashraj-n/ishara` have detailed write-ups but little or no released data/weights; several require extra API keys or local corpora.
- **`LIGHTscrn/Indian-Sign-language-landmarks-30frames` and `Nilesh213/ISL`** resolve to "Entry not found" cards — do not cite them as available data.
