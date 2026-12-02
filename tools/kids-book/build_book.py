from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph, Frame
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from reportlab.lib.colors import black, white, HexColor
from draw import Pen
from scenes import SCENES, W as SW, H as SH
from stories import STORIES

F = "fonts/"
pdfmetrics.registerFont(TTFont("Andika", F + "andika-Andika-Regular.ttf"))
pdfmetrics.registerFont(TTFont("Andika-Bold", F + "andika-Andika-Bold.ttf"))
pdfmetrics.registerFont(TTFont("Chewy", F + "Chewy-Regular.ttf"))
PW, PH = letter
GREY = HexColor("#666666")

body = ParagraphStyle("b", fontName="Andika", fontSize=20, leading=30, spaceAfter=13, alignment=TA_LEFT)
q = ParagraphStyle("q", fontName="Andika", fontSize=16, leading=22, alignment=TA_LEFT)

def outlined(c, text, x, y, size, center=True, lw=1.6):
    c.saveState(); c.setFont("Chewy", size); c.setLineWidth(lw); c.setStrokeColor(black)
    t = c.beginText(); t.setTextRenderMode(1); t.setFont("Chewy", size)
    w = pdfmetrics.stringWidth(text, "Chewy", size)
    t.setTextOrigin(x - w / 2 if center else x, y); t.textOut(text); c.drawText(t); c.restoreState()

def fit_outlined(c, text, y, maxw=520, size=40):
    while pdfmetrics.stringWidth(text, "Chewy", size) > maxw: size -= 1
    outlined(c, text, PW / 2, y, size)

def folio(c, n):
    c.setFont("Andika", 11); c.setFillColor(GREY); c.drawCentredString(PW / 2, 26, str(n)); c.setFillColor(black)

def picture(c, name, x, y, scale=1.0):
    c.saveState(); c.translate(x, y); c.scale(scale, scale)
    p = c.beginPath(); p.roundRect(0, 0, SW, SH, 14); c.clipPath(p, stroke=0, fill=0)
    SCENES[name](Pen(c)); c.restoreState()
    c.saveState(); c.setLineWidth(3.5); c.roundRect(x, y, SW * scale, SH * scale, 14 * scale, stroke=1, fill=0); c.restoreState()

def star_corner(c, x, y, r=9):
    import math
    pts = []
    for i in range(10):
        a = math.pi / 2 + math.pi * i / 5; rr = r if i % 2 == 0 else r * .45
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    p = c.beginPath(); p.moveTo(*pts[0])
    for pt in pts[1:]: p.lineTo(*pt)
    p.close(); c.setLineWidth(1.6); c.setFillColor(white); c.drawPath(p, stroke=1, fill=1); c.setFillColor(black)

c = canvas.Canvas("My_Bible_Storybook_Coloring_Book.pdf", pagesize=letter)
c.setTitle("My Bible Storybook - Read and Color"); c.setAuthor("Holy Bible YLT project")
c.setSubject("30 Bible stories for children, each with a picture to color")

# ---- page 1: cover ----
fit_outlined(c, "My Bible Storybook", PH - 110, size=62)
c.setFont("Andika-Bold", 20); c.drawCentredString(PW / 2, PH - 150, "30 Bible stories to read and color")
picture(c, "cover", (PW - SW * .9) / 2, 78, .9)
c.setFont("Andika", 13); c.setFillColor(GREY); c.drawCentredString(PW / 2, 60, "Retold for children from Genesis to Easter"); c.setFillColor(black)
c.showPage()

# ---- page 2: belongs to / how to use ----
fit_outlined(c, "This book belongs to", PH - 120, size=44)
c.setLineWidth(2); c.line(110, PH - 200, PW - 110, PH - 200)
for i, x in enumerate(range(90, int(PW) - 60, 72)): star_corner(c, x, PH - 250, 14)
fr = Frame(70, 90, PW - 140, PH - 380, showBoundary=0)
how = ParagraphStyle("h", parent=body, fontSize=17, leading=26)
fr.addFromList([
    Paragraph("<font name='Andika-Bold'>How to use this book</font>", ParagraphStyle("hh", parent=body, fontSize=22, leading=30)),
    Paragraph("Each story has two pages. First, read the story together. Then turn the page and color the picture of what happened.", how),
    Paragraph("At the bottom of each story there is a <font name='Andika-Bold'>Talk about it</font> question to chat about.", how),
    Paragraph("The stories are short and simple, told in everyday words. You can find each one in the Bible at the place written under its title.", how),
    Paragraph("<font name='Andika-Bold'>Grown-ups:</font> print on one side of the paper if your child uses markers, so the color doesn’t show through on the next story.", how),
], c)
folio(c, 2); c.showPage()

# ---- page 3: contents ----
fit_outlined(c, "Stories in This Book", PH - 95, size=44)
first = 4
col_x = (42, PW / 2 + 18); y0 = PH - 150; lh = 39
for i, (key, title, ref, _, _) in enumerate(STORIES):
    col = 0 if i < 15 else 1; row = i % 15
    x = col_x[col]; y = y0 - row * lh
    c.setLineWidth(1.6); c.circle(x + 12, y + 5, 13, stroke=1, fill=0)
    c.setFont("Andika-Bold", 12); c.drawCentredString(x + 12, y + 1, str(i + 1))
    c.setFont("Andika", 14)
    t = title if pdfmetrics.stringWidth(title, "Andika", 14) < 205 else title
    c.drawString(x + 32, y, t)
    c.setFont("Andika", 12); c.setFillColor(GREY); c.drawRightString(x + 252, y, str(first + i * 2)); c.setFillColor(black)
folio(c, 3); c.showPage()

# ---- stories ----
page = 4
for i, (key, title, ref, paras, question) in enumerate(STORIES):
    # story page
    c.setLineWidth(2); c.circle(PW / 2, PH - 62, 22, stroke=1, fill=0)
    c.setFont("Chewy", 24); c.drawCentredString(PW / 2, PH - 71, str(i + 1))
    size = 38
    while pdfmetrics.stringWidth(title, "Chewy", size) > PW - 100: size -= 1
    c.setFont("Chewy", size); c.drawCentredString(PW / 2, PH - 130, title)
    c.setFont("Andika", 14); c.setFillColor(GREY); c.drawCentredString(PW / 2, PH - 156, ref); c.setFillColor(black)
    c.setLineWidth(1.2); c.line(200, PH - 172, PW - 200, PH - 172)
    fsz = 20
    while True:
        st = ParagraphStyle("b%d" % fsz, parent=body, fontSize=fsz, leading=fsz * 1.5, spaceAfter=fsz * .65)
        flow = [Paragraph(t, st) for t in paras]
        need = sum(f.wrap(PW - 120, 10000)[1] + st.spaceAfter for f in flow)
        if need <= PH - 372 or fsz <= 16: break
        fsz -= 1
    if fsz < 20: print("story", i + 1, "font", fsz)
    flow = [Paragraph(t, st) for t in paras]
    fr = Frame(60, 175, PW - 120, PH - 360, showBoundary=0, leftPadding=0, rightPadding=0)
    fr.addFromList(flow, c)
    if flow:
        raise SystemExit(f"Story {i+1} '{title}' does not fit")
    # talk-about-it box
    c.setLineWidth(2.2); c.roundRect(55, 62, PW - 110, 96, 16, stroke=1, fill=0)
    star_corner(c, 82, 136, 11)
    c.setFont("Andika-Bold", 16); c.drawString(100, 130, "Talk about it")
    qf = Frame(80, 66, PW - 160, 58, showBoundary=0, leftPadding=0, rightPadding=0, topPadding=0)
    qq = [Paragraph(question, q)]; qf.addFromList(qq, c)
    if qq: raise SystemExit(f"Question {i+1} too long")
    folio(c, page); c.showPage(); page += 1
    # picture page
    fit_outlined(c, title, PH - 78, maxw=PW - 80, size=40)
    picture(c, key, 36, 92, 1.0)
    c.setFont("Andika", 13); c.drawString(50, 60, "Colored by:"); c.setLineWidth(1); c.line(125, 58, 330, 58)
    c.drawString(355, 60, "Date:"); c.line(392, 58, PW - 50, 58)
    folio(c, page); c.showPage(); page += 1

# ---- last page ----
fit_outlined(c, "The End", PH - 160, size=80)
c.setFont("Andika", 18)
for k, line in enumerate(["God loves you very much!", "Draw yourself here:"]):
    c.drawCentredString(PW / 2, PH - 230 - k * 34, line)
c.setLineWidth(3); c.roundRect(120, 190, PW - 240, 300, 16, stroke=1, fill=0)
c.setFont("Andika", 9); c.setFillColor(GREY)
c.drawCentredString(PW / 2, 60, "Stories retold in simple words from the Bible. Pictures are original drawings made for this book.")
c.drawCentredString(PW / 2, 47, "Fonts: Andika (SIL Open Font License) and Chewy (Apache License 2.0). Free to print and share.")
folio(c, page)
c.showPage(); c.save()
print("pages:", page)
