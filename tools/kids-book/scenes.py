"""One coloring picture per story. Canvas area is 540 x 600 (origin bottom-left)."""
import math, random
from draw import Pen, LW, THIN

W, H = 540, 600


def stars_field(P, n, seed, box=(20, 380, 520, 590), rmin=6, rmax=13):
    rnd = random.Random(seed)
    for _ in range(n):
        P.star(rnd.uniform(box[0], box[2]), rnd.uniform(box[1], box[3]), rnd.uniform(rmin, rmax))


def palm_leaf(P, x, y, ang=80, L=90):
    a = math.radians(ang)
    tip = (x + L * math.cos(a), y + L * math.sin(a))
    nx, ny = -math.sin(a) * 14, math.cos(a) * 14
    m = (x + L * .55 * math.cos(a), y + L * .55 * math.sin(a))
    P.blob([(x, y), (m[0] + nx, m[1] + ny), tip, (m[0] - nx, m[1] - ny)], w=THIN + .4)
    P.line(x, y, tip[0], tip[1], w=THIN - .2)


def staff(P, x0, y0, x1, y1, hook=True):
    P.tube([(x0, y0), (x1, y1)], 7, False)
    if hook:
        P.tube([(x1, y1), (x1 + 4, y1 + 22), (x1 + 20, y1 + 26), (x1 + 24, y1 + 12)], 7)


def creation(P):
    P.sun(95, 515, 36, face=True)
    P.moon(470, 520, 30)
    for (x, y, r) in ((370, 560, 12), (510, 450, 10), (400, 470, 9), (330, 520, 7), (430, 575, 8)): P.star(x, y, r)
    P.cloud(250, 505, .85)
    P.bird(200, 400, 1.1); P.bird(300, 430, .9, flip=True)
    P.mountain(330, 160, 330, 190, snow=True)
    P.ground(175, bottom=95, seed=4)
    P.waves(110, amp=9, n=8)
    P.fish(120, 50, 1.2); P.fish(330, 70, 1.0, flip=True); P.fish(450, 35, .9)
    P.tree(70, 168, .72, fruit=4)
    P.flower(140, 172, .9); P.flower(160, 166, .7); P.flower(500, 172, .8)
    P.sheep(215, 172, .85)
    P.elephant(340, 168, .8)
    P.giraffe(455, 168, .75, flip=True)


def garden(P):
    P.ground(95, seed=2)
    P.bush(60, 95, .9); P.bush(490, 95, .8)
    P.tree(270, 92, 1.45, fruit=8, seed=7)
    P.snake(300, 140, .7)
    P.person(105, 85, 1.2, arms=("down", "out"), hair="short")
    P.person(440, 85, 1.2, arms=("out", "down"), hair="long")
    P.circle(392, 177, 9, w=THIN + .4)  # fruit in Eve's hand
    for x in (30, 175, 365, 520): P.flower(x, 70, .9)
    P.bird(470, 450, 1.0, flip=True)
    P.sun(470, 540, 26)


def ark(P):
    P.cloud(110, 545, 1.0); P.cloud(420, 550, .9); P.cloud(270, 520, .7)
    for x in range(40, 520, 38):
        for y in (470, 430):
            yy = y + (x % 3) * 8
            P.line(x, yy, x - 5, yy - 14)
    P.ground(70, seed=5)
    # hull
    p = P.path(); p.moveTo(50, 300); p.lineTo(490, 300)
    p.curveTo(470, 230, 440, 200, 400, 195); p.lineTo(130, 195); p.curveTo(90, 200, 65, 240, 50, 300); p.close(); P.draw(p)
    for y in (225, 255, 280): P.line(75 if y > 240 else 95, y, 465 if y > 240 else 445, y)
    P.rect(150, 300, 240, 75)
    P.poly([(135, 375), (270, 420), (405, 375)])
    for x in (175, 240, 305): P.rect(x, 320, 40, 32, r=4, w=THIN + .4)
    # ramp
    P.poly([(300, 205), (318, 205), (440, 70), (410, 70)])
    for i in range(1, 6):
        t = i / 6; P.line(300 + 110 * t, 205 - 135 * t, 318 + 122 * t, 205 - 135 * t)
    P.duck(372, 120, 1.0, flip=True); P.duck(396, 98, 1.0, flip=True)
    P.elephant(80, 66, .62); P.elephant(165, 66, .62)
    P.giraffe(470, 66, .55, flip=True); P.giraffe(510, 66, .5, flip=True)
    P.person(255, 62, .85, arms=("down", "wide"), beard=True, head="cloth")
    P.sheep(330, 62, .55, flip=True)


def rainbow(P):
    P.rainbow(270, 190, 260, bands=6, bw=17)
    P.sun(480, 545, 24)
    P.cloud(70, 210, .8); P.cloud(470, 220, .75)
    P.mountain(290, 60, 380, 215)
    # little ark on the mountain
    p = P.path(); p.moveTo(225, 270); p.lineTo(350, 270); p.curveTo(340, 248, 330, 240, 315, 240)
    p.lineTo(255, 240); p.curveTo(240, 242, 232, 252, 225, 270); p.close(); P.draw(p)
    P.rect(255, 270, 70, 24); P.poly([(250, 294), (290, 310), (330, 294)])
    P.bird(420, 430, 1.4, flip=True, branch=True)
    P.ground(70, seed=9)
    P.person(85, 62, 1.0, arms="up", beard=True, head="cloth")
    P.person(160, 62, .95, arms="up", head="veil", hair="long")
    P.sheep(430, 60, .75); P.duck(505, 58, 1.0, flip=True)
    P.flower(250, 50, .8); P.flower(335, 45, .8)


def babel(P):
    P.cloud(110, 520, .8); P.cloud(450, 470, .9)
    P.ground(60, seed=11)
    tiers = [(360, 60, 95), (290, 155, 80), (225, 235, 70), (160, 305, 60), (105, 365, 50)]
    for w, y, h in tiers:
        P.bricks(270 - w / 2, y, w, h, bw=36, bh=h / 4)
    for w, y, h in tiers[:-1]:
        P.rect(270 - 18, y + 4, 36, 40 if h > 70 else 32, r=14, w=THIN + .6)
    P.poly([(270 - 52, 415), (270 - 40, 432), (270 - 20, 420), (270, 438), (270 + 20, 422), (270 + 38, 434), (270 + 52, 415)])
    P.person(50, 50, .85, arms="front", beard=True, head="cloth")
    P.rect(34, 108, 34, 18, w=THIN + .4)
    P.person(495, 50, .85, arms="up", hair="short")
    P.rect(500, 170, 36, 20, w=THIN + .4)
    P.bird(140, 440, 1.0)


def stars(P):
    stars_field(P, 34, 6, box=(20, 320, 520, 590))
    P.moon(470, 540, 26)
    P.hill(120, 70, 360, 70); P.hill(430, 70, 320, 55)
    P.ground(80, seed=12)
    P.tent(20, 78, 170, 120)
    P.person(300, 70, 1.35, arms="wide", beard=True, head="cloth", mouth="open")
    P.sheep(450, 70, .8); P.sheep(510, 62, .6, flip=True)


def coat(P):
    P.sun(470, 540, 26)
    P.ground(60, seed=13)
    P.tent(380, 58, 150, 110)
    P.person(90, 52, 1.25, arms=("down", "out"), beard=True, head="cloth")
    P.coat(240, 150, .95, stripes=8)
    P.person(450, 52, 1.05, arms="up", hair="short", child=True, mouth="open")
    P.palm(30, 58, .6, lean=8)


def egypt(P):
    P.sun(90, 530, 30)
    P.pyramid(400, 220, 260, 180); P.pyramid(220, 220, 200, 130)
    P.ground(225, bottom=0, seed=14, wob=4)
    P.palm(505, 222, .55, lean=-10)
    P.person(270, 50, 1.3, arms="wide", hair="short", robe="v", mouth="open")
    P.person(110, 50, 1.05, arms="out", beard=True, head="cloth")
    P.person(430, 50, 1.05, arms=("out", "down"), beard=True, head="cloth", eyes="closed")
    for x in (30, 500): P.sack(x, 40, .8)
    P.sack(190, 35, .65); P.jar(360, 35, .9)


def basket(P):
    P.sun(470, 540, 26)
    P.cloud(140, 520, .7)
    P.ground(230, bottom=180, seed=15, wob=5)
    P.palm(440, 225, .7, lean=-12)
    P.person(330, 225, 1.0, arms="out", head="crown", hair="long")
    P.waves(190, amp=8, n=8)
    P.reeds(20, 60, 1.1, n=6); P.reeds(470, 50, 1.0, n=5)
    P.person(110, 120, .75, arms="pray", head="veil", child=True)
    P.reeds(80, 110, 1.0, n=4)
    P.basket(270, 70, w=160, h=52)
    P.baby(285, 124, 1.15)
    P.ripple(150, 50, 50); P.ripple(380, 40, 60); P.ripple(220, 20, 40)
    P.fish(420, 110, .7, flip=True)


def bush(P):
    P.mountain(400, 140, 300, 260, snow=False)
    P.cloud(140, 530, .8)
    P.ground(140, bottom=0, seed=16, wob=6)
    P.fire(330, 200, 1.35)
    P.bush(330, 150, 1.5)
    P.person(110, 70, 1.4, arms=("down", "front"), beard=True, head="cloth")
    staff(P, 70, 70, 60, 270)
    for x in (190, 220): P.ellipse(x, 60, 14, 6, w=THIN + .4)
    P.sheep(470, 60, .8, flip=True)
    P.rock(250, 30, 1.0); P.grass(500, 150); P.grass(40, 140)


def redsea(P):
    # water walls with fish
    for side in (-1, 1):
        x0 = 0 if side < 0 else 540
        inner = 170 if side < 0 else 370
        pts = [(x0, 0), (inner, 0), (inner + side * 20, 120), (inner - side * 10, 230), (inner + side * 25, 350),
               (inner - side * 5, 450), (inner + side * 30, 520), (inner + side * 60, 560), (x0, 560)]
        P.blob(pts)
        for i in range(4):
            yy = 70 + i * 120
            P.curve([(x0 - side * 20, yy), (x0 - side * 70, yy + 18), (x0 - side * 120, yy)], w=THIN)
        P.fish(x0 - side * 75, 150, 1.0, flip=(side > 0)); P.fish(x0 - side * 95, 380, .8, flip=(side < 0))
    P.cloud(270, 545, .7)
    P.poly([(170, 0), (370, 0), (330, 260), (210, 260)], fill=True, w=THIN)
    for (x, y, s) in ((250, 230, .35), (290, 230, .35), (232, 175, .45), (305, 175, .45)):
        P.person(x, y, s, arms="down", head="cloth" if x < 270 else "veil", hair="long")
    P.person(270, 20, 1.15, arms="up", beard=True, head="cloth", mouth="open")
    P.rock(200, 10, .7); P.rock(345, 14, .6)


def tablets(P):
    P.mountain(270, 150, 520, 380)
    P.cloud(270, 500, 1.2); P.cloud(150, 470, .8); P.cloud(400, 470, .8)
    for (x, y) in ((110, 400), (430, 395)):
        P.poly([(x, y), (x - 20, y - 50), (x - 4, y - 50), (x - 18, y - 100), (x + 18, y - 40), (x + 2, y - 40), (x + 14, y)], w=THIN + .4)
    P.ground(150, bottom=0, seed=17)
    P.person(270, 30, 1.45, arms="front", beard=True, head="cloth")
    P.tablets(270, 70, 1.15)


def jericho(P):
    P.sun(80, 540, 26)
    # wall and towers
    P.bricks(290, 70, 250, 230, bw=36, bh=24)
    P.bricks(300, 300, 70, 70, bw=34, bh=24); P.bricks(470, 300, 70, 70, bw=34, bh=24)
    for x0 in (300, 470):
        for i in range(4): P.rect(x0 + i * 18, 370, 12, 16, w=THIN + .4)
    for (x1, y1, x2, y2) in ((350, 300, 380, 220), (380, 220, 360, 150), (380, 220, 420, 180), (450, 290, 430, 200)):
        P.line(x1, y1, x2, y2, w=LW)
    for (x, y, a) in ((390, 360, 20), (420, 420, -15), (360, 410, 35), (440, 340, 10)):
        P.c.saveState(); P.c.translate(x, y); P.c.rotate(a); P.rect(-17, -10, 34, 20, w=THIN + .4); P.c.restoreState()
    P.ground(70, bottom=0, seed=18)
    for i, x in enumerate((60, 150, 240)):
        info = P.person(x, 40, .95, arms=("down", "front"), beard=(i != 1), head="cloth", hair="short")
        hx, hy, hr = info["head"]
        P.trumpet(hx + hr * .4, hy - hr * .5, .7)
    for x in (330, 420, 510): P.rock(x, 40, .8)


def ruth(P):
    P.sun(460, 530, 30)
    P.hill(120, 260, 360, 60); P.hill(420, 260, 300, 45)
    P.ground(260, bottom=0, seed=19, wob=4)
    P.house(40, 262, 90, 70); P.house(140, 262, 70, 55, window=False)
    for x in range(20, 540, 26):
        if 120 < x < 420: continue
        P.wheat(x, 0, 1, h=150 + (x % 3) * 15, lean=(x % 5) - 2)
    P.person(200, 45, 1.25, arms=("down", "front"), head="veil", hair="long")
    P.basket(270, 60, w=60, h=34)
    for dx in (-14, 0, 14): P.wheat(270 + dx, 85, .7, h=50, lean=dx * .4)
    P.person(360, 45, 1.15, arms="out", head="veil", hair="long", mouth="smile")


def samuel(P):
    P.rect(0, 0, 540, 600, w=THIN)  # wall
    P.line(0, 150, 540, 150)
    # window with night sky
    p = P.path(); p.moveTo(340, 300); p.lineTo(340, 440); p.curveTo(340, 520, 480, 520, 480, 440); p.lineTo(480, 300); p.close(); P.draw(p)
    P.moon(450, 450, 18)
    for (x, y, r) in ((370, 470, 8), (400, 340, 7), (380, 400, 6), (455, 360, 8)): P.star(x, y, r)
    P.line(410, 300, 410, 495)
    P.bed(40, 80, 230)
    P.blob([(90, 120), (96, 148), (180, 158), (270, 145), (272, 120)])
    P.ellipse(66, 132, 26, 13)
    for x in (130, 190, 240): P.line(x, 122, x + 6, 150)
    P.rect(380, 60, 110, 90, r=4)
    P.lamp(430, 150, 1.0)
    P.person(320, 30, 1.25, arms="pray", child=True, hair="short", mouth="open")


def david(P):
    P.cloud(110, 540, .7)
    P.hill(130, 110, 320, 80); P.hill(440, 110, 300, 100)
    P.ground(110, bottom=0, seed=20)
    info = P.person(390, 60, 2.25, arms=("down", "wide"), head="helmet", robe="armor", beard=True, mouth="sad")
    hx, hy = info["hands"][0]
    P.tube([(hx, hy - 140), (hx + 6, hy + 230)], 8, False)
    P.poly([(hx + 6, hy + 230), (hx - 8, hy + 262), (hx + 8, hy + 290), (hx + 22, hy + 260)])
    P.ellipse(hx, hy, 9, 9)
    P.circle(510, 260, 40)
    P.person(120, 60, 1.05, arms=("down", "up"), child=True, hair="short")
    P.sling(150, 160, 1.0)
    for (x, y) in ((40, 40), (60, 30), (75, 45), (210, 30), (230, 42)): P.ellipse(x, y, 9, 6, w=THIN + .4)
    P.curve([(180, 280), (220, 330), (280, 360)], w=THIN)


def elijah(P):
    P.sun(460, 530, 28)
    P.raven(120, 470, 1.4); P.raven(260, 520, 1.2); P.raven(360, 430, 1.1, flip=True)
    P.mountain(110, 200, 260, 160); P.mountain(330, 200, 260, 130)
    P.ground(210, bottom=0, seed=21, wob=6)
    P.waves(70, x0=0, x1=540, amp=6, n=10)
    for x in (60, 140, 470): P.rock(x, 75, 1.2)
    P.person(300, 110, 1.25, arms="wide", beard=True, head="cloth", mouth="open")
    P.bush(480, 95, .7); P.ripple(100, 35); P.ripple(330, 25)


def daniel(P):
    P.bricks(0, 0, 540, 600, bw=54, bh=30)
    p = P.path(); p.moveTo(170, 600); p.lineTo(170, 520); p.curveTo(170, 460, 370, 460, 370, 520); p.lineTo(370, 600); p.close(); P.draw(p)
    for (x1, x2) in ((200, 150), (270, 270), (340, 390)): P.line(x1, 470, x2, 330, w=THIN)
    P.rect(0, 0, 540, 90)
    P.person(270, 60, 1.35, arms="pray", beard=True, head="cloth", eyes="closed")
    P.lion(85, 40, .95, sleepy=True)
    P.lion(450, 40, .95, flip=True, sleepy=True)
    P.person(450, 350, .85, arms="wide", wings=True, hair="long")


def jonah(P):
    P.sun(90, 530, 30)
    P.cloud(260, 540, .8)
    P.boat(440, 380, .5)
    P.waves(260, x0=180, x1=540, amp=8, n=6, bottom=0)
    P.bigfish(380, 150, 1.0)
    p = P.path(); p.moveTo(0, 0); p.lineTo(0, 150); p.curveTo(110, 168, 190, 150, 255, 0); p.close(); P.draw(p)
    P.palm(40, 140, .7)
    P.person(140, 120, 1.1, arms="up", beard=True, hair="bald", mouth="open")
    for (x, y) in ((200, 290), (220, 320), (240, 300)): P.circle(x, y, 7, w=THIN)


def manger(P):
    P.star(270, 545, 34, w=LW)
    for a in range(0, 360, 45):
        r = math.radians(a); P.line(270 + 44 * math.cos(r), 545 + 44 * math.sin(r), 270 + 70 * math.cos(r), 545 + 70 * math.sin(r))
    P.poly([(40, 420), (270, 480), (500, 420), (500, 400), (40, 400)])
    for x in (60, 480): P.rect(x - 8, 60, 16, 340)
    P.ground(70, seed=23)
    P.cow(90, 70, .85); P.donkey(450, 70, .8, flip=True)
    P.person(160, 62, 1.15, arms="pray", head="veil", hair="long")
    P.person(385, 62, 1.15, arms=("down", "out"), beard=True, head="cloth")
    staff(P, 430, 62, 428, 230)
    P.manger(275, 64, 130)
    P.baby(285, 130, .95)
    P.sheep(275, 20, .6)


def wisemen(P):
    P.star(400, 520, 40, w=LW)
    for a in range(0, 360, 30):
        r = math.radians(a); P.line(400 + 50 * math.cos(r), 520 + 50 * math.sin(r), 400 + 75 * math.cos(r), 520 + 75 * math.sin(r))
    stars_field(P, 10, 4, box=(20, 420, 300, 590), rmin=5, rmax=8)
    P.hill(120, 160, 340, 70); P.hill(430, 160, 320, 90)
    P.ground(170, bottom=0, seed=24, wob=10)
    P.camel(420, 70, .95, flip=False)
    gifts = ("chest", "jar", "box")
    for i, x in enumerate((70, 170, 270)):
        info = P.person(x, 40, 1.0, arms="front", beard=(i != 1), head="crown", robe="stripes" if i == 1 else "plain")
        (lx, ly), (rx, ry) = info["hands"]
        gx = (lx + rx) / 2
        if i == 0: P.chest(gx, ly - 6, .7)
        elif i == 1: P.jar(gx, ly - 8, .9)
        else: P.rect(gx - 18, ly - 6, 36, 26, r=3); P.line(gx, ly - 6, gx, ly + 20)


def fishers(P):
    P.sun(460, 530, 28)
    P.hill(100, 280, 260, 50)
    P.waves(280, amp=8, n=8)
    P.person(170, 180, 1.0, arms=("down", "out"), beard=True, hair="bald")
    P.person(290, 180, 1.0, arms="up", beard=True, head="cloth", mouth="open")
    P.boat(230, 170, .95, sail=False, w=330)
    # full net
    P.blob([(330, 190), (360, 150), (440, 70), (500, 90), (520, 160), (470, 200)])
    P.c.saveState(); p = P.path(); p.moveTo(330, 190)
    for c1, c2, q in P._segs([(330, 190), (360, 150), (440, 70), (500, 90), (520, 160), (470, 200)], True): p.curveTo(*c1, *c2, *q)
    p.close(); P.c.clipPath(p, stroke=0, fill=0)
    for i in range(0, 260, 22):
        P.line(320 + i, 60, 320 + i - 90, 220, w=THIN - .6); P.line(320 + i - 120, 60, 320 + i - 30, 220, w=THIN - .6)
    P.c.restoreState()
    for (x, y, f) in ((420, 150, False), (470, 120, True), (440, 100, False), (490, 160, True), (380, 170, False)): P.fish(x, y, .8, flip=f)
    P.fish(90, 60, 1.0); P.fish(250, 40, .9, flip=True)


def storm(P):
    P.cloud(110, 540, 1.1); P.cloud(400, 545, 1.2); P.cloud(260, 510, .8)
    P.poly([(200, 470), (180, 420), (198, 420), (176, 360), (222, 432), (204, 432), (220, 470)], w=THIN + .4)
    for x in range(30, 540, 40):
        P.line(x, 450, x - 8, 425); P.line(x + 15, 400, x + 7, 375)
    P.c.saveState(); P.c.translate(270, 200); P.c.rotate(-8)
    P.person(-70, 0, .95, arms="up", beard=True, hair="bald", mouth="open")
    P.person(10, 0, .95, arms="up", hair="short", mouth="open")
    P.person(90, 10, 1.15, arms=("down", "wide"), beard=True, hair="long", mouth="smile")
    P.boat(0, -10, .9, sail=False, w=340)
    P.c.restoreState()
    P.waves(170, amp=26, n=5)
    P.waves(95, amp=20, n=6)


def loaves(P):
    P.sun(470, 540, 26)
    P.hill(270, 260, 600, 120)
    rnd = random.Random(5)
    for row, y in enumerate((300, 340)):
        for i in range(9):
            x = 40 + i * 58 + row * 28 + rnd.uniform(-6, 6)
            P.circle(x, y, 15, w=THIN + .2); P.rect(x - 16, y - 34, 32, 22, r=10, w=THIN + .2)
    P.ground(200, bottom=0, seed=25, wob=4)
    P.person(170, 40, 1.4, arms=("down", "wide"), beard=True, hair="long")
    info = P.person(360, 40, 1.05, arms="front", child=True, hair="short", mouth="open")
    (lx, ly), (rx, ry) = info["hands"]
    P.basket(360, ly - 18, w=90, h=44)
    for dx in (-22, 0, 22): P.loaf(360 + dx, ly + 26, .8)
    P.fish(345, ly + 44, .6); P.fish(378, ly + 40, .6, flip=True)
    P.basket(480, 30, w=80, h=50); P.loaf(470, 80, .8); P.loaf(492, 82, .7)
    P.basket(60, 30, w=70, h=44); P.loaf(60, 74, .8)


def samaritan(P):
    P.sun(450, 530, 26)
    P.hill(140, 240, 320, 60)
    P.ground(240, bottom=0, seed=26, wob=4)
    P.house(400, 240, 100, 80)
    P.poly([(200, 0), (330, 0), (300, 240), (280, 240)], w=THIN)
    P.donkey(450, 50, 1.0, flip=True)
    P.rock(120, 40, 2.2)
    info = P.person(110, 80, 1.05, arms="down", beard=True, hair="short", mouth="sad")
    hx, hy, hr = info["head"]
    P.rect(hx - hr * 1.05, hy + hr * .15, hr * 2.1, hr * .45, r=4, w=THIN + .4)
    P.person(250, 40, 1.25, arms=("down", "out"), beard=True, head="cloth")
    P.jar(325, 110, .7)


def sheep(P):
    P.sun(90, 530, 28); P.cloud(380, 530, .8)
    P.hill(130, 200, 360, 60); P.hill(430, 200, 320, 80)
    P.ground(200, bottom=0, seed=27, wob=5)
    P.bush(470, 190, .8)
    for (x, y, s, f) in ((60, 210, .5, False), (130, 225, .45, True), (390, 222, .45, False)): P.sheep(x, y, s, f)
    P.sheep(270, 225, 1.25)
    P.person(270, 40, 1.45, arms="up", beard=True, head="cloth")
    for x in (40, 480): P.flower(x, 40, 1.0)
    P.sheep(450, 40, .8, flip=True)


def children(P):
    P.sun(470, 540, 26)
    P.tree(60, 160, .9, seed=8); P.tree(480, 170, .8, seed=9)
    P.ground(160, bottom=0, seed=28, wob=5)
    P.person(270, 70, 1.5, arms="wide", beard=True, hair="long")
    P.person(130, 50, .95, arms="up", child=True, hair="long", mouth="open")
    P.person(410, 50, .95, arms="up", child=True, hair="short", mouth="open")
    P.person(200, 30, .8, arms="pray", child=True, head="veil")
    P.person(340, 30, .8, arms="down", child=True, hair="short")
    P.heart(270, 470, 1.2)
    for x in (40, 500, 470): P.flower(x, 30, .9)


def zacchaeus(P):
    P.sun(80, 540, 26)
    P.ground(70, seed=29)
    P.tube([(400, 70), (395, 260)], 46, False)
    P.tube([(395, 250), (330, 330)], 22); P.tube([(400, 240), (470, 320)], 22)
    pts = []
    rnd = random.Random(10)
    for i in range(14):
        a = 2 * math.pi * i / 14; r = 150 + rnd.uniform(-14, 14)
        pts.append((400 + r * 1.0 * math.cos(a), 410 + r * .72 * math.sin(a)))
    P.blob(pts)
    for (x, y) in ((300, 450), (480, 470), (420, 340), (330, 380), (500, 380)): P.blob([(x, y), (x + 14, y + 10), (x + 26, y), (x + 13, y - 8)], w=THIN)
    P.tube([(330, 330), (470, 340)], 16, False)
    P.person(400, 338, .8, arms="up", beard=True, hair="bald", mouth="open")
    P.person(170, 60, 1.35, arms=("down", (lambda S, d: [S, (S[0] + 30, S[1] + 30), (S[0] + 55, S[1] + 70)])), beard=True, hair="long")
    for (x, s) in ((40, .8), (75, .7), (270, .75)): P.person(x, 55, s, arms="down", head="cloth", beard=(x != 75))


def palms(P):
    P.sun(460, 540, 26)
    # city gate
    P.bricks(140, 200, 260, 220, bw=40, bh=22)
    p = P.path(); p.moveTo(225, 200); p.lineTo(225, 300); p.curveTo(225, 350, 315, 350, 315, 300); p.lineTo(315, 200); p.close(); P.draw(p)
    for i in range(6): P.rect(145 + i * 44, 420, 30, 22, w=THIN + .4)
    P.ground(210, bottom=0, seed=30, wob=4)
    for (x, y) in ((150, 70), (230, 50), (320, 60)):
        P.c.saveState(); P.c.translate(x, y); P.c.rotate(-8)
        P.blob([(-40, -6), (-44, 8), (0, 12), (44, 8), (40, -8)], w=THIN + .4)
        P.c.restoreState()
    P.donkey(280, 70, 1.25)
    P.person(270, 110, 1.05, arms=("down", "wide"), beard=True, hair="long", feet=False)
    for (x, f) in ((60, 1), (480, -1)):
        info = P.person(x, 50, 1.0, arms="up", head="cloth" if x < 100 else "veil", hair="long", mouth="open")
        (lx, ly), (rx, ry) = info["hands"]
        hx, hy = (rx, ry) if f > 0 else (lx, ly)
        palm_leaf(P, hx, hy, 80 if f > 0 else 100, 110)


def easter(P):
    # sunrise behind
    P.sun(150, 250, 46)
    P.hill(120, 330, 240, 40)
    for x in (60, 120, 180): P.rect(x - 3, 348, 6, 46, w=THIN); P.rect(x - 16, 378, 32, 6, w=THIN)
    P.ground(230, bottom=0, seed=31, wob=4)
    P.blob([(250, 140), (240, 330), (330, 460), (450, 470), (540, 400), (540, 140)])
    p = P.path(); p.moveTo(330, 140); p.lineTo(330, 260); p.curveTo(330, 330, 450, 330, 450, 260); p.lineTo(450, 140); p.close(); P.draw(p)
    P.circle(250, 210, 70)
    P.arc(250, 210, 45, 30, 150); P.arc(250, 210, 30, 200, 300)
    P.person(470, 40, 1.15, arms="up", head="veil", hair="long", mouth="open")
    P.person(350, 40, 1.05, arms=("up", "down"), head="veil", hair="long", mouth="open")
    P.person(110, 60, 1.05, arms="wide", wings=True, hair="long")
    for x in (30, 200, 250, 520): P.flower(x, 20, .9)
    P.bird(440, 530, 1.0, flip=True)


SCENES = {f.__name__: f for f in (creation, garden, ark, rainbow, babel, stars, coat, egypt, basket, bush, redsea,
                                   tablets, jericho, ruth, samuel, david, elijah, daniel, jonah, manger, wisemen,
                                   fishers, storm, loaves, samaritan, sheep, children, zacchaeus, palms, easter)}


def cover(P):
    P.rainbow(270, 150, 250, bands=6, bw=16)
    P.sun(470, 520, 26)
    P.cloud(80, 160, .8); P.cloud(460, 160, .8)
    P.ground(120, bottom=0, seed=40, wob=6)
    P.bird(120, 380, 1.3, branch=True)
    p = P.path(); p.moveTo(170, 210); p.lineTo(370, 210); p.curveTo(355, 160, 335, 145, 310, 142)
    p.lineTo(230, 142); p.curveTo(205, 145, 185, 160, 170, 210); p.close(); P.draw(p)
    P.rect(210, 210, 120, 40); P.poly([(200, 250), (270, 280), (340, 250)])
    for x in (225, 255, 285): P.rect(x, 220, 22, 18, r=3, w=THIN + .4)
    P.sheep(70, 60, .9); P.lion(450, 30, .75, flip=True)
    P.person(270, 20, 1.0, arms="up", child=True, hair="short", mouth="open")
    P.person(170, 20, .95, arms="wide", child=True, hair="long")
    P.flower(330, 30, .9); P.flower(30, 20, .8)

SCENES["cover"] = cover
