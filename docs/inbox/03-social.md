# 03 — Social: Indian Sign Language projects, datasets, demos

Collected 2026-12-13 (IST). Read-only: no posts, votes, follows or likes. Only `old.reddit.com` was used for Reddit; `www.reddit.com` JSON is 403 from this machine.

## Method / coverage

- **Reddit** — Camofox REST (`userId=reddit-biopicker`), reused tab `b294631f-5223-49cc-aadc-4775bc0fd497`; each page navigated, 6 s render wait, then a single `evaluate` returning `JSON.stringify` of title, displayed score, post text and top comments. Queries run one at a time: `indian sign language recognition`, `INCLUDE dataset sign`, `ISL translator`, `sign language huggingface`, `ISLRTC dictionary`; follow-ups: `sign language recognition`, `ISL dataset`, `Indian sign language recognition project`, `sign language model`, `Indian sign language dataset`, `ISL-CSLTR`, `HWGAT sign`, `INCLUDE dataset Indian Sign Language`, `ISL recognition`.
- **X** — `x_feed_rest.py --user x-main --passes 3` on five quoted search URLs: `"Indian Sign Language" dataset` (4 posts), `"Indian Sign Language" github` (0 — page did not render), `ISLRTC dictionary` (11), `SignVert NIELIT` (2), `INCLUDE AI4Bharat sign` (0 — page did not render). Retries: `"Indian Sign Language" github dataset` (0), `INCLUDE AI4Bharat sign language` (0), `iSign Indian Sign Language dataset` (1). Four "Show more" statuses were re-opened individually with the same script at `--passes 1` and are marked below.
- Deduplicated by status URL / permalink before filtering. Census/policy-only and news-meme threads were dropped.
- **Already opened earlier, not recounted as new findings:** Reddit `1hpocgy`, `1lk8y4u`, `1xl7uru`; X `2069348388412510294` (ISLRTC–IITK MoU), `2022555222728667359` (NIELIT SignVert live demo), `2110612790654144816` (NewsTongue 89.8% claim — paper was not opened). No new comments were read on those.

## Reddit — project/dataset threads opened (10)

Scores are the displayed values at collection time; low-score posts render as 0–4.

1. **SignBridge — low-cost ISL recognition for classrooms** — https://old.reddit.com/r/datasets/comments/1rkpqhb/working_on_a_lowcost_sign_language_recognition/ — score 1, 5 comments. Author (CS student) built webcam sign→text plus teacher speech→live captions, MediaPipe Holistic landmarks → normalisation → Random Forest, FastAPI + React, word-level signs, targets laptops without GPUs; asking for ISL datasets and small-dataset collection advice. Sharpest comment: "Even 20–30 samples per sign across a few people can make a lightweight model much more stable" (fixed camera, few volunteer signers); same comment plugs a vendor for synthetic data, so treat that part as promotional.
2. **Continuous ISL fingerspelling for STEM jargon** — https://old.reddit.com/r/AssistiveTechnology/comments/1w9z4rp/building_an_isl_continuous_fingerspelling/ — score 1, 2 comments. Author built MediaPipe 126-D hand landmarks → custom Random Forest, claims 98.8% on static letters, now working on relative-coordinate normalisation to remove camera-depth bias; wants Deaf/HoH user research before frontend. Sharpest comment (Deaf commenter): "Who does this serve? Hearing people or deaf people? This will take work away from very valuable human interpreters… Sign languages utilizes more than just handshapes." The author replied that the scope is only fingerspelling of names/technical words, not conversation.
3. **Robust ISL Translator — final-year survey** — https://old.reddit.com/r/SampleSize/comments/1orsukv/feedback_for_my_final_year_project_a_robust_isl/ — score 2, 1 comment. Student is scoping a translator for bad lighting / shaky phone cameras via a 5–7 min survey; no code or dataset named yet. Only comment is AutoModerator boilerplate — no substantive feedback.
4. **ISL skeleton classifier for hospital communication** — https://old.reddit.com/r/deeplearning/comments/1toza1r/isl_skeletonbased_classifier_for_medical_aid/ — score 1, 2 comments. India-based HS senior building ~200 clinical signs from MediaPipe Holistic keypoints, 15–25 videos/sign, signer-independent splits, tablet-CPU target; asks whether fine-tuning OpenHands SL-GCN beats training from scratch, also names ViT, CNN-LSTM, HWGAT and quantisation. Sharpest response: another Indian commenter offers synthetic-data generation via a game engine and asks to join — no technical answer to the fine-tune question.
5. **MediaPipe skeletons for an ISL review paper** — https://old.reddit.com/r/computervision/comments/1qwn8dm/viability_of_mediapipeextracted_skeleton_data_for/ — score 2, 0 comments. Author wants to compare LSTM, GCN, GCN+LSTM and HAT using **ISL-CSLTR** (700 videos, 100 sentences, ~7 signers, ~8 GB) by extracting landmarks instead of training on raw video; worried the small sample makes the comparison trivial.
6. **BTech ISL project — resource request** — https://old.reddit.com/r/TeenIndia/comments/1ui7gm4/final_year_btech_project_on_indian_sign_language/ — score 1, 2 comments. Student asks for ISL image/video datasets, GitHub repos, beginner papers and a tech stack; no build described. Both comments were removed/emoji only.
7. **Sign recognition project with variable-length video** — https://old.reddit.com/r/computervision/comments/19asalb/urgent_help_needed_for_sign_language_recognition/ — score 0, 5 comments. Author extracts per-frame MediaPipe hand/pose/face landmarks on **WLASL-2000**, flattens to rows, trains a small CNN, 30 gestures, panel insisted on WLASL gestures; blocked on variable frame counts and real-time detection. Sharpest exchange is "You finished your project?" / "yes man I finished it.." and "is it open sourced?" — no answer in thread.
8. **Smart Glove sign-language dataset request** — https://old.reddit.com/r/datasets/comments/1x9t2vv/looking_for_a_sign_language_smart_glove_dataset/ — score 1, 2 comments. Graduation project uses 5 flex sensors + 1 IMU per glove, 2 ESP32s; wants raw sensor readings labelled by sign class (static/dynamic, two-handed), finds only image/video/MediaPipe datasets. No substantive comments extracted.
9. **Bi-LSTM mobile sign-to-word app** — https://old.reddit.com/r/MachineLearning/comments/1pepjtf/r_machine_learning_model_algorithm_for_sign/ — score 4, 3 comments. Author has 150 words/class, Bi-LSTM over MediaPipe pose+hand landmarks, reports landmark instability on mobile and confusion between similar signs. Sharpest comment: "Sign language recognition is a seq2seq problem, just like speech recognition… CTC or Transducer loss functions will give you better results than using CE loss… I'd bet that a Conformer encoder trained on a multi task loss function with CTC, Transducer, and Attention decoder will perform the best." Another commenter points to `neccam/slt` and the SLRTP challenge; a third warns raw-RGB I3D/SlowFast avoids unreliable mobile landmarks.
10. **Adjacent (ASL, not ISL): open-source SignLanguage app** — https://old.reddit.com/r/developersIndia/comments/121lhf4/trained_ml_models_using_tensorflowjs_to_classify/ — score 1499, 94 comments. Author `NOTTHEKUNAL` and team built a browser TensorFlow.js ASL alphabet classifier / learning app with 20,000+ ASL phrase videos, A–Z and 1–10 curriculum, quizzes and games; posted demo + GitHub links. Sharpest comment (59 pts): "The student copied the whole code from Nicolas Renotte's YouTube video" — an allegation by a commenter, not verified here.

Excluded as news/memes: `16lrx8k`, `1lk8x2u`, `1lk8zkv` (the already-opened `1lk8y4u` is the same story).

## X — posts kept (project / dataset / demo named)

Dates are as displayed on X; relative dates in 2026 are labelled as such.

- https://x.com/ashuMod/status/1822803252959973813 — **Ashutosh Modi (@ashuMod), Aug 11, 2024**. "iSign: A Benchmark for Indian Sign Language Processing" ACL 2024 poster; "explore the dataset via Hugging Face: Exploration-Lab/iSign". **Opened the status URL with the same script** (`--passes 1`) because search text was cut at "Show more"; full post confirms the HF dataset name.
- https://x.com/advaith_sridhar/status/1816121657993617446 — **@advaith_sridhar, Jul 24, 2024**. "Happy to announce that our dataset on Indian Sign Language (INCLUDE) is now on AI4Bharat's HuggingFace! … INCLUDE, with 4000+ videos, is one of the biggest ISL datasets out there."
- https://x.com/mokshmalik5775/status/1649324385155833861 — **@mokshmalik5775, Apr 21, 2023**. "Just developed a project using #YOLOv5 for real-time detection of Indian Sign Language alphabets. By building a custom-made dataset of ISL alphabets…"
- https://x.com/ncert/status/1970458810788561188 — **@ncert, Sep 23, 2025**. Lists resources: PM e-Vidya ISL Channel 31, "Over 3,239 ISL educational videos: Including 2,256 subject glossaries and 469 vocabulary videos", "A 13,000+ word ISL dictionary", PRASHAST app, 21,000+ trained teachers. **Opened the status URL with the same script** (`--passes 1`) because the search text was cut at "Show more".
- https://x.com/socialpwds/status/1838547764155752727 — **@socialpwds, Sep 24, 2024**. Sign Language Day 2024: "2500 new terms in ISL launched Dictionary", 100 ISL concept videos for Class 6, "Indian Sign Language Dictionary in 10 languages", with YouTube links. **Opened the status URL with the same script** (`--passes 1`) because the search text was cut at "Show more".
- https://x.com/ncert/status/1811323836257730867 — **@ncert, Jul 11, 2024**. "Universal Design of Learning (UDL)-based Indian Sign Language (ISL) dictionary jointly crafted by ISLRTC and NCERT is available free of cost on the DIKSHA platform" (link to `diksha.gov.in/play/collectio…`). **Opened the status URL with the same script** (`--passes 1`) because search text was cut at "Show more"; identical claim also posted May 24, 2024 (`1793949100918088079`, not double-counted).
- https://x.com/islrtc/status/1814292693956104519 — **@islrtc, Jul 19, 2024**. "Notice for Validation of ISL Dictionary videos" — draft videos on a Google Drive folder, comments by email; a live dictionary-video corpus being reviewed.
- https://x.com/islrtc/status/1811393585859706903 — **@islrtc, Jul 11, 2024**. Invites feedback on ISL Dictionary Videos parts 1–3 via `interactrapp.com` links.
- https://x.com/islrtc/status/1838521017251053638 — **@islrtc, Sep 24, 2024**. Direct YouTube links for the 2500 new terms, 100 ISL concept videos, dictionary in 10 languages, deaf-role-model videos and ISL stories.
- https://x.com/NIELITIndia/status/2023726044180811853 — **@NIELITIndia, Feb 17, 2026**. At AI Impact Summit 2026, lists **SignVert** among NIELIT AI initiatives alongside Indic Dubbing Studio. (The earlier SignVert live-demo post `2022555222728667359` was already opened and is not recounted.)

Dropped: policy/Census/event-only posts with no dataset (`socialpwds` event announcements, NCERT 1970458807948947894) and the two already-opened posts listed above.

## LinkedIn

LinkedIn: login wall, not opened. `web_extract` returned `login_required` for the LinkedIn search URL; no LinkedIn post was opened or quoted. Search listings only (not opened): the Ashutosh Modi post `https://www.linkedin.com/posts/dr-ashutosh-modi-3907835_legalnlp-acl2024-ai-activity-7201191412653047808-Qgy6` ("first ever large scale dataset and benchmark for Indian Sign Language") and `https://linkedin.com/pulse/ai-powered-indian-sign-language-translation-inclusive-chatterjee-lqwdc` (user-centred ISL translation design/dataset collection).

## Projects named by people

Deduplicated URLs of project/dataset/demo resources and the posts that name them (no repeats):

- https://huggingface.co/datasets/Exploration-Lab/iSign — iSign benchmark (source: https://x.com/ashuMod/status/1822803252959973813)
- https://x.com/advaith_sridhar/status/1816121657993617446 — INCLUDE ISL dataset, 4000+ videos, on AI4Bharat Hugging Face (no direct dataset URL in post text)
- https://x.com/mokshmalik5775/status/1649324385155833861 — YOLOv5 real-time ISL alphabet detection + custom dataset
- https://old.reddit.com/r/datasets/comments/1rkpqhb/working_on_a_lowcost_sign_language_recognition/ — SignBridge (MediaPipe + Random Forest + FastAPI/React)
- https://old.reddit.com/r/AssistiveTechnology/comments/1w9z4rp/building_an_isl_continuous_fingerspelling/ — continuous ISL fingerspelling translator
- https://old.reddit.com/r/deeplearning/comments/1toza1r/isl_skeletonbased_classifier_for_medical_aid/ — 200-sign ISL clinical classifier, SL-GCN / OpenHands, HWGAT
- https://old.reddit.com/r/computervision/comments/1qwn8dm/viability_of_mediapipeextracted_skeleton_data_for/ — ISL-CSLTR-based LSTM/GCN/HAT review
- https://old.reddit.com/r/SampleSize/comments/1orsukv/feedback_for_my_final_year_project_a_robust_isl/ — Robust ISL Translator
- https://old.reddit.com/r/TeenIndia/comments/1ui7gm4/final_year_btech_project_on_indian_sign_language/ — ISL resource/dataset request
- https://old.reddit.com/r/datasets/comments/1x9t2vv/looking_for_a_sign_language_smart_glove_dataset/ — ESP32 + flex-sensor / IMU Smart Glove
- https://old.reddit.com/r/MachineLearning/comments/1pepjtf/r_machine_learning_model_algorithm_for_sign/ — Bi-LSTM mobile sign-to-word app
- https://old.reddit.com/r/computervision/comments/19asalb/urgent_help_needed_for_sign_language_recognition/ — WLASL-2000 sign/text pipeline
- https://signlanguage.webdrip.in/ — open-source ASL learning app demo (source: https://old.reddit.com/r/developersIndia/comments/121lhf4/trained_ml_models_using_tensorflowjs_to_classify/)
- https://github.com/Narottam04/SignLanguage — that app's repository
- https://x.com/ncert/status/1970458810788561188 — 3,239 ISL educational videos, 13,000+ word ISL dictionary, PRASHAST
- https://x.com/socialpwds/status/1838547764155752727 — 2,500 new ISL dictionary terms, 100 concept videos, 10-language dictionary
- https://x.com/ncert/status/1811323836257730867 — UDL ISL dictionary on DIKSHA (ISLRTC + NCERT)
- https://x.com/islrtc/status/1814292693956104519 — ISL dictionary draft-video validation corpus
- https://x.com/islrtc/status/1811393585859706903 — ISL Dictionary Videos parts 1–3 feedback
- https://x.com/islrtc/status/1838521017251053638 — ISLRTC dictionary / concept-video YouTube links
- https://x.com/NIELITIndia/status/2023726044180811853 — SignVert (NIELIT ISL communication & education system)
- https://github.com/neccam/slt — sign-language translation code named in a comment on https://old.reddit.com/r/MachineLearning/comments/1pepjtf/r_machine_learning_model_algorithm_for_sign/
