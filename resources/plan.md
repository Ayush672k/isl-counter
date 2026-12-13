# Build plan

The capstone is a counter. Speech or text plays one ISL sign. A webcam reads one ISL sign back. One gloss at a time. Not a sentence translator.

Both of those stages already have a page from RKMVERI, opened on 2026-12-13. See `parts.md`. The plan is to narrow their system to the counter, not to invent a new one.

## What is now reasonable to believe

- Isolated ISL recognition is a built thing. Their signer-disjoint result is 95.67% on 2,002 words. The demo page exists. The training code is MIT and is already in `vendor/sl-hwgat`.
- Speech or text to an ISL animation has a demo page. The output is experimental and it is an avatar.
- A video dictionary of those 2,002 words is on their homepage. Copying the files is not granted.
- Sentence translation is still a weak demo. Do not put it in the capstone.

Confidence that every stage of **this** capstone has a real example: about **85**. The missing 15 is that the demos were not driven with a test sign from this machine, and the dictionary videos were not played one by one. Confidence that a student can assemble the counter from these pieces, after the dataset request: about **80**. It was 75 before this lab's demos were opened.

## Weeks

**Week 1. Ask, and pick the forty words.**

Send the letter in `ask.md` to the FDMSE form first. Ask for research use of FDMSE-ISL and permission to show dictionary clips in a private exam demo. While waiting, read `vendor/sl-hwgat` and list forty counter phrases. Check which of them are already in the 2,002-word search box on [cs.rkmvu.ac.in/~isl](https://cs.rkmvu.ac.in/~isl). Do not download the dictionary in bulk.

**Week 2. Speech to a clip, with words you are allowed to show.**

Whisper, or the browser speech API, turns speech into text. Match that text to one of the forty glosses. Play a clip you are allowed to play: their clip if they say yes, otherwise a clip you film with one fluent signer. The player pattern is `vendor/speech-to-isl`. Do not ship the Blender puppet and do not ship the RKMVERI avatar as if it were a recording.

**Week 3. One sign to a word.**

MediaPipe landmarks, then a classifier, the same order as their README. If the dataset arrives, train on the forty words that overlap the counter, and hold out one signer the way they did. If it does not arrive, film the forty signs yourself and report that the test signer was not held out, or that you only had one signer. Their 95.67% stays in the related-work slide. Your slide gets your number.

**Week 4. One screen, and the honest limits.**

One page, two boxes. Say, out loud, that it reads one sign at a time and only the forty phrases. Link their demo as the full-vocabulary version. Put the licence and the names on the slide: RKMVERI, INCLUDE, whoever filmed your clips.

## Do not do

- Do not train a sentence model. iSign already shows how that demo looks.
- Do not scrape YouTube or the dictionary.
- Do not quote 95%, 98%, or 99% from someone else's card.
- Do not call the avatar Indian Sign Language produced by a person.
