# A canteen menu you can browse in Indian Sign Language

**Build the signed side of an exchange, not a camera that guesses what a person means.** A judge picks four printed item cards, changes their order and puts them in a frame under the webcam. Staff scan once and check the result. A customer can play each option in ISL, replay it and tap **Choose this** under the video. The laptop shows the selected item in large print to the server. Include **Change** and **Clear**. No spoken question or typed English reply is required.

The point is to turn *today’s* paper list into a signed choice board without a signer or a permanent menu. The judge can swap **Tea** for **Coffee**, then try **Soup**: the old sign must disappear, not be guessed or silently retained. The test is whether a selection reaches the server correctly. Whether this is better for Deaf customers than a picture menu is untested.

## What powers it

- **Computer vision:** capture a still, align four printed rows to guides, crop and improve contrast. **Deep learning:** run Tesseract 5 locally with `tesseract-ocr/tessdata_fast` → `eng.traineddata` (revision `87416418`, 4,113,088 bytes, Apache-2.0). The downloaded English model contains convolution and stacked LSTM layers. Use `-l eng --oem 1 --psm 7` per row. It reads print; it knows **zero ISL signs**.[5][6][7][8]
- **Sign language:** use complete, credited ISLRTC Dictionary clips. ISLRTC describes 10,000 terms in its FAQ and says Deaf signers performed the videos. Use its official folders as the reference. The research-use FAQ permits ISL technology development with acknowledgement and no resale or profiteering. Credit **Indian Sign Language Research and Training Centre, Department of Empowerment of Persons with Disabilities, Ministry of Social Justice and Empowerment, Govt. of India** in-app and on slides. Keep assets local; clear any public redistribution, promotional recording or commercial use separately.[1][2]
- **Exact shortlist:** `silentone0725/Indian_Sign_Language_Data.gov_Rencoded` on Hugging Face, revision `453d57a4`. I counted 13,665 MP4 files, not necessarily distinct signs; the uploader reports ~75 GB and labels the re-encode MIT. Do not treat that tag as overriding ISLRTC terms. I fetched, hash-checked and decoded **Banana, Biscuit, Bread, Coffee, Dosa, Milk, Tea, Water** (7,078,379 bytes combined; paths like `T/Tea.mp4`). Optional **Yes, No** add 1,491,660 bytes. All are HEVC: test playback early or convert locally to H.264 without cropping. These checks establish file availability, not linguistic correctness or app performance.[3][4]

**One local app:** Flask on loopback, plain HTML, OpenCV, Tesseract and a small label-to-file table. No training. Match the whole row after case/space normalization, never substrings or nearest words. Show the crop next to the reading for staff confirmation. Blank, uncertain, unsupported or missing clip → **Not available in ISL** plus original crop and manual choice; never auto-order. Discard camera frames after use.

## Delivery gates — 10 days minimum, 13 with one stretch

Use five groups of four: source/rights, vision, interface, independent tests, integration/presentation. One release owner. Each row is an exit requirement; numbers are **targets**, not results.

| Day | Proceed only when… |
|---|---|
| 1 | Check each file against the official entry and caption. Log URL, hash, credit and permitted use. Drop unresolved entries; below four cleared items, stop rather than invent signs. |
| 2 | On the demo CPU, offline, one printed card triggers the correct playable clip; a blank clears it. If necessary use a single aligned slot and scan cards one at a time. |
| 3 | Freeze vocabulary, print template and tests. QA seals 20 unseen layouts, each with three supported items and one distractor. Vary typeface, light and order; no reused development photos. |
| 4 | Get the four crops working on separate practice sheets. Compare raw versus contrast-adjusted OCR; fix the rejection threshold on practice data only. |
| 5 | All supported labels open the correct video. Try `Milkshake`, blank paper and a missing file after a success: no stale video. |
| 6 | Staff review → silent browse/replay → choose → server card → reset works by keyboard and click. No audio-only cue. |
| 7 | A teammate changes the sheet without touching code. Time scan-and-review versus manually ticking the same items; keep manual entry if faster. Freeze the build. |
| 8 | QA runs the sealed set once. Before corrections target ≥54/60 exact known rows and 0/20 unsupported rows accepted. Report errors, rejects and raw-OCR baseline. If short, narrow to one slot, retest on fresh sheets and disclose both runs. |
| 9 | Ten randomized selection tasks deliver the chosen label 10/10 after review. Record scan-to-preview time on the actual laptop. This tests wiring, not sign comprehension. |
| 10 | Cold-start with Wi-Fi off twice. A new operator completes an exchange and recovers from an unknown item. Freeze this version. |
| 11 | **Only stretch: signed staff reply.** Verify Yes and No clips and credits as on day 1. State one question on screen: “Is this item available?” |
| 12 | Staff click Yes or No; play just that sign alongside the chosen item. No returns to the choices; Yes confirms. Changing item clears the answer. |
| 13 | Test both branches for every item offline. Any wrong or stale reply: revert to day 10. |
| 14–20 | Reserve for failures and presentation: 14 fix blockers, 15 fresh regression, 16 evidence slide, 17 check credits, 18 blind card swap, 19 offline rehearsal, 20 demo. No new features. |

## What to tell the judge

**“Where is the sign language?”** Play the dictionary entry, then select it. “The signing is real, prerecorded ISL. The neural network reads the menu; our software links that reading to a signed choice and carries the customer’s selection back to staff. Here are our uncorrected scan counts and our corrected order tests.”

**Do not claim** live sign recognition, English-to-ISL sentence translation, signer-independent accuracy or Deaf-user validation. The iSign paper separates recognition from translation and discusses facial and spatial cues; stitching dictionary words is not a substitute.[9] No student imitation dataset, avatar, speech stack, LLM, cloud dependency, payment system or borrowed accuracy. Fluent ISL users are needed to assess meaning in context, regional fit and actual usefulness before deployment.

## Sources

[1. ISLRTC FAQ · Q19–20, research-use Q23 and Q25](https://islrtc.nic.in/faq/) · [2. ISLRTC official video folders](https://drive.google.com/drive/folders/1U-Pr4r1-cupgNOOq9NH_uTsQnPSVEKco?usp=sharing) · [3. HF mirror · pinned tree](https://huggingface.co/datasets/silentone0725/Indian_Sign_Language_Data.gov_Rencoded/tree/453d57a4f59a4962a5f68eda098672f6d57db947) · [4. Mirror card](https://huggingface.co/datasets/silentone0725/Indian_Sign_Language_Data.gov_Rencoded/raw/main/README.md) · [5. English weights · pinned binary](https://raw.githubusercontent.com/tesseract-ocr/tessdata_fast/87416418657359cb625c412a48b6e1d6d41c29bd/eng.traineddata) · [6. Fast model documentation](https://raw.githubusercontent.com/tesseract-ocr/tessdata_fast/main/README.md) · [7. Licence](https://raw.githubusercontent.com/tesseract-ocr/tessdata_fast/main/LICENSE) · [8. Page modes](https://tesseract-ocr.github.io/tessdoc/ImproveQuality.html) · [9. Joshi et al., iSign · §§4, 6](https://arxiv.org/html/2407.05404v1)
