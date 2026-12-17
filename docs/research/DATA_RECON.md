# DATA_RECON — new ISL data beyond the known five

**Date of all checks:** 2026-12-17 (UTC). **Scope:** data resources for a 4-day (17→21 Dec 2026), free-Colab-T4 + 8 GB VM + laptop-CPU sign→text project at an NSUT college counter.
**Known & excluded from ranking** (per brief): vidit031/isl-isolated-40words, ISL-CSLTR (Mendeley), AI4Bharat INCLUDE, Bridgeconn ISL dictionary, ISLRTC dictionary, iSign, WLASL.

**Verification method.** Every number below was read from a live API/HTTP response on 2026-12-17: HuggingFace `api/datasets/...` (metadata, `/tree` listings with pagination, `/resolve` HEAD/GET), Zenodo `api/records`, DataCite `api/dois`, Mendeley `public-api`, Kaggle `api/v1/datasets/list` + `datasets/view`, and one downloaded ISL500 `.h5`/`.npy` inspected with `h5py`/`numpy`. Items I could not open myself are marked **unverified**. No URL below was constructed without being fetched.

---

## 1. Ranked top picks

| # | Resource | What it actually is | Scale (counted/read) | Modality | Size | License / access | Fit for this project | Main risk |
|---|---|---|---|---|---|---|---|---|
| 1 | **`ISL500/ISL-DATA`** (HuggingFace) | The full ISL500 corpus: 500 glosses × 15 signers, with pre-computed **hands-only MediaPipe** `.h5` and **MMPose 133-keypoint** `.npy` | **500 glosses** (parsed from mapping CSV), **15 signer folders**, **6,740 clips counted in User001**, mapping CSVs reference **86,765 clips** (69,507 train + 17,257 test rows) | pose (2 formats) + RGB video + fold CSVs | MediaPipe ≈ **3.5 GB** (est. 232 MB/user); Pose ≈ 26 GB (est.); Videos ≈ 180 GB → **skip videos** | README: "research and academic use only"; org `bsenselab/ISL500` (empty) declares CC-BY-4.0 → **licence conflict, flag**; open, no gate | **Best fit.** Grows vocab 27→500 with signer IDs for signer-independent tests; no extraction cost; loads on Colab/8 GB VM | README says "500 videos/user ≈ 7,500" but disk+CSV show ~6.7k/user / ~86.7k total; "MediaPipe" is **hands-only (T,2,21,3)**, not holistic — check against current feature pipeline |
| 2 | **Vāksetu ISL Feature Dataset v1.0** (Zenodo 23004815) | Fixed-length (20, 506) MediaPipe-derived feature sequences, 300 classes + reject classes + adapter splits | **118,114 samples** total: `main_positive` 89,883 (300 classes, only 49,081 unique), `refining_phase2` 16,134, `refining_adapter` 6,690 (64 classes), **`negative` 3,915 (23 reject categories)**, `refining_negative` 1,492 | pose features (HDF5) + manifest/quality CSVs | **2.2 GB** single `dataset_consolidated.h5` | **CC-BY-4.0**, open | **High for training a 300-class head + an "unknown/reject" class**; zero preprocessing; 954 `unknown` samples. Independent of your current caches | Recorded mostly by **one author (+ a relative)** = signer-specific; heavy augmentation (49k/89.9k unique); 920 INCLUDE-derived samples; label noise in adapter split (86.7% model-predicted) |
| 3 | **ISLRTC dictionary re-encoded** = `silentone0725/Indian_Sign_Language_Data.gov_Rencoded` (HF) | GoI/ISLRTC *Indian Sign Language Dictionary (till Jan 2024)*, H.265 re-encode, one folder per first letter | **≥13,665 mp4**; **12,564 unique word-labelled clips counted** across 26 letter folders | video only (MP4) | **≈75 GB** (README; original ~200 GB) — **subset by letter** | mirror declares **MIT**; original is data.gov.in OGD (GoI terms **unverified**); open | **Vocabulary coverage for the counter domain** (fee, form, admission, certificate, identity, receipt, document, degree, migration, college, hostel, exam, result, principal, clerk, file, original, verification…). Subset download of 5–10 letters ≈ 3–8 GB | 1 signer, ~1 clip/word → dictionary/retrieval, **not** classifier training; every clip needs extraction (~8.5 s/clip); HEVC decode |
| 4 | **Amrita SLR – Real Time ISL Dataset** (Mendeley `dtg9s785v8`) | 50 common ISL signs in realistic conditions | **50 signs × ~16 clips ≈ 800 videos**, **7 signers**, 7 phone cameras (16–50 MP), 1080p/28 fps, ~2.6 s | video | **1.47 GB** single ZIP | **CC-BY-4.0**; `available: true` (embargo date 2025-09-30 already past); Mendeley | **Best available signer-independent / domain-shift test set** (7 signers, 7 devices, natural backgrounds). Small enough to extract on Colab | Only 50 signs — overlaps only partially with ISL500; must map gloss names to your label space; Mendeley download needs a UA+Referer header (see §3) |
| 5 | **ISLVT — Indian Sign Language Video and Text dataset for sentences** (Mendeley `98mzk82wbb`; also Kaggle mirrors) | Sentence-level ISL video + English gloss, sentence/phrase vocabulary | **152 .MOV videos**, **86 distinct sentence-gloss labels** (counted from the file listing + `marathi-English_ISLgloss1.xlsx`); glosses like "i home reach very late", "my bag color blue" | video + gloss text (XLSX) | **2.87 GB** (153 files) | **CC-BY-4.0**, open, available | **Sentence/discourse eval + phrase bank** beyond CSLTR; can be re-cut into word clips | Signer count not exposed in filenames (**probably 1–2, unverified**); 2 takes per sentence; not signer-independent |
| 6 | **INCLUDE MediaPipe Holistic Landmarks** = `swaptr/indian-sign-language-mediapipe-holistic-landmarks` (Kaggle) | Per-frame landmarks (553/frame: 478 face, 33 pose, 21×2 hands) for the INCLUDE corpus, GISLR parquet layout | **4,284 takes, 263 word classes, 15 categories**, 33–154 frames (median 62) | pose (parquet) | **3.67 GB** | **MIT**; Kaggle login/API key required | Lets you **train** on INCLUDE-263 instead of zero-shot (your 0/57) and saves ~10 h of extraction; drop-in for GISLR-style encoders | Same underlying INCLUDE data (no new signers/vocab); Kaggle download auth; face landmarks are NaN-heavy |
| 7 | **OpenHands v1 — Raw SLR pose datasets** (Zenodo 5558897, AI4Bharat) | 5 **unlabelled** ISL pose corpora for self-supervised pretraining | Sign_Library 3.0 GB, NIOS 11.2 GB, ISH_News 15.7 GB, MBM_Vadodara 23.3 GB, NewzHook 61.2 GB (sizes from API) | pose | 114 GB total; **Sign_Library 3 GB** is the only practical slice | **CC-BY-4.0**, open, per-zip | Signer/scene diversity for unsupervised or domain-adaptive pretraining; **adds no vocabulary** | No gloss labels; big zips; value only if you actually do pretraining — low priority in 4 days |
| 8 | **ISL-FS — Continuous Fingerspelling for ISL** (WSLP@AACL 2025) | 1,308 fingerspelled segments from 499 ISH News videos, aligned word text + frame-level char bounds (ISL-FS-Dense, ICPR 2026) | **1,308 segments, 70 min, 14,814 chars, 3 signers**; Dense adds 11,700+ mined segments | video + character-level text | not stated on page | **CC BY-NC 4.0**, research only; **no download link found on the project page** → **unverified access** | Fingerspelling is directly useful for names at a counter; keypoint baseline reported (5.1% CER) | Access path unclear (page says "link will be added"); NC licence; derived from ISH News/iSign |
| 9 | **`prasadshet/indian-sign-language-video-dataset`** (Kaggle) | Word-level ISL videos from the official GoI ISL YouTube channel | 60 signs, "four contributors", "60 videos each" (wording ambiguous; 3.48 GB) | video | 3.48 GB | **MIT** (Kaggle-declared) | Extra 60-word set with multiple takes; check gloss overlap with ISL500/govt dictionary | Provenance is third-party re-upload of govt videos; 60 signs only |
| 10 | **Sentence-level ISL Translator dataset** (IEEE DataPort `10.21227/7y7b-xf23`) | 75 unique ISL sentences, greetings + conversational | **600 videos, 75 sentences, 4 participants** | video | not listed | **CC-BY-4.0**; IEEE DataPort account | Extra sentence test set (4 signers) | IEEE DataPort login; small; gloss/text file layout unverified |
| 11 | **Samvaad_ISL** (IEEE DataPort `10.21227/r7s3-2a79`) | Devanagari alphabet images + isolated Hindi/English word videos "150–200 per letter" | implies **~4,000–5,000 word videos** + ~6 images/character | video + images | not listed | **CC-BY-4.0**; IEEE DataPort account | Large vocabulary, checked against indiansignlanguage.org | Single creator, plain background; **counts unverified** (only the description was read); account/login |
| 12 | **NITJ-ISLC-CB character dataset** (Zenodo 21713512) | 36 ISL gesture categories from child signers, faces removed | 19.3 MB subset; full set on request | images | 19 MB | CC-BY-4.0 | Negative/child-signer robustness; not sequence data | Static images, tiny subset |

---

## 2. Why ranks 1–5 matter for *this* project (evidence, not vibes)

**Counter-domain vocabulary coverage (counted).** I parsed the ISL500 gloss list from `MappingFiles/PersonDependentTrain.csv` (500 unique glosses + 3 `fold_*` header artefacts) and the govt-dictionary file list (12,564 unique labels, 26 letter folders), then checked a hand-written list of 60 counter terms:

- **ISL500 covers (16/60):** bank, office, student, university, library, help, thankyou, please, date, birthday, time, wait, go, tomorrow, today, paper — *no* fee/form/admission/certificate/card/address/exam/result.
- **Govt dictionary covers (≈33/60):** fee, form, admission, certificate, card, identity, name, address, sign, exam, result, receipt, document, degree, migration, college, hostel, library, pay, payment, enquiry, question, help, please, date, birthday, number, come, go, paper, file, original, principal, clerk, verification, zero.
- **Neither list contains:** transfer, transcript, scholarship, marksheet, signature, tc, duplicate, late, leave, correction.

Practical reading: **ISL500 = the training set** (500 words, 15 signers, pose pre-computed), **govt dictionary = the vocabulary/retrieval backstop** (fee/form/admission/certificate coverage, 1 clip each), and **neither solves counter-specific words** — the counter script will still need a hand-built few-shot set or fingerspelling fallback.

**Format check on ISL500 (downloaded and opened).**
- `Landmarks/MediaPipe/ISL_DATA_USER001/Absent__session106__clip014.h5` → one dataset `intermediate`, shape **(166, 2, 21, 3) float32**, attrs `native_fps=30`, `num_frames=166`, `shape='(166, 2, 21, 3)'`. **Hands only, no face/pose.**
- `Landmarks/Pose/User001/Absent__session43__clip031.npy` → **(162, 133, 3) float32** (COCO-WholeBody-style 133 keypoints).
- Filenames: `<Gloss>__session<N>__clip<NNN>.h5`; a second round is stored as `_mnt_9a528fe4-..._ALL_CLIPS_R2_Clips_R2_user001_<Gloss>__...`. Two rounds per user, same 500 glosses.
- `MappingFiles/PersonDependentTrain.csv` header is `fold_0`; the file contains fold markers `fold_0/1/3/4` and 69,507 path rows (all 15 users). `PersonDependentTest.csv` header `fold_2`, 17,257 rows. **"PersonDependent" = signer-dependent folds** — for signer-independent reporting, split by `ISL_DATA_USERxxx` folder yourself.

**Licence conflict to resolve before a public write-up:** `ISL500/ISL-DATA/README.md` says "research and academic use only. Please contact the dataset authors for commercial use inquiries", while `bsenselab/ISL500` (an otherwise empty repo) carries `license: cc-by-4.0`. Treat as academic-research-only until the authors confirm.

---

## 3. How to download (verified paths only)

### 3.1 ISL500 landmarks (pick one modality; **never** snapshot the whole repo)
```bash
pip install -U "huggingface_hub[cli]"
# hands-only MediaPipe landmarks, ~3.5 GB estimated
hf download ISL500/ISL-DATA --repo-type dataset \
  --include "Landmarks/MediaPipe/*" "MappingFiles/*" \
  --local-dir /data/isl500_mp
# 133-keypoint MMPose landmarks, ~26 GB estimated (optional)
#   --include "Landmarks/Pose/*"
```
- Per-user listing is **paginated at 1,000 entries** on the API; don't infer counts from one `/tree` call.
- Video folder is ~12 GB *per user* (180 GB total) → skip; extract from landmarks.
- Viewing/loading a landmark file needs `h5py` (read `f["intermediate"]`, attrs for fps) / `numpy.load`.

### 3.2 Vāksetu (2.2 GB)
```bash
curl -L -o dataset_consolidated.h5 \
  'https://zenodo.org/records/23004815/files/dataset_consolidated.h5?download=1'
curl -L -O 'https://zenodo.org/records/23004815/files/manifest_consolidated.csv?download=1'
```
Groups: `main_positive`, `refining_phase2`, `refining_adapter`, `negative`, `refining_negative`; each has `data` (N,20,506) float32, `labels` (index into `class_names`), `domains`; root attrs hold counts/provenance.

### 3.3 Govt ISLRTC dictionary subset (avoid the 75 GB full pull)
```bash
# example: letters F, R, S, C, A only (~5 letters ≈ 3-8 GB)
hf download silentone0725/Indian_Sign_Language_Data.gov_Rencoded --repo-type dataset \
  --include "F/*" "R/*" "S/*" "C/*" "A/*" --local-dir /data/govt_isl
```
Filenames are `<Word>.mp4` per letter folder (e.g. `A/A-roll.mp4`, `F/...`). License on the mirror is MIT; the upstream resource page (`https://www.data.gov.in/resource/indian-sign-language-dictionary-till-january-2024`) is JS-rendered and I could not read its terms directly — **upstream licence unverified**.

### 3.4 Amrita SLR (1.47 GB, single ZIP)
Mendeley's `file_downloaded` URL returns **403 without a browser UA + Referer**, 206 with them:
```bash
curl -L -r 0-100 -o /dev/null -w '%{http_code}\n' \
  -H 'User-Agent: Mozilla/5.0 (X11; Linux x86_64) Chrome/124' \
  -H 'Referer: https://data.mendeley.com/datasets/dtg9s785v8/1' \
  'https://data.mendeley.com/public-files/datasets/dtg9s785v8/files/e575af73-1d81-44ff-82ec-07786b5e5d19/file_downloaded'
# then full download without -r 0-100
```
(Metadata + file IDs: `https://data.mendeley.com/public-api/datasets/dtg9s785v8/files?folder_id=root&version=1`.)

### 3.5 ISLVT (152 videos, 2.87 GB)
```bash
curl -s 'https://data.mendeley.com/public-api/datasets/98mzk82wbb/files?folder_id=root&version=1' \
 | python3 -c "import sys,json;[print(f['filename']+'\t'+(f['content_details'].get('download_url') or '')) for f in json.load(sys.stdin)]"
```
Then GET each `download_url` with the same UA+Referer headers. Gloss spreadsheet: `marathi-English_ISLgloss1.xlsx`. Kaggle mirrors: `manojkumarcs28/indian-sign-language-video-and-text-dataset` (435 MB, CC BY-SA 4.0, adds Marathi), `kabhishekk1/islvt-v1` (2.7 GB, MIT).

### 3.6 INCLUDE MediaPipe landmarks (3.67 GB)
Needs Kaggle credentials (`~/.kaggle/kaggle.json`): `kaggle datasets download -d swaptr/indian-sign-language-mediapipe-holistic-landmarks`. One row per (frame, landmark), 553 landmarks/frame — GISLR-compatible. **Not downloadable from this VM without a Kaggle token.**

### 3.7 OpenHands pose Zips (only if doing pretraining)
```bash
curl -L -O 'https://zenodo.org/records/5558897/files/Sign_Library.zip?download=1'      # 3.0 GB
curl -L -O 'https://zenodo.org/records/6731224/files/Indian.zip?download=1'            # 28 MB, ISL fingerspelling pose
```
(Others: `NIOS.zip` 11.2 GB, `ISH_News.zip` 15.7 GB, `MBM_Vadodara.zip` 23.3 GB, `NewzHook.zip` 61.2 GB.)

### 3.8 Time-savers on corpora you already have
- `unicreator/isign-mediapipe-keypoints-3d-10` (Kaggle, 1.5 GB) — MediaPipe keypoints for a 10% sample of iSign.
- `inferno12123/isign-stage2-20k` (Kaggle, 9.2 GB, CC BY-NC-SA 4.0) — 20k iSign translation subset (16k/2k/2k); `manaskoyande/isign-stage2-hand-cache` (1.4 GB) — cached hand features.
- `axijit/isl_csltr_extracted_features` (HF, 2,142 `.npy` + checkpoint) — CSLTR features already extracted; same source corpus, saves extraction.

---

## 4. Transfer-only / non-ISL (not ranked)

| Resource | What | Licence | Why only transfer |
|---|---|---|---|
| SignerX `SignVerse-2M` (HF, 12.3k downloads) | large sign-generation corpus (card not read) | not checked | size/format unclear; not ISL — **unverified**, inspect before use |
| GISLR / `cristaliss/islr-hands-only-dataset` (Kaggle, 108 MB, ODC-By) | ASL isolated-sign hands-only stats (94,477 × 42 × 3) | ODC-By | ASL; useful only as a hand-shape prior |
| How2Sign landmark derivatives (`ASL-Live-Video-Translation/how2sign-realigned-mediapipe`, `bdanko/how2sign-landmarks-curated-normalized`) | ASL sentence pose | varies | ASL sentence data; cross-lingual transfer, low ROI in 4 days |
| BIM-SIGN Pose (Zenodo 21631884, ~19 GB, CC BY-NC 4.0), SignBD-Word (Zenodo 6779843, 24 GB, CC BY-SA 4.0), AzSLD (Zenodo 14222948) | Malaysian / Bangla / Azerbaijani word-level video or pose | NC / SA | different sign languages; only for architecture pretraining |

---

## 5. What to skip (and why)

- **Static alphabet / character **image** datasets** — `dhananjayka/isl-dataset-spit`, `prekshapalva/indian-sign-language` (3.85 GB, "pose skeletons" but images), `prathumarikeri/indian-sign-language-isl`, `manushukla009/indian-sign-language-isl`, `atharvadumbre/indian-sign-language-islrtc-referred` (CC BY-NC-SA), `eraakash/...-hand-landmarks` (static, CC BY-SA), `kaushikyh/...-words-with-landmarks` (INCLUDE-derived images, 80 words), `2tj6c7pzfk` (1.29 GB static RGB+pose+mask, 79 Marathi/English/digit classes, 4 participants). All static frames, not video sequences — wrong shape for a temporal sign-to-text model, and folder-name labels only.
- **Static phrase image sets** — `w7fgy7jvs8` (336 MB, 44 phrases × 40 images), `y8vg69brn2` (40 signs × 30 images, NumPy), `s6kgb6r3ss` (18,000 images, 20 words, 8 people). Images, not video; the phrase wording is unreliable as gloss.
- **`GiaKietCP/Indian-Sign-Language`** (HF) — 309 word folders, ~8,023 clips **~16 MB each ⇒ ~128 GB**, no README, no licence, no signer IDs. Not downloadable here; provenance unknown.
- **`swaptr/isl-video`** (56.7 GB) and **`daskoushik/include`** — verbatim INCLUDE video re-uploads (duplicate of data you have).
- **Include50 derivatives** (Zenodo 19845867 / 19844961 / 18336014 / 18332429, Zenodo 18336013) — INCLUDE-50 subset and keypoints; duplicates known INCLUDE data (the 428 MB `raw_train_test_val_processed_dataset.h5` is only worth it if you want a fast INCLUDE-50 landmark file).
- **`silentone0725` / `niharika-2510` / `suneetpaul` mirrors of Bridgeconn** — same 3,188-clip Bridgeconn set you already hold.
- **`ISL-50` (Zenodo 18879506)** — 800 videos / 50 classes / 4 students, but files are a 0-byte placeholder and the payload is a Google-Drive link; academic-only. Low value vs Amrita.
- **`BharatSign` (Zenodo 24676493)** — paper/docx only, no data.
- **`LIGHTscrn/Indian-Sign-language-landmarks-30frames`** — repo contains only `.gitattributes`; empty.
- **ISL3D** (500 words/59 joints, VICON) — cited in surveys but I found no open download in this pass; likely request-only → **unverified, assume unavailable**.
- **`NITJ-ISLC-CB`, `ISLVT`, `Amrita` signer metadata** — none publish signer IDs in filenames; don't claim signer-independent numbers from them.

---

## 6. Verified links / status (2026-12-17)

| URL | HTTP |
|---|---|
| `https://huggingface.co/api/datasets/ISL500/ISL-DATA` | 200 |
| `https://huggingface.co/datasets/ISL500/ISL-DATA/resolve/main/Landmarks/MediaPipe/ISL_DATA_USER001/Absent__session106__clip014.h5` | 200 (34,763 B) |
| `https://huggingface.co/datasets/ISL500/ISL-DATA/resolve/main/Videos/User001/Absent__session106__clip014.mp4` | 200 |
| `https://huggingface.co/datasets/silentone0725/Indian_Sign_Language_Data.gov_Rencoded/resolve/main/A/A-roll.mp4` | 200 |
| `https://zenodo.org/records/23004815/files/dataset_consolidated.h5?download=1` | 200 |
| `https://zenodo.org/records/5558897/files/Sign_Library.zip?download=1` | 200 |
| `https://zenodo.org/records/6731224/files/Indian.zip?download=1` | 200 |
| `https://data.mendeley.com/public-api/datasets/98mzk82wbb/files?folder_id=root&version=1` | 200 (153 files, 2,866 MB) |
| `https://data.mendeley.com/public-files/datasets/98mzk82wbb/files/<id>/file_downloaded` (UA+Referer) | 206 |
| same URL without UA/Referer | 403 |
| `https://www.kaggle.com/api/v1/datasets/view/swaptr/indian-sign-language-mediapipe-holistic-landmarks` | 200 |
| `https://www.data.gov.in/resource/indian-sign-language-dictionary-till-january-2024` | 200 but JS shell — terms unreadable |

**Not verified:** IEEE DataPort file contents/counts for `7y7b-xf23`, `r7s3-2a79`, `vfyn-1246` (descriptions only); Samvaad_ISL actual clip count; ISLVT signer count; ISL-FS download availability; upstream data.gov.in licence text; ISL3D availability.

---

## 7. Suggested 4-day allocation

1. **Day 1 — ISL500 landmarks.** `hf download ... "Landmarks/MediaPipe/*" "MappingFiles/*"` (~3.5 GB), build 500-class manifest from CSV folds, pick a 15-signer train/test split by user folder (for the signer-independent claim), train the existing encoder. Keep the 27-word ISL500 result as the old baseline.
2. **Day 1–2 — Vāksetu.** Pull 2.2 GB HDF5; train a second head on 300 classes + 5 reject groups; report as a separate 300-class model (not mixed with ISL500 accuracy claims). Use `negative`/`refining_negative` to give the app an "unknown/not a sign" action.
3. **Day 2 — govt dictionary subset.** Download 5–10 letter folders (fee/form/admission/certificate/identity/receipt/…), extract MediaPipe hands + pose on Colab, use as a **retrieval/dictionary layer** for words outside the 500 — not as classifier training data.
4. **Day 2–3 — held-out realism checks.** Amrita (7 signers/devices, 1.47 GB) and ISLVT (86 sentence glosses, 2.87 GB) as external test sets. Report numbers separately; neither is signer-labelled.
5. **Only if time remains:** swap in `swaptr` INCLUDE landmarks to train (not zero-shot) on INCLUDE-263; OpenHands `Sign_Library.zip` for self-supervised pretraining; fingerspelling via `OpenHands Indian.zip` (28 MB) if names need spelling.
