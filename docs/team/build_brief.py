#!/usr/bin/env python3
"""Team brief for capstone topic 8. Facts only from the isl-counter notes."""

from reportlab.lib.colors import Color, white
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, KeepTogether, Flowable, ListFlowable, ListItem,
)

pdfmetrics.registerFont(TTFont("Lib", "/usr/share/fonts/LiberationSans-Regular.ttf"))
pdfmetrics.registerFont(TTFont("LibBd", "/usr/share/fonts/LiberationSans-Bold.ttf"))

INK = Color(0.12, 0.16, 0.20)
MUTED = Color(0.36, 0.42, 0.46)
TEAL = Color(0.06, 0.43, 0.42)
BLUE = Color(0.12, 0.31, 0.47)
GREEN = Color(0.18, 0.49, 0.31)
AMBER = Color(0.72, 0.45, 0.08)
RED = Color(0.55, 0.23, 0.23)
PAPER = Color(0.97, 0.96, 0.93)
CARD = Color(0.93, 0.95, 0.94)
LINE = Color(0.82, 0.80, 0.75)
CREAM = Color(0.98, 0.95, 0.88)

PAGE_W, PAGE_H = A4
LEFT = 16 * mm
RIGHT = 16 * mm
CONTENT_W = PAGE_W - LEFT - RIGHT


def S(name, **kw):
    base = dict(fontName="Lib", fontSize=10.5, leading=14, textColor=INK, alignment=TA_LEFT)
    base.update(kw)
    return ParagraphStyle(name, **base)


STY = {
    "h1": S("h1", fontName="LibBd", fontSize=18, leading=22, textColor=TEAL, spaceAfter=2),
    "h2": S("h2", fontName="LibBd", fontSize=13, leading=17, textColor=BLUE, spaceBefore=8, spaceAfter=4),
    "h3": S("h3", fontName="LibBd", fontSize=11, leading=14, textColor=INK, spaceBefore=6, spaceAfter=2),
    "body": S("body", spaceAfter=6),
    "small": S("small", fontSize=9, leading=12, textColor=MUTED, spaceAfter=4),
    "quote": S("quote", fontSize=10, leading=13.5, textColor=INK, leftIndent=6, spaceAfter=6),
    "card": S("card", fontSize=9.5, leading=12.5),
    "cardb": S("cardb", fontName="LibBd", fontSize=9.5, leading=12.5),
    "white": S("white", fontName="LibBd", fontSize=9, leading=11.5, textColor=white),
    "whites": S("whites", fontSize=8.5, leading=11, textColor=white),
    "step": S("step", fontName="LibBd", fontSize=8, leading=10, textColor=white),
    "th": S("th", fontName="LibBd", fontSize=9, leading=12, textColor=white),
    "td": S("td", fontSize=9, leading=12),
    "tdb": S("tdb", fontName="LibBd", fontSize=9, leading=12),
}


def P(text, style="body"):
    return Paragraph(text, STY[style])


def header_footer(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(TEAL)
    canvas.rect(0, PAGE_H - 12 * mm, PAGE_W, 12 * mm, fill=1, stroke=0)
    canvas.setFillColor(white)
    canvas.setFont("Lib", 8.5)
    canvas.drawString(LEFT, PAGE_H - 7.5 * mm, "Topic 8  ·  Sign language counter  ·  team brief")
    canvas.setFont("Lib", 8)
    canvas.drawRightString(PAGE_W - RIGHT, PAGE_H - 7.5 * mm, "Private SIC demo  ·  not a product")
    canvas.setFillColor(LINE)
    canvas.rect(0, 0, PAGE_W, 10 * mm, fill=1, stroke=0)
    canvas.setFillColor(MUTED)
    canvas.setFont("Lib", 8)
    canvas.drawString(LEFT, 4 * mm, "NSUT  ·  Samsung Innovation Campus  ·  one gloss at a time")
    canvas.drawRightString(PAGE_W - RIGHT, 4 * mm, f"{doc.page}")
    canvas.restoreState()


class ArrowRow(Flowable):
    """Four boxes and three arrows. Each box is (title, line)."""

    def __init__(self, boxes, fill, width):
        super().__init__()
        self.boxes = boxes
        self.fill = fill
        self.box_h = 52
        self.gap = 14
        self.width = width
        self.height = self.box_h

    def draw(self):
        n = len(self.boxes)
        box_w = (self.width - self.gap * (n - 1)) / n
        c = self.canv
        for i, (title, line) in enumerate(self.boxes):
            x = i * (box_w + self.gap)
            c.setFillColor(self.fill)
            c.roundRect(x, 0, box_w, self.box_h, 5, fill=1, stroke=0)
            c.setFillColor(white)
            c.setFont("LibBd", 8)
            c.drawString(x + 6, 34, title)
            c.setFont("Lib", 7.5)
            # wrap the second line manually at box width
            words = line.split()
            rows, cur = [], ""
            for w in words:
                trial = (cur + " " + w).strip()
                if c.stringWidth(trial, "Lib", 7.5) <= box_w - 12:
                    cur = trial
                else:
                    rows.append(cur)
                    cur = w
            if cur:
                rows.append(cur)
            y = 20
            for r in rows[:2]:
                c.drawString(x + 6, y, r)
                y -= 10
            if i < n - 1:
                ax = x + box_w + 2
                c.setFillColor(self.fill)
                c.setStrokeColor(self.fill)
                mid = self.box_h / 2
                c.setLineWidth(1.4)
                c.line(ax, mid, ax + self.gap - 6, mid)
                path = c.beginPath()
                path.moveTo(ax + self.gap - 6, mid + 3.5)
                path.lineTo(ax + self.gap - 2, mid)
                path.lineTo(ax + self.gap - 6, mid - 3.5)
                c.drawPath(path, fill=1, stroke=0)


class VPlan(Flowable):
    """Vertical plan: four labelled steps."""

    def __init__(self, steps, width):
        super().__init__()
        self.steps = steps  # (tag, title, body)
        self.row_h = 58
        self.width = width
        self.height = self.row_h * len(steps)

    def draw(self):
        c = self.canv
        colors = [TEAL, BLUE, GREEN, AMBER]
        rail_x = 18
        c.setStrokeColor(LINE)
        c.setLineWidth(2)
        c.line(rail_x, 10, rail_x, self.height - 10)
        for i, (tag, title, body) in enumerate(self.steps):
            y = self.height - (i + 1) * self.row_h
            col = colors[i % len(colors)]
            c.setFillColor(col)
            c.circle(rail_x, y + 36, 7, fill=1, stroke=0)
            c.setFillColor(white)
            c.setFont("LibBd", 8)
            c.drawCentredString(rail_x, y + 33, str(i + 1))
            c.setFillColor(col)
            c.roundRect(36, y + 28, 52, 16, 3, fill=1, stroke=0)
            c.setFillColor(white)
            c.setFont("LibBd", 8)
            c.drawCentredString(62, y + 32, tag)
            c.setFillColor(INK)
            c.setFont("LibBd", 10)
            c.drawString(96, y + 32, title)
            c.setFillColor(MUTED)
            c.setFont("Lib", 8.5)
            # wrap body
            max_w = self.width - 100
            words = body.split()
            rows, cur = [], ""
            for w in words:
                trial = (cur + " " + w).strip()
                if c.stringWidth(trial, "Lib", 8.5) <= max_w:
                    cur = trial
                else:
                    rows.append(cur)
                    cur = w
            if cur:
                rows.append(cur)
            yy = y + 16
            for r in rows[:2]:
                c.drawString(96, yy, r)
                yy -= 11


def card_table(pairs, fills):
    """Two-column cards. pairs is list of (heading, body)."""
    cells = []
    for (h, b), fill in zip(pairs, fills):
        inner = [
            Paragraph(h, STY["white"]),
            Spacer(1, 3),
            Paragraph(b, STY["whites"]),
        ]
        # nested table so the colour fills the cell
        blob = Table([[inner]], colWidths=[CONTENT_W / 2 - 8])
        blob.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), fill),
            ("LEFTPADDING", (0, 0), (-1, -1), 8),
            ("RIGHTPADDING", (0, 0), (-1, -1), 8),
            ("TOPPADDING", (0, 0), (-1, -1), 8),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ]))
        cells.append(blob)
    t = Table([cells], colWidths=[CONTENT_W / 2 - 4, CONTENT_W / 2 - 4])
    t.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 2),
        ("RIGHTPADDING", (0, 0), (-1, -1), 2),
        ("BACKGROUND", (0, 0), (-1, -1), white),
    ]))
    return t


def grid(headers, rows, col_widths):
    head = [Paragraph(h, STY["th"]) for h in headers]
    data = [head]
    for r in rows:
        data.append([Paragraph(str(c), STY["td"]) for c in r])
    t = Table(data, colWidths=col_widths, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), BLUE),
        ("TEXTCOLOR", (0, 0), (-1, 0), white),
        ("BACKGROUND", (0, 1), (-1, -1), white),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [white, PAPER]),
        ("GRID", (0, 0), (-1, -1), 0.3, LINE),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    return t


def build():
    out = "/home/ec2-user/workspace/isl-counter/docs/team/Topic-8-team-brief.pdf"
    doc = SimpleDocTemplate(
        out, pagesize=A4,
        leftMargin=LEFT, rightMargin=RIGHT,
        topMargin=18 * mm, bottomMargin=16 * mm,
        title="Topic 8 — Sign language counter, team brief",
        author="SIC capstone team",
    )
    story = []

    story.append(P("What we are building", "h1"))
    story.append(P(
        "A college-counter assistant for Indian Sign Language. One word at a time. "
        "A hearing person speaks, and the screen plays one recorded sign. A deaf person "
        "signs once at the camera, and the screen prints that word. It can exchange a name, "
        "a place, or a yes. It cannot hold a conversation.",
        "body",
    ))
    story.append(P("The line on the sheet", "h2"))
    story.append(P(
        "8 &nbsp;|&nbsp; Accessibility &nbsp;|&nbsp; AI Sign Language Communication Assistant "
        "&nbsp;|&nbsp; Hearing-impaired users face communication barriers "
        "&nbsp;|&nbsp; Computer Vision, Deep Learning",
        "quote",
    ))
    story.append(P(
        "The title is broad. The demo has to show a sign. Lip reading is not this project. "
        "A sentence translator is not this project. Open translation in the papers we opened "
        "scores about BLEU-4 3 to 8, which is too weak to put on a slide.",
        "body",
    ))

    story.append(P("The two directions the room will see", "h2"))
    story.append(P("Hearing person to a deaf person. Speech becomes one sign.", "small"))
    story.append(ArrowRow([
        ("1  Speak", "Says one counter word"),
        ("2  Hear", "Speech becomes text"),
        ("3  Match", "Find that word in the list"),
        ("4  Play", "One recorded ISL clip"),
    ], BLUE, CONTENT_W))
    story.append(Spacer(1, 8))
    story.append(P("Deaf person to a hearing person. One sign becomes one word.", "small"))
    story.append(ArrowRow([
        ("1  Sign", "One sign, then a pause"),
        ("2  Camera", "Hands and pose only"),
        ("3  Match", "A known word, or Unsure"),
        ("4  Show", "The word on the screen"),
    ], GREEN, CONTENT_W))
    story.append(Spacer(1, 8))
    story.append(P(
        "A real call already did the first direction. The text “where is the college office” "
        "came back as Office, College, Where. It dropped “is” and “the” and reordered the rest. "
        "That list of words is the product. It is not a translated sentence.",
        "body",
    ))

    story.append(P("The final product", "h2"))
    story.append(P(
        "One screen, used at a college counter. Two buttons.",
        "body",
    ))
    story.append(card_table(
        [
            ("Speak or type",
             "The clerk says “office”, “roll”, “yes”, or “pay”. The screen plays that one sign. "
             "In the exam we open their player. We do not copy their video files into our app until they say yes."),
            ("Show a sign",
             "The student signs one word at the webcam, then pauses. The screen prints the word, "
             "or Unsure. Continuous signing is off. Their own page already says it will not work."),
        ],
        [BLUE, GREEN],
    ))
    story.append(Spacer(1, 8))
    story.append(P(
        "Under the word, the screen says what this is: one gloss, from a fixed list, not a conversation. "
        "If the word is one of the six we do not have, the screen says it is missing. It does not guess.",
        "body",
    ))

    story.append(P("What a counter visit looks like", "h2"))
    story.append(grid(
        ["Person", "Says or signs", "Screen does"],
        [
            ["Deaf student", "Signs Name, then Roll", "Prints Name. Then prints Roll. Two turns."],
            ["Clerk", "Speaks “office”", "Plays the Office clip. One clip."],
            ["Either", "A line of three known words", "A list, like Office, College, Where. Not a sentence."],
            ["Either", "Signs or says “fee”", "Says the word is not in the list yet."],
        ],
        [32 * mm, 48 * mm, CONTENT_W - 80 * mm],
    ))

    story.append(PageBreak())
    story.append(P("What we already have", "h2"))
    story.append(P(
        "Checked on 13 Dec 2026 by opening the pages and sending three calls. "
        "We did not copy their 2,002 videos.",
        "body",
    ))
    story.append(grid(
        ["Piece", "Where it is", "What we saw"],
        [
            ["Sign to a word", "cs.rkmvu.ac.in/~isl/islr",
             "Their own Hello clip came back as Hello. Near misses were Chandigarh, Salute, Learn, Roof. This was their studio clip, not a new person."],
            ["Text to signs", "cs.rkmvu.ac.in/~isl/islp",
             "“thank you” became Thank You. “where is the college office” became Office, College, Where. The body was avatar bone rotations. Nobody watched the figure."],
            ["One video per word", "cs.rkmvu.ac.in/~isl",
             "2,002 titles, public list. Eight files answered. Three opened: Hello, No, College. Each is 3 seconds, a real person on a green screen, not an avatar."],
            ["Training code", "vendor/sl-hwgat",
             "MIT licence. MediaPipe landmarks, then their transformer. The demo itself is the website, not a second app."],
            ["Speech to text", "Whisper, or the browser",
             "Nothing to research. Not wired to our phrases yet. Their generation page already accepts a voice."],
        ],
        [32 * mm, 48 * mm, CONTENT_W - 80 * mm],
    ))
    story.append(Spacer(1, 4))
    story.append(P(
        "Their signer-disjoint accuracy is 95.67% on 2,002 words, and 98.28% after they fine-tune on INCLUDE. "
        "Those are their splits. They do not go on our slide unless we train and test it ourselves.",
        "small",
    ))

    story.append(P("Words a college counter can already use", "h2"))
    story.append(P(
        "These titles are already in their 2,002. Exact match, checked against the public list.",
        "body",
    ))
    words = [
        "Hello", "Thank You", "Please", "Yes", "No", "Wait", "Sorry", "Welcome",
        "Name", "Roll", "Number", "Office", "Where", "What", "How Much", "Today",
        "Tomorrow", "Time", "Date", "Money", "Pay", "Student", "Teacher", "College",
        "School", "Result", "Card", "Document", "Sign", "Mobile", "Come", "Go",
        "Water", "Toilet", "Bathroom", "Morning", "Afternoon", "Good", "Bad",
        "Rupee", "Late", "Early", "Open", "Close",
    ]
    # 4 columns
    cols = 4
    rows_n = (len(words) + cols - 1) // cols
    grid_rows = []
    for r in range(rows_n):
        grid_rows.append([words[r + c * rows_n] if r + c * rows_n < len(words) else "" for c in range(cols)])
    word_data = [[Paragraph(c, STY["td"]) for c in row] for row in grid_rows]
    wt = Table(word_data, colWidths=[CONTENT_W / 4.0] * 4)
    wt.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), PAPER),
        ("GRID", (0, 0), (-1, -1), 0.3, LINE),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
    ]))
    story.append(wt)
    story.append(Spacer(1, 6))
    story.append(P(
        "Also present under another title: Help, Sit or Chair, Exam Question, Photograph, Photocopy, Telephone.",
        "small",
    ))

    story.append(P("The only six words still missing", "h2"))
    story.append(grid(
        ["Word we need", "What the list returned instead"],
        [
            ["fee", "Feet, Coffee, Feed. No Fee."],
            ["receipt", "Not in the 2,002 titles."],
            ["form", "Uniform and Platform. No Form."],
            ["admission", "Not in the 2,002 titles."],
            ["queue", "Not in the 2,002 titles."],
            ["cash", "Not in the 2,002 titles. Money, Pay, and Rupee are in."],
        ],
        [40 * mm, CONTENT_W - 40 * mm],
    ))
    story.append(Spacer(1, 4))
    story.append(P(
        "These six are the only words worth an email or a camera. Do not ask them for the full set of 40,033 videos. "
        "The public pages already cover the rest of the counter.",
        "body",
    ))

    story.append(P("The plan", "h2"))
    story.append(P(
        "We narrow their system to the counter. We do not invent a new translator.",
        "body",
    ))
    story.append(VPlan([
        ("NOW", "Use what already runs",
         "Open their two pages in the room. Do not email for the dataset. Do not send more scripted calls. The cap is 10 a day, and 3 were used on 13 Dec."),
        ("NEXT", "One avatar, then six words",
         "Watch one animation. If a person cannot read it, the exam plays their dictionary video. Film fee, receipt, form, admission, queue, and cash, or ask only for those."),
        ("THEN", "Our own screen",
         "Speech to text. Match a title they already publish. In the exam, open their player. Our own player waits until they allow the files inside the app."),
        ("EXAM", "Say the limit out loud",
         "One gloss at a time. Their list plus six words. If we trained nothing, we do not put 95.67% on the slide."),
    ], CONTENT_W))
    story.append(Spacer(1, 8))

    story.append(P("Who does what", "h2"))
    story.append(grid(
        ["Job", "Done when"],
        [
            ["One person watches a single avatar clip and says if a classmate can read the sign.",
             "A yes or a no is written down. If no, the exam uses their video, not the puppet."],
            ["One person films the six missing words, or sends the short ask for only those six.",
             "Each word has a clip, or the screen is allowed to say “not in the list”."],
            ["One person builds the thin page: speech to text, then a match against their titles.",
             "A known word opens their player. An unknown word says it is missing."],
            ["Everyone agrees the slide text before the exam.",
             "The slide shows one sign in and one word out. It does not show a BLEU score or their 95.67%."],
        ],
        [CONTENT_W * 0.58, CONTENT_W * 0.42],
    ))

    story.append(P("What is required", "h2"))
    story.append(grid(
        ["Need", "Why", "We do not need"],
        [
            ["A laptop and a webcam", "The sign-to-word half.", "A special depth camera."],
            ["Their public pages", "The clips and the recognizer already run there.", "The 40,033-video download."],
            ["The six missing words", "Fee, receipt, form, admission, queue, cash are absent.", "A new sentence model."],
            ["Permission before we embed an mp4", "The site footer says all rights reserved.", "Permission just to open their page."],
            ["MediaPipe", "Hands and pose. Apache-2.0. Already how their code works.", "A model trained on letter photos."],
        ],
        [42 * mm, CONTENT_W - 84 * mm, 42 * mm],
    ))

    story.append(KeepTogether([
        P("Where it is used", "h2"),
        P(
            "A college office window. The student needs the office, a roll number, a yes or a no, a document, "
            "or how much to pay. Each of those is already a title, except the six words above. "
            "The same screen can do a clinic window later. The first demo is the college counter only.",
            "body",
        ),
        P(
            "It is not a meeting interpreter, not a class transcript, and not a phone keyboard for the alphabet. "
            "Alphabet datasets we opened are the wrong task, and several of the popular ones are American letters labelled as Indian.",
            "body",
        ),
    ]))

    story.append(KeepTogether([
        P("What is actually new", "h2"),
        P(
            "The recognition and the dictionary already exist at RKMVERI. We are not claiming we invented them. "
            "The new piece is the counter: one screen, a fixed college list, the six missing words, and a refusal "
            "to show a sentence we cannot translate. Their two stages live on two websites. Ours puts both directions "
            "in front of one counter, and it says Unsure instead of guessing.",
            "body",
        ),
    ]))

    story.append(P("How we will know it passed", "h2"))
    story.append(P(
        "Every pass is something the room can watch. A number from their paper is not a pass for us.",
        "body",
    ))
    story.append(grid(
        ["Test", "Pass", "Fail"],
        [
            ["Speak a word that is in the list",
             "The matching clip plays.",
             "The wrong clip plays, or the app invents a clip."],
            ["Speak fee, receipt, form, admission, queue, or cash",
             "The screen says the word is not in the list, until we have filmed it.",
             "The app plays a near word such as Feet or Coffee."],
            ["One sign, then a pause, from a person who is not in their training set",
             "The right word, or Unsure.",
             "A confident wrong word. Their 95.67% is not this test."],
            ["Three or four known words in one line",
             "A list of those glosses. Meaning can land. Grammar will not.",
             "We call that list a translation."],
            ["The avatar",
             "A person on the team can read the sign. Otherwise we do not use it.",
             "We call the puppet Indian Sign Language."],
        ],
        [48 * mm, (CONTENT_W - 48 * mm) / 2, (CONTENT_W - 48 * mm) / 2],
    ))

    story.append(P("What we will not do", "h2"))
    story.append(grid(
        ["Leave this out", "Why"],
        [
            ["A sentence translator", "The opened model scores sit around BLEU-4 3 to 8. The demo looks unfinished."],
            ["Lip reading", "That watches a mouth and prints a spoken word. It is a different sheet line."],
            ["Their 95.67% or 98.28% on our slide", "Those were measured on their split. We have not rerun them."],
            ["The Blender puppet as the sign we ship", "The popular student app plays an avatar. A deaf signer’s video is the sign."],
            ["American letter photos labelled as ISL", "Sign Language MNIST is American. Several starred repos train on it and call it Indian."],
            ["Scraping the dictionary or YouTube", "A link to their page is allowed. Copying the folder into the app is not, until they say yes."],
            ["More scripted calls to their two URLs", "Ten a day is the cap. Three were already used."],
        ],
        [55 * mm, CONTENT_W - 55 * mm],
    ))

    story.append(P("Numbers, and whose they are", "h2"))
    story.append(grid(
        ["Number", "Whose", "Use it?"],
        [
            ["95.67% signer-disjoint, 2,002 words", "RKMVERI, their split of FDMSE-ISL", "No. Cite them if asked. Not our result."],
            ["98.28% after fine-tune on INCLUDE", "Same paper, their split", "No."],
            ["Hello recognized as Hello", "Our call, their own studio clip", "Yes, as “their demo ran”. Not as our accuracy."],
            ["Office, College, Where", "Our call, 13 Dec 2026", "Yes. This is the shape of the product."],
            ["BLEU-4 about 3 to 8", "Opened sentence-translation papers", "Yes, as the reason we do not build that."],
            ["2,002 titles, six missing", "Their public words.json, checked by us", "Yes. This is our word list."],
        ],
        [52 * mm, 55 * mm, CONTENT_W - 107 * mm],
    ))

    story.append(KeepTogether([
        P("One minute, if someone asks", "h2"),
        P(
            "Hearing-impaired students cannot finish a simple office errand when the clerk does not sign. "
            "This is a counter, not a translator. You say one word, it plays one Indian Sign Language clip. "
            "You sign one word, it prints that word or says it is unsure. The dictionary of 2,002 signs already "
            "exists and we tested it: a real person, three-second clips, and a sentence turned into three glosses. "
            "Six college words are missing, and those are the only ones we will film. We will not claim their accuracy, "
            "and we will not pretend it can hold a conversation.",
            "body",
        ),
        P("Pages the team can open", "h2"),
        P("Open these in a browser. Do not script them. Ten calls a day is their cap, and three were already used.", "body"),
        grid(
            ["Page", "What it is for"],
            [
                ["cs.rkmvu.ac.in/~isl/islr", "Sign to a word. One sign, then a pause."],
                ["cs.rkmvu.ac.in/~isl/islp", "Text or voice to an animation. Watch it before we trust it."],
                ["cs.rkmvu.ac.in/~isl", "The 2,002-word dictionary. Search a title. Do not download the folder."],
            ],
            [70 * mm, CONTENT_W - 70 * mm],
        ),
    ]))

    doc.build(story, onFirstPage=header_footer, onLaterPages=header_footer)
    print(out)


if __name__ == "__main__":
    build()
