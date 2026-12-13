# Who to ask

Student capstone, private demo, not a product and not commercial. Ask only where the licence does not already allow that. Code under Apache, MIT, or CC-BY-NC does not need a letter. Cite it.

## Already allowed for a non-commercial demo

- MediaPipe. Apache-2.0.
- INCLUDE training code, `vendor/INCLUDE`. MIT.
- OpenHands INCLUDE weights, `checkpoints_v1`. Apache-2.0 code. The labels are INCLUDE's 263 words.
- SignBridge gloss model. Apache-2.0. ASL glosses, so the code only.
- Kaggle ASL landmark model, `sign/kaggle-asl-signs-1st-place`. MIT. ASL labels. Retrain.
- ISL fingerspelling weights, `kirandevraj/ISL-Fingerspelling`. CC-BY-NC-4.0. Letters only. Attribute the author. No letter needed.
- INCLUDE videos on Zenodo, record 4010759. The files are public. The record that was opened does not add a commercial ban. Cite IIT Madras and AI4Bharat. 56.8 GB, 263 words, not your counter phrases.
- iSign, [Exploration-Lab/iSign](https://huggingface.co/datasets/Exploration-Lab/iSign). The card says free for research, not for commercial use. The ask is the Hugging Face gate: log in and accept the conditions. 228 GB. Do not redistribute the videos. Sentence-level, not isolated counter phrases.

## Ask these

| Who | For | Where | What to say |
|---|---|---|---|
| Talking Hands | Permission to show their ISL clips inside a private student demo. 1,344 signs, Deaf signers. Their terms reserve the videos. | [talkinghands.co.in/contact](https://talkinghands.co.in/contact). The address is on that page. It did not come through in a fetch. | Name, college, Samsung Innovation Campus capstone, non-commercial, private demo, you will credit them, you will not publish the files. |
| ISLRTC | Dictionary and educational ISL videos in the demo, or a pointer to which set a student may use. | islrtcnewdelhi@gmail.com. Phone 011-26327558 / 26327550. [Contact page](https://www.islrtc.nic.in/contact-us). | Same. Ask for the dictionary videos and any textbook clips, not a live interpreter. |
| FDMSE / RKMVERI | The FDMSE-ISL set: 2,002 everyday signs, 20 deaf signers, isolated clips, research use on request. This is the closest ready vocabulary to a counter. | [cs.rkmvu.ac.in/~isl/dataset.html](https://cs.rkmvu.ac.in/~isl/dataset.html). The page asks for name, institution, and intended research use. No email was printed on the page. | Say isolated-word recognition for a college capstone, non-commercial, you will not redistribute. |
| NCERT / DIKSHA | The ISL educational videos NCERT announced with ISLRTC (thousands of lesson clips, dictionary on DIKSHA). | No address was verified. Ask ISLRTC to point you to the NCERT contact, or use the DIKSHA help desk. | Ask to embed or link lesson clips in a private demo. |
| A YouTube channel, only if you want that channel's video inside the demo | News, a speech, a conference with a signer and subtitles. | The channel's own About page. Do not use a scraped address. | One channel at a time. Ask to use specific videos in a non-commercial college demo. Subtitles are the speech, not sign names, so say you will use them as sentence pairs, not as word labels. |

## Do not spend an email on these

- Open translation from a conference video. The public version of that data is already iSign. Accept the gate instead of writing to every news channel.
- Alphabet models and ASL datasets. They are the wrong language, and the useful code is already licensed.
- NIELIT SignVert. No dataset was found to request.

## Paste

Subject: Student request, non-commercial ISL demo

I am a B.Tech student at NSUT, New Delhi, on the Samsung Innovation Campus capstone. The project is a private, non-commercial demo: a fixed list of Indian Sign Language phrases for a college counter. It is not a product and it will not be sold.

I am asking permission to use your ISL videos inside that demo, shown to the course examiners, with your name on the slide. I will not upload the files publicly and I will not use them commercially.

If a research download is enough, and showing the clips is not allowed, please say so and I will only train a model and cite you.

Name, roll number, college, and a one-line description of the demo.
