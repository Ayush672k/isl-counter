# What was actually tested

Date: 2026-12-13. Three clips were downloaded to check format. Two generation calls and one recognition call were sent. The 2,002 videos were not copied.

## Dictionary clips

`https://cs.rkmvu.ac.in/~isl/assets/words.json` is public. 2,002 entries, each `{id, title, file}`. The player loads `assets/videos/<file>`.

Eight files answered HTTP 200, `video/mp4`, about 180–265 KB. Three were opened:

| Clip | Length | Picture |
|---|---|---|
| Hello.mp4 | 3.0 s, 702×864, h264, 30 fps, 90 frames | A person in black, green screen, RKMVERI logo, right hand at the forehead |
| No.mp4 | 3.0 s, same frame | Same person, green screen, one hand forward |
| College.mp4 | 3.0 s, same frame | Same person, green screen, hands at the chest |

These are real isolated signs, not an avatar and not a blank file. The site footer says all rights reserved. A link to their page is fine. Copying the folder into the app is the thing the email is for.

## Words a college counter needs

Exact title in the 2,002: Hello, Thank You, Please, Yes, No, Wait, Sorry, Welcome, Name, Roll, Number, Office, Where, What, How Much, Today, Tomorrow, Time, Date, Money, Pay, Student, Teacher, College, School, Result, Card, Document, Sign, Mobile, Come, Go, Water, Toilet, Bathroom, Morning, Afternoon, Good, Bad, Rupee, Late, Early, Open, Close.

Present under another title: Help [VEB], Sit [VEB]/Chair, Exam Question, Photograph, Photocopy, Telephone.

Not in the list: fee, receipt, form, admission, queue, cash. "Form" only hits Uniform and Platform. "Fee" only hits Feet, Coffee, Feed.

## Generation demo

`POST https://cs.rkmvu.ac.in/~isl/islp/generate` with `{"text": "..."}`. No login. The page's "Usage 0/10" means zero calls used out of ten, not zero remaining.

| Text sent | Glosses returned | Frames |
|---|---|---|
| thank you | Thank You | 90 |
| where is the college office | Office, College, Where | 203 |

It drops "is" and "the" and reorders the rest. That is the counter, not a sentence translator. The body is bone rotations for their avatar. The avatar was not rendered here, so this test does not say a deaf person can read the animation. The gloss list is the part that is good enough.

After these two calls the counter read `2/10`.

## Recognition demo

`POST https://cs.rkmvu.ac.in/~isl/islr/recognise` with their own `Hello.mp4`, `top_k=5`, `rec_duration=3`.

Result: `Hello`, `Chandigarh`, `Salute`, `Learn [VEB]`, `Roof`. Top-1 is the right word. The clip is their own studio clip, so this is not a test on a new signer. The endpoint works, and the near-misses are plausible.

That call read `1/10` on the recognition counter.

## Can it be used

- Showing their two pages in the exam: yes, today, no email.
- Playing their clip inside your own app: the file is good enough, the licence is not. Ask before copying.
- The six missing counter words: not in the dictionary. Those are the only words worth asking them to film, or filming yourself.
- Do not send more calls at these two URLs. Ten a day is the cap, and three are already used.
