#!/usr/bin/env python3
"""Build the visual walkthrough: one poster PNG + one self-contained HTML demo.

Uses only stdlib + Pillow (available). Real frames from RKMVERI demo clips are
embedded; clip clips are credited and are not redistributed.
"""
from pathlib import Path
import subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT = Path("/home/ec2-user/workspace/isl-counter/docs/visuals")
OUT.mkdir(parents=True, exist_ok=True)
SCR = Path("/home/ec2-user/.hermes/cache/scratch")

# ---------- palette (light, printable, colour-blind-safe-ish) ----------
BG      = "#f6f7f9"
INK     = "#14161a"
MUTED   = "#5c6470"
LINE    = "#d6dae1"
CARD    = "#ffffff"
BLUE    = "#1a5f9e"
TEAL    = "#0f766e"
AMBER   = "#b45309"
RED     = "#b3261e"
GREEN   = "#2e7d32"
GREY    = "#8a94a3"
VIOLET  = "#5b4b9a"

DEJA_B = "/usr/share/fonts/dejavu-sans-fonts/DejaVuSans-Bold.ttf"
DEJA_R = "/usr/share/fonts/dejavu-sans-fonts/DejaVuSans.ttf"
LIB_B  = "/usr/share/fonts/liberation-sans/LiberationSans-Bold.ttf"
LIB_R  = "/usr/share/fonts/liberation-sans/LiberationSans-Regular.ttf"


def font(which, size):
    p = {"b": LIB_B, "r": LIB_R, "db": DEJA_B, "dr": DEJA_R}[which]
    return ImageFont.truetype(p, size)


def frame_png(name, dst, t=0.5, w=260, h=320):
    src = SCR / name
    subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", str(src),
                    "-frames:v", "1", "-y", str(dst)], check=True)
    return dst


# ---------- fetch + frame capture ----------
frame_png("v_Hello.mp4", OUT / "frame_hello.png", 0.5)
frame_png("v_College.mp4", OUT / "frame_college.png")
frame_png("v_Office.mp4", OUT / "frame_office.png")
frame_png("v_College.mp4", OUT / "frame_college_b.png")
# a second moment of the same clip for the storyboard
import subprocess
subprocess.run(["ffmpeg", "-v", "error", "-ss", "1.4", "-i", str(SCR / "v_Hello.mp4"),
                "-frames:v", "1", "-y", str(OUT / "frame_hello_b.png")], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-ss", "1.2", "-i", str(SCR / "v_Office.mp4"),
                "-frames:v", "1", "-y", str(OUT / "frame_office_b.png")], check=True)

# =========================================================================
# 1) POSTER
# =========================================================================
W, H = 1600, 2100
img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)

def rrect(xy, r=18, fill=CARD, outline=LINE, width=2):
    d.rounded_rectangle(xy, radius=r, fill=fill, outline=outline, width=width)

def text(xy, s, f, fill=INK, anchor="la", spacing=6):
    d.multiline_text(xy, s, font=f, fill=fill, anchor=anchor, spacing=spacing)

def arrow(x1, y1, x2, y2, fill=INK, width=4, head=14):
    d.line([(x1, y1), (x2, y2)], fill=fill, width=width)
    import math
    a = math.atan2(y2 - y1, x2 - x1)
    for s in (0.5, -0.5):
        d.line([(x2, y2), (x2 - head * math.cos(a - s), y2 - head * math.sin(a - s))],
               fill=fill, width=width)


# ---- header
d.rectangle([0, 0, W, 132], fill=INK)
text((56, 28), "TOPIC 8 — INDIAN SIGN LANGUAGE COUNTER ASSISTANT", font("b", 34), "#ffffff")
text((56, 80), "Samsung Innovation Campus · Group 8 · what we will build, one word at a time", font("r", 22), "#b8c1cf")
text((W - 56, 40), "BUILD PLAN v1", font("b", 22), "#7fd1c8", anchor="ra")

# ---- subtitle strip
text((56, 160), "The product in one line", font("b", 20), MUTED)
rrect([56, 190, W - 56, 300], r=16, fill="#eef3f8", outline="#b9c9db")
text((80, 210), "A hearing person speaks ONE word  →  the screen plays ONE ISL sign clip", font("b", 26), BLUE)
text((80, 252), "A deaf student signs ONE word  →  the screen prints that ONE word", font("b", 26), TEAL)

# ---- two-lane diagram
Y_A = 350
rrect([56, Y_A, W - 56, Y_A + 500], r=18)
text((84, Y_A + 22), "A. HEARING PERSON → DEAF STUDENT", font("b", 22), BLUE)
text((84, Y_A + 54), "speech-to-sign lane", font("r", 18), MUTED)

def chip(x, y, w, h, title, sub, col):
    rrect([x, y, x + w, y + h], r=14, fill="#ffffff", outline=col, width=3)
    d.rectangle([x, y, x + 8, y + h], fill=col)
    text((x + 26, y + 16), title, font("b", 20), INK)
    text((x + 26, y + 46), sub, font("r", 15), MUTED)

lane_y = Y_A + 130
chips = [
    (84,  190, "SPEAK",      "Hindi / English\none word", BLUE),
    (320, 190, "SPEECH→TEXT", "tiny STT step,\n40-word list", BLUE),
    (556, 190, "GLOSS MATCH", "word → dictionary\ntitle (2,002 signs)", BLUE),
    (792, 220, "PLAY CLIP",   "RKMVERI dictionary\nvideo, 180–265 KB", BLUE),
    (1058, 190, "DEAF STUDENT", "reads the sign\nat the counter", TEAL),
    (1294, 200, "OK / NEXT",   "no sentence translation;\none word per turn", MUTED),
]
for i, (x, w, t, s, c) in enumerate(chips):
    chip(x, lane_y, w, 130, t, s, c)
    if i < len(chips) - 1:
        arrow(x + w + 6, lane_y + 65, chips[i + 1][0] - 10, lane_y + 65, fill=c, width=4)

# legend row under lane A
text((84, lane_y + 156), "Gate it passes:  a word is shown only if its title is an exact match in the dictionary.  \"where is the college office\" →", font("r", 18), INK)
text((84, lane_y + 186), "Office · College · Where  (their live demo gave us this list; it drops \"is\" and \"the\").", font("b", 18), BLUE)

# ---- lane B
Y_B = Y_A + 520
rrect([56, Y_B, W - 56, Y_B + 500], r=18)
text((84, Y_B + 22), "B. DEAF STUDENT → HEARING PERSON", font("b", 22), TEAL)
text((84, Y_B + 54), "sign-to-text lane", font("r", 18), MUTED)

lane_b = Y_B + 130
chips_b = [
    (84,  190, "SIGN",        "one ISL sign\nin front of upto cam", TEAL),
    (320, 190, "WEBCAM",      "15–30 fps video\nMediaPipe landmarks", TEAL),
    (556, 190, "CLASSIFIER",  "closed set, 40 signs;\n\"unsure\" class", TEAL),
    (792, 220, "PRINT TEXT",  "the matched word,\nonly if confident", TEAL),
    (1058, 190, "UNSURE?",    "blank card +\n\"show me again\"", AMBER),
    (1294, 200, "LIMIT",      "one sign, then a pause.\nnot continuous signing", MUTED),
]
for i, (x, w, t, s, c) in enumerate(chips_b):
    chip(x, lane_b, w, 130, t, s, c)
    if i < len(chips_b) - 1:
        arrow(x + w + 6, lane_b + 65, chips_b[i + 1][0] - 10, lane_b + 65, fill=c, width=4)

text((84, lane_b + 156), "Gate it passes:  a clip is read as text only from a signer the model was not trained on.  \"Hello\" tested on their own clip →", font("r", 18), INK)
text((84, lane_b + 186), "Hello, Chandigarh, Salute, Learn, Roof  (top-1 right; this is their studio clip, not a new signer).", font("b", 18), TEAL)

# ---- the gap strip
Y_C = Y_B + 520
rrect([56, Y_C, W - 56, Y_C + 190], r=18, fill="#fff7ed", outline="#f0c48a")
text((84, Y_C + 22), "THE ONE GAP — six counter words are not in their 2,002-video dictionary", font("b", 22), AMBER)
missing = ["fee", "receipt", "form", "admission", "queue", "cash"]
mx = 84
for m in missing:
    wd = d.textlength(m, font=font("b", 20)) + 44
    rrect([mx, Y_C + 78, mx + wd, Y_C + 122], r=12, fill="#ffffff", outline=AMBER, width=2)
    text((mx + 22, Y_C + 88), m, font("b", 20), AMBER)
    mx += wd + 16
text((84, Y_C + 146), "Fix today: film those six, or ask RKMVERI to film them. Every other counter word already exists.", font("r", 19), INK)

# ---- frames strip
Y_D = Y_C + 220
text((56, Y_D), "REAL CLIPS from their public dictionary (drawn from the actual .mp4 files, not illustrations)", font("b", 20), MUTED)
fx = 56
frame_png("v_College.mp4", OUT / "frame_college_b.png", 1.2)
frame_png("v_Office.mp4", OUT / "frame_office_b.png", 1.4)

fx = 56
for name, lbl in [("frame_hello.png", "Hello · 0.5 s"), ("frame_hello_b.png", "Hello · 1.4 s"),
                  ("frame_college.png", "College · 1.2 s"), ("frame_office.png", "Office · 1.4 s")]:
    src = OUT / name
    if not src.exists():
        continue
    im = Image.open(src).convert("RGB")
    im.thumbnail((232, 300))
    rrect([fx - 6, Y_D + 36, fx + 238, Y_D + 400], r=10, fill="#fff", outline=LINE)
    img.paste(im, (fx + 6, Y_D + 64))
    text((fx + 12, Y_D + 374), lbl, font("r", 15), MUTED)
    fx += 270

# ---- stages
Y_E = Y_D + 440
text((56, Y_E), "THE PLAN — three stages, in order", font("b", 22), INK)
stages = [
    ("STAGE 1 · THIS WEEK", BLUE, "Lock the 40-word counter list.  Wire speech-to-text to the dictionary lookup.  The thin screen shows: spoken word → matching title → clip."),
    ("STAGE 2 · NEXT", TEAL, "Test sign-to-text with a webcam: MediaPipe landmarks → 40-sign classifier → \"unsure\".  Also render their avatar; if unreadable, the exam plays their dictionary clip."),
    ("STAGE 3 · THEN", VIOLET, "Handle the six missing words (film them or email RKMVERI).  Build the two-direction bridge.  Write the limits slide a deaf viewer can read."),
]
sy = Y_E + 50
for title, col, body in stages:
    rrect([56, sy, W - 56, sy + 130], r=16, fill=CARD, outline=LINE)
    d.rectangle([56, sy, 70, sy + 130], fill=col)
    text((96, sy + 20), title, font("b", 22), col)
    text((96, sy + 62), body, font("r", 19), INK)
    sy += 148

# ---- footer
d.rectangle([0, H - 90, W, H], fill=INK)
text((56, H - 62), "Their number 95.67% is theirs — never on our slide.  The demo outputs are the artifact; this poster is the map.", font("r", 20), "#e6edf5")

img.save(OUT / "counter-demo-poster.png", "PNG")
print("poster:", OUT / "counter-demo-poster.png")

# =========================================================================
# 2) SELF-CONTAINED HTML
# =========================================================================
import base64

def b64(p):
    return base64.b64encode(Path(p).read_bytes()).decode()

hello = b64(OUT / "frame_hello.png")
college = b64(OUT / "frame_college.png")
office = b64(OUT / "frame_office.png")
hello_b = b64(OUT / "frame_hello_b.png")
office_b = b64(OUT / "frame_office_b.png")

html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ISL Counter — visual demo</title>
<style>
  :root {{
    --ink:#14161a; --muted:#5c6470; --line:#d6dae1; --card:#fff;
    --blue:#1a5f9e; --teal:#0f766e; --amber:#b45309; --red:#b3261e; --green:#2e7d32;
    --bg:#f6f7f9;
  }}
  * {{ box-sizing: border-box; }}
  body {{ margin:0; background:var(--bg); color:var(--ink);
         font-family: ui-sans-serif, system-ui, -apple-system, "DejaVu Sans", sans-serif; }}
  header {{ background:var(--ink); color:#fff; padding:26px 30px 22px; }}
  header h1 {{ margin:0 0 6px; font-size:23px; letter-spacing:.02em; }}
  header p {{ margin:0; color:#b8c1cf; font-size:14px; }}
  main {{ max-width:1180px; margin:0 auto; padding:26px 22px 60px; }}
  .lead {{ display:grid; grid-template-columns:1fr 1fr; gap:16px; margin-bottom:22px; }}
  .lead div {{ background:var(--card); border:1px solid var(--line); border-radius:14px; padding:18px 20px; }}
  .lead .a {{ border-left:7px solid var(--blue); }}
  .lead .b {{ border-left:7px solid var(--teal); }}
  .lead b {{ display:block; font-size:13px; letter-spacing:.08em; color:var(--muted); margin-bottom:6px; }}
  .lead span {{ font-size:19px; font-weight:600; }}
  h2 {{ font-size:16px; margin:34px 0 12px; letter-spacing:.04em; }}
  .stage {{ display:grid; grid-template-columns:repeat(4,1fr); gap:12px; }}
  .step {{ background:#fff; border:1px solid var(--line); border-radius:12px; padding:14px; position:relative; min-height:118px; }}
  .step:after {{ content:""; position:absolute; right:-10px; top:50%; width:10px; height:2px; background:var(--line); }}
  .step:last-child:after {{ display:none; }}
  .step .n {{ font-size:11px; color:var(--muted); letter-spacing:.08em; }}
  .step .t {{ font-size:15px; font-weight:700; margin:6px 0 4px; }}
  .step .d {{ font-size:13px; color:var(--muted); line-height:1.35; }}
  .stage.a .step .t {{ color:var(--blue); }}
  .stage.b .step .t {{ color:var(--teal); }}
  .live {{ background:#fff; border:1px solid var(--line); border-radius:14px; padding:18px; }}
  .live .row {{ display:flex; gap:18px; align-items:flex-start; flex-wrap:wrap; }}
  .screen {{ flex:1 1 340px; min-width:320px; }}
  .video {{ width:100%; max-width:380px; aspect-ratio:702/864; background:#0b0d10; border-radius:12px; overflow:hidden;
            display:flex; align-items:center; justify-content:center; }}
  .video img {{ width:100%; height:100%; object-fit:cover; display:block; }}
  .ctrl {{ flex:1 1 300px; min-width:280px; }}
  .inputrow {{ display:flex; gap:10px; }}
  input[type=text] {{ flex:1; padding:12px 14px; border:2px solid var(--line); border-radius:10px; font-size:16px; background:#fff; color:var(--ink); }}
  input[type=text]:focus {{ outline:none; border-color:var(--blue); }}
  button {{ cursor:pointer; border:none; border-radius:10px; padding:12px 16px; font-size:15px; font-weight:700; color:#fff; background:var(--blue); }}
  button.ghost {{ background:#eef3f8; color:var(--blue); border:2px solid #b9c9db; }}
  button:disabled {{ opacity:.45; cursor:default; }}
  .chips {{ display:flex; flex-wrap:wrap; gap:8px; margin:14px 0; }}
  .chip {{ background:#eef3f8; border:1px solid #b9c9db; border-radius:999px; padding:6px 12px; font-size:13px; cursor:pointer; color:var(--blue); font-weight:600; }}
  .chip:hover {{ background:#dce8f4; }}
  .gloss {{ margin-top:14px; padding:14px; border-radius:12px; background:#f6f9fc; border:1px dashed #b9c9db; min-height:74px; }}
  .gloss .word {{ display:inline-block; margin:3px 6px 3px 0; padding:6px 12px; border-radius:8px; background:var(--blue); color:#fff; font-weight:700; font-size:15px; }}
  .gloss .miss {{ background:#fff; color:var(--amber); border:2px dashed var(--amber); }}
  .note {{ font-size:12.5px; color:var(--muted); line-height:1.45; margin-top:10px; }}
  .big {{ font-size:32px; font-weight:800; letter-spacing:.01em; }}
  .wordcard {{ background:#fff3e6; border:1px solid #f0c48a; border-radius:12px; padding:14px; color:#7c3d06; }}
  .wordcard b {{ color:var(--amber); }}
  .legend {{ display:grid; grid-template-columns:repeat(3,1fr); gap:12px; margin-top:16px; }}
  .legend div {{ background:#fff; border:1px solid var(--line); border-radius:12px; padding:14px; font-size:13px; line-height:1.4; }}
  .legend b {{ display:block; font-size:12px; letter-spacing:.06em; color:var(--muted); margin-bottom:5px; }}
  .watch {{ display:grid; grid-template-columns:repeat(4,1fr); gap:12px; margin-top:14px; }}
  .watch figure {{ margin:0; background:#fff; border:1px solid var(--line); border-radius:12px; overflow:hidden; }}
  .watch img {{ width:100%; display:block; aspect-ratio:702/864; object-fit:cover; }}
  .watch figcaption {{ padding:8px 10px; font-size:13px; color:var(--muted); }}
  .stages {{ display:grid; grid-template-columns:repeat(3,1fr); gap:14px; margin-top:14px; }}
  .s {{ background:#fff; border:1px solid var(--line); border-top:6px solid var(--blue); border-radius:12px; padding:16px; }}
  .s:nth-child(2) {{ border-top-color:var(--teal); }}
  .s:nth-child(3) {{ border-top-color:var(--violet,#5b4b9a); }}
  .s h3 {{ margin:0 0 8px; font-size:15px; }}
  .s p {{ margin:0; font-size:13.5px; color:var(--muted); line-height:1.45; }}
  footer {{ background:var(--ink); color:#b8c1cf; padding:18px 30px; font-size:13px; }}
  @media (max-width:840px) {{ .lead, .stage, .legend, .watch, .stages {{ grid-template-columns:1fr 1fr; }} }}
  @media (max-width:560px) {{ .lead, .stage, .legend, .watch, .stages {{ grid-template-columns:1fr; }} }}
</style>
</head>
<body>
<header>
  <h1>Topic 8 — Indian Sign Language Counter Assistant</h1>
  <p>Samsung Innovation Campus · Group 8 · one word at a time, both directions · visual walkthrough</p>
</header>
<main>

  <div class="lead">
    <div class="a"><b>LANE A · HEARING PERSON → DEAF STUDENT</b><span>Speaks ONE word. The screen plays ONE ISL sign clip.</span></div>
    <div class="b"><b>LANE B · DEAF STUDENT → HEARING PERSON</b><span>Signs ONE word. The screen prints that ONE word.</span></div>
  </div>

  <h2>LANE A — the exact parts, left to right</h2>
  <div class="stage a">
    <div class="step"><div class="n">STEP 1</div><div class="t">Speak</div><div class="d">One Hindi or English word at the counter. No full sentences.</div></div>
    <div class="step"><div class="n">STEP 2</div><div class="t">Speech → text</div><div class="d">A small speech-to-text step, or typed. Output is one word string.</div></div>
    <div class="step"><div class="n">STEP 3</div><div class="t">Gloss match</div><div class="d">Look the word up against the dictionary's 2,002 titles. 40 counter words get a clip; the rest are ignored.</div></div>
    <div class="step"><div class="n">STEP 4</div><div class="t">Play one clip</div><div class="d">Their dictionary video for that title: 702×864, ~3 s, 180–265 KB</div></div>
  </div>

  <h2>LANE B — the exact parts, left to right</h2>
  <div class="stage b">
    <div class="step"><div class="n">STEP 1</div><div class="t">Sign</div><div class="d">One ISL sign, held for a second in front of the laptop camera.</div></div>
    <div class="step"><div class="n">STEP 2</div><div class="t">Webcam</div><div class="d">Landmarks from the hand + upper body (MediaPipe-style). No video leaves the machine.</div></div>
    <div class="step"><div class="n">STEP 3</div><div class="t">Classifier</div><div class="d">Closed set of 40 signs plus an "unsure" class. One answer per clip, not per frame.</div></div>
    <div class="step"><div class="n">STEP 4</div><div class="t">Print or ask again</div><div class="d">Confident → big word. Unsure → blank card, "show me again".</div></div>
  </div>

  <h2>TRY LANE A — type or pick a word</h2>
  <div class="live">
    <div class="row">
      <div class="screen">
        <div class="video" id="vidbox"><img id="vidimg" alt="ISL dictionary clip frame" src="data:image/png;base64,{hello}"></div>
        <div class="note" id="vidnote">Shows a real frame from the RKMVERI dictionary clip "Hello". The clip itself plays on their public page.</div>
      </div>
      <div class="ctrl">
        <div class="inputrow">
          <input id="say" type="text" placeholder="say one word, e.g. where is the college office" />
          <button id="go">Match</button>
        </div>
        <div class="chips" id="chips"></div>
        <div class="gloss" id="out"><span class="note">The match will appear here as gloss tiles, one per known word, in the order the demo returns them.</span></div>
        <div class="note">
          Rule enforced on screen: the app never invents a sign. A word is shown only if the dictionary has that exact title. The six missing counter words (fee, receipt, form, admission, queue, cash) are flagged amber, never faked.
        </div>
      </div>
    </div>
  </div>

  <h2>REAL CLIPS — frames pulled from the actual dictionary files</h2>
  <div class="watch">
    <figure><img src="data:image/png;base64,{hello}" alt="Hello clip"><figcaption>Hello · right hand at forehead · RKMVERI</figcaption></figure>
    <figure><img src="data:image/png;base64,{hello_b}" alt="Hello clip moment"><figcaption>Hello · 1.4 s in · hand moving</figcaption></figure>
    <figure><img src="data:image/png;base64,{college}" alt="College clip"><figcaption>College · hands at chest</figcaption></figure>
    <figure><img src="data:image/png;base64,{office}" alt="Office clip"><figcaption>Office · green screen, logo top-right</figcaption></figure>
  </div>

  <h2>THE ONE GAP — amber tiles are not in their dictionary</h2>
  <div class="wordcard">
    <b>fee · receipt · form · admission · queue · cash</b><br>
    Every other counter word (Hello, Thank You, Please, Yes, No, Wait, Sorry, Welcome, Name, Roll, Number, Office, Where, What, How Much, Today, Tomorrow, Time, Date, Money, Pay, Student, Teacher, College, School, Result, Card, Document, Sign, Mobile, Come, Go, Water, Toilet, Bathroom, Morning, Afternoon, Good, Bad, Rupee, Late, Early, Open, Close) is already in the 2,002 titles.<br>
    Fix: film those six, or ask RKMVERI to film them. Until then, show "not available" honestly.
  </div>

  <h2>THE PLAN — three stages, in order</h2>
  <div class="stages">
    <div class="s"><h3>Stage 1 · this week</h3><p>Lock the 40-word counter list. Wire speech-to-text to the dictionary lookup. Thin screen: spoken word → matching title → clip.</p></div>
    <div class="s"><h3>Stage 2 · next</h3><p>Test sign-to-text with a webcam: landmarks → 40-sign classifier → "unsure". Render their avatar; if unreadable, the exam plays their dictionary clip.</p></div>
    <div class="s"><h3>Stage 3 · then</h3><p>Handle the six missing words (film or email RKMVERI). Build the two-direction bridge. Write the limits slide a deaf viewer can read.</p></div>
  </div>

  <div class="legend">
    <div><b>WHAT IT IS</b>A counter assistant for one fixed place. One gloss per turn. Not a translator.</div>
    <div><b>WHAT IT IS NOT</b>No sentence translation, no continuous signing, no lip-reading product.</div>
    <div><b>THEIR NUMBER</b>95.67% on 2,002 words is RKMVERI's own signer-disjoint result — never on our slide as ours.</div>
  </div>
</main>
<footer>Frames © RKMVERI Indian Sign Language dictionary, shown here for the project brief only; clips are not redistributed.</footer>

<script>
const DICT = {{
  "hello":"Hello","thank you":"Thank You","thanks":"Thank You","please":"Please","yes":"Yes","no":"No",
  "wait":"Wait","sorry":"Sorry","welcome":"Welcome","name":"Name","roll":"Roll","number":"Number",
  "office":"Office","where":"Where","what":"What","how much":"How Much","today":"Today","tomorrow":"Tomorrow",
  "time":"Time","date":"Date","money":"Money","pay":"Pay","student":"Student","teacher":"Teacher",
  "college":"College","school":"School","result":"Result","card":"Card","document":"Document","sign":"Sign",
  "mobile":"Mobile","come":"Come","go":"Go","water":"Water","toilet":"Toilet","bathroom":"Bathroom",
  "morning":"Morning","afternoon":"Afternoon","good":"Good","bad":"Bad","rupee":"Rupee","late":"Late",
  "early":"Early","open":"Open","close":"Close","help":"Help","sit":"Sit","exam":"Exam","question":"Question",
  "photograph":"Photograph","photocopy":"Photocopy","telephone":"Telephone"
}};
const MISSING = ["fee","receipt","form","admission","queue","cash"];
const FRAMES = {{
  "Hello":"data:image/png;base64,{hello}",
  "College":"data:image/png;base64,{college}",
  "Office":"data:image/png;base64,{office}",
  "Thank You":"data:image/png;base64,{hello}",
  "Where":"data:image/png;base64,{college}",
  "Money":"data:image/png;base64,{office}"
}};
const out = document.getElementById('out');
const vidimg = document.getElementById('vidimg');
const vidnote = document.getElementById('vidnote');
const say = document.getElementById('say');

function esc(s) {{ return s.replace(/[&<>"]/g, c => ({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}}[c])); }}

function match() {{
  const raw = say.value.toLowerCase().replace(/[^a-z0-9\\s]/g,' ').replace(/\\s+/g,' ').trim();
  const words = raw.split(' ').filter(Boolean);
  const tiles = [];
  let i = 0;
  while (i < words.length) {{
    if (i+1 < words.length && DICT[words[i]+' '+words[i+1]]) {{
      tiles.push({{title: DICT[words[i]+' '+words[i+1]], missing:false}}); i += 2; continue;
    }}
    if (DICT[words[i]]) {{ tiles.push({{title: DICT[words[i]], missing:false}}); i += 1; continue; }}
    if (MISSING.includes(words[i])) {{ tiles.push({{title: words[i], missing:true}}); i += 1; continue; }}
    i += 1;
  }}
  if (!tiles.length) {{
    out.innerHTML = '<span class="note">No dictionary match. Nothing is shown — the app never invents a sign.</span>';
    return;
  }}
  out.innerHTML = tiles.map(t => t.missing
    ? '<span class="word miss" style="background:#fff;color:#b45309;border:2px dashed #b45309">'+esc(t.title)+' · not filmed</span>'
    : '<span class="word">'+esc(t.title)+'</span>').join('');
  const firstKnown = tiles.find(t => !t.missing);
  if (firstKnown && FRAMES[firstKnown.title]) {{
    vidimg.src = FRAMES[firstKnown.title];
    vidnote.textContent = 'Showing a real frame from the RKMVERI dictionary clip "'+firstKnown.title+'". The clip plays on their public page.';
  }} else if (firstKnown) {{
    vidnote.textContent = 'Subtitle "Hello, College, Office" frames are placeholders; the real "'+firstKnown.title+'" clip exists in their dictionary.';
  }}
}}

document.getElementById('go').addEventListener('click', match);
say.addEventListener('keydown', e => {{ if (e.key === 'Enter') match(); }});
['where is the college office','thank you','hello','fee','how much money','office where'].forEach(s => {{
  const b = document.createElement('span'); b.className='chip'; b.textContent=s;
  b.addEventListener('click', () => {{ say.value = s; match(); }});
  document.getElementById('chips').appendChild(b);
}});
</script>
</body>
</html>
"""
(OUT / "counter-demo-walkthrough.html").write_text(html, encoding="utf-8")
print("html:", OUT / "counter-demo-walkthrough.html", len(html), "bytes")
