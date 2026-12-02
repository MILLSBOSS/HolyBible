"""Coloring-book line-art kit for reportlab. Every shape is white-filled with a bold black outline,
so shapes drawn later cover the ones behind them (clean areas to color)."""
import math, random
from reportlab.lib.colors import black, white

LW = 3.0      # main outline width
THIN = 2.0    # detail lines


class Pen:
    def __init__(self, c):
        self.c = c
        c.setLineJoin(1); c.setLineCap(1)
        c.setStrokeColor(black); c.setFillColor(white); c.setLineWidth(LW)

    # ---------- low level ----------
    def _lw(self, w):
        self.c.setLineWidth(w)

    def path(self):
        return self.c.beginPath()

    def draw(self, p, fill=True, w=LW):
        self._lw(w); self.c.setFillColor(white)
        self.c.drawPath(p, stroke=1, fill=1 if fill else 0)

    def poly(self, pts, fill=True, close=True, w=LW):
        p = self.path(); p.moveTo(*pts[0])
        for q in pts[1:]: p.lineTo(*q)
        if close: p.close()
        self.draw(p, fill and close, w)

    def line(self, x1, y1, x2, y2, w=THIN):
        self._lw(w); self.c.line(x1, y1, x2, y2)

    def lines(self, pts, w=THIN):
        self.poly(pts, fill=False, close=False, w=w)

    def circle(self, x, y, r, fill=True, w=LW):
        self._lw(w); self.c.setFillColor(white); self.c.circle(x, y, r, stroke=1, fill=1 if fill else 0)

    def ellipse(self, cx, cy, rx, ry, fill=True, w=LW):
        self._lw(w); self.c.setFillColor(white)
        self.c.ellipse(cx - rx, cy - ry, cx + rx, cy + ry, stroke=1, fill=1 if fill else 0)

    def rect(self, x, y, w_, h, r=0, fill=True, w=LW):
        self._lw(w); self.c.setFillColor(white)
        if r: self.c.roundRect(x, y, w_, h, r, stroke=1, fill=1 if fill else 0)
        else: self.c.rect(x, y, w_, h, stroke=1, fill=1 if fill else 0)

    def dot(self, x, y, r=2.6):
        self.c.setFillColor(black); self.c.circle(x, y, r, stroke=0, fill=1); self.c.setFillColor(white)

    def arc(self, cx, cy, r, a0, a1, w=THIN):
        self._lw(w); self.c.arc(cx - r, cy - r, cx + r, cy + r, a0, a1 - a0)

    @staticmethod
    def _segs(pts, closed, t=1.0):
        n = len(pts); out = []
        rng = range(n) if closed else range(n - 1)
        for i in rng:
            p0 = pts[(i - 1) % n] if closed or i > 0 else pts[i]
            p1 = pts[i]; p2 = pts[(i + 1) % n]
            p3 = pts[(i + 2) % n] if closed or i + 2 < n else p2
            c1 = (p1[0] + (p2[0] - p0[0]) / 6 * t, p1[1] + (p2[1] - p0[1]) / 6 * t)
            c2 = (p2[0] - (p3[0] - p1[0]) / 6 * t, p2[1] - (p3[1] - p1[1]) / 6 * t)
            out.append((c1, c2, p2))
        return out

    def blob(self, pts, fill=True, w=LW):
        p = self.path(); p.moveTo(*pts[0])
        for c1, c2, q in self._segs(pts, True): p.curveTo(*c1, *c2, *q)
        p.close(); self.draw(p, fill, w)

    def curve(self, pts, w=THIN):
        p = self.path(); p.moveTo(*pts[0])
        for c1, c2, q in self._segs(pts, False): p.curveTo(*c1, *c2, *q)
        self._lw(w); self.c.drawPath(p, stroke=1, fill=0)

    def tube(self, pts, width, smooth=True):
        """Outlined rounded 'tube' along a path (arms, legs, tails, snakes, trunks)."""
        c = self.c
        for col, wd in ((black, width + 2 * LW), (white, width)):
            c.setStrokeColor(col); c.setLineWidth(wd)
            p = self.path(); p.moveTo(*pts[0])
            if smooth and len(pts) > 2:
                for c1, c2, q in self._segs(pts, False): p.curveTo(*c1, *c2, *q)
            else:
                for q in pts[1:]: p.lineTo(*q)
            c.drawPath(p, stroke=1, fill=0)
        c.setStrokeColor(black)

    # ---------- scenery ----------
    def ground(self, y, x0=0, x1=540, wob=8, seed=1, bottom=0):
        rnd = random.Random(seed); pts = []
        n = 8
        for i in range(n + 1):
            pts.append((x0 + (x1 - x0) * i / n, y + rnd.uniform(-wob, wob)))
        p = self.path(); p.moveTo(x0, bottom); p.lineTo(*pts[0])
        for c1, c2, q in self._segs(pts, False): p.curveTo(*c1, *c2, *q)
        p.lineTo(x1, bottom); p.close(); self.draw(p)

    def hill(self, cx, y, w, h):
        p = self.path(); p.moveTo(cx - w / 2, y)
        p.curveTo(cx - w / 4, y + h * 1.25, cx + w / 4, y + h * 1.25, cx + w / 2, y)
        p.close(); self.draw(p)

    def mountain(self, cx, y, w, h, snow=False):
        self.poly([(cx - w / 2, y), (cx - w * .08, y + h), (cx + w * .05, y + h * .93), (cx + w / 2, y)])
        if snow:
            self.lines([(cx - w * .2, y + h * .62), (cx - w * .12, y + h * .55), (cx - w * .03, y + h * .66),
                        (cx + w * .07, y + h * .56), (cx + w * .16, y + h * .63)])

    def sun(self, x, y, r=34, rays=12, face=False):
        for i in range(rays):
            a = 2 * math.pi * i / rays
            self.poly([(x + (r + 6) * math.cos(a - .12), y + (r + 6) * math.sin(a - .12)),
                       (x + (r + 26) * math.cos(a), y + (r + 26) * math.sin(a)),
                       (x + (r + 6) * math.cos(a + .12), y + (r + 6) * math.sin(a + .12))], w=THIN + .4)
        self.circle(x, y, r)
        if face:
            self.dot(x - r * .3, y + r * .15); self.dot(x + r * .3, y + r * .15)
            self.arc(x, y - r * .05, r * .4, 200, 340)

    def moon(self, x, y, r=28):
        p = self.path(); p.moveTo(x, y + r)
        p.curveTo(x - r * 1.35, y + r, x - r * 1.35, y - r, x, y - r)
        p.curveTo(x - r * .6, y - r * .6, x - r * .6, y + r * .6, x, y + r); p.close(); self.draw(p)

    def star(self, x, y, r=12, points=5, inner=.45, w=THIN + .4):
        pts = []
        for i in range(points * 2):
            a = math.pi / 2 + math.pi * i / points
            rr = r if i % 2 == 0 else r * inner
            pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
        self.poly(pts, w=w)

    def cloud(self, x, y, s=1):
        pts = []
        bumps = [(-50, 0, 18), (-30, 16, 22), (0, 24, 26), (30, 15, 22), (50, 0, 18)]
        p = self.path()
        p.moveTo(x - 62 * s, y - 10 * s)
        for bx, by, br in bumps:
            pass
        # draw as overlapping white circles then a base
        for bx, by, br in bumps:
            self.circle(x + bx * s, y + by * s, br * s)
        self.c.setFillColor(white); self.c.setStrokeColor(white)
        for bx, by, br in bumps:
            self.c.circle(x + bx * s, y + by * s, br * s - LW / 2 - .3, stroke=0, fill=1)
        self.c.setStrokeColor(black)
        self.rect(x - 66 * s, y - 16 * s, 132 * s, 18 * s, r=9 * s)
        self.c.setFillColor(white)
        self.c.rect(x - 64 * s, y - 2 * s, 128 * s, 8 * s, stroke=0, fill=1)

    def waves(self, y, x0=0, x1=540, amp=10, n=9, bottom=0, fill=True):
        w = (x1 - x0) / n
        p = self.path(); p.moveTo(x0, bottom); p.lineTo(x0, y)
        for i in range(n):
            a = x0 + i * w
            p.curveTo(a + w * .25, y + amp * 1.6, a + w * .55, y + amp * 1.6, a + w * .7, y + amp * .3)
            p.curveTo(a + w * .62, y + amp * .9, a + w * .82, y + amp * .5, a + w, y)
        p.lineTo(x1, bottom); p.close(); self.draw(p, fill)

    def ripple(self, x, y, w=40):
        self.curve([(x, y), (x + w * .25, y + 5), (x + w * .5, y), (x + w * .75, y + 5), (x + w, y)])

    def grass(self, x, y, s=1):
        self.lines([(x - 10 * s, y), (x - 6 * s, y + 14 * s), (x - 2 * s, y), (x + 2 * s, y + 18 * s),
                    (x + 6 * s, y), (x + 10 * s, y + 12 * s), (x + 13 * s, y)])

    def flower(self, x, y, s=1, stem=26):
        self.line(x, y, x, y + stem * s, w=THIN + .4)
        self.blob([(x, y + 8 * s), (x + 9 * s, y + 14 * s), (x + 2 * s, y + 10 * s)], w=THIN)
        cy = y + stem * s
        for i in range(5):
            a = 2 * math.pi * i / 5 + .3
            self.circle(x + 7 * s * math.cos(a), cy + 7 * s * math.sin(a), 6 * s, w=THIN)
        self.circle(x, cy, 4.5 * s, w=THIN)

    def tree(self, x, y, s=1, fruit=0, seed=3):
        self.tube([(x, y), (x + 2 * s, y + 70 * s)], 20 * s, smooth=False)
        rnd = random.Random(seed); pts = []
        for i in range(10):
            a = 2 * math.pi * i / 10
            r = (52 + rnd.uniform(-6, 6)) * s
            pts.append((x + r * 1.15 * math.cos(a), y + 115 * s + r * math.sin(a)))
        self.blob(pts)
        for i in range(fruit):
            a = 2 * math.pi * i / max(fruit, 1) + .5
            self.circle(x + 30 * s * math.cos(a), y + 115 * s + 26 * s * math.sin(a), 7 * s, w=THIN)

    def palm(self, x, y, s=1, lean=12):
        top = (x + lean * s, y + 150 * s)
        self.tube([(x, y), (x + lean * .3 * s, y + 80 * s), top], 14 * s)
        for i in range(4):
            yy = y + (30 + i * 30) * s
            xx = x + lean * s * (yy - y) / (150 * s) * .6
            self.line(xx - 7 * s, yy, xx + 7 * s, yy + 3 * s)
        for ang in (160, 125, 85, 50, 15, 200, -20):
            a = math.radians(ang); L = 70 * s
            tip = (top[0] + L * math.cos(a), top[1] + L * math.sin(a) - 20 * s)
            mid = (top[0] + L * .5 * math.cos(a), top[1] + L * .5 * math.sin(a) + 12 * s)
            nx, ny = -math.sin(a) * 10 * s, math.cos(a) * 10 * s
            self.blob([top, (mid[0] + nx, mid[1] + ny), tip, (mid[0] - nx * .2, mid[1] - ny * .2)], w=THIN + .4)

    def bush(self, x, y, s=1):
        self.blob([(x - 45 * s, y), (x - 50 * s, y + 25 * s), (x - 25 * s, y + 48 * s), (x, y + 55 * s),
                   (x + 28 * s, y + 46 * s), (x + 50 * s, y + 24 * s), (x + 45 * s, y)])

    def rock(self, x, y, s=1):
        self.blob([(x - 20 * s, y), (x - 18 * s, y + 14 * s), (x + 2 * s, y + 22 * s), (x + 20 * s, y + 12 * s), (x + 22 * s, y)])

    def rainbow(self, cx, cy, r, bands=5, bw=16):
        for i in range(bands):
            rr = r - i * bw
            self.c.setLineWidth(LW); self.c.setFillColor(white)
            p = self.path(); p.moveTo(cx - rr, cy); p.arcTo(cx - rr, cy - rr, cx + rr, cy + rr, 180, -180)
            p.lineTo(cx + rr - bw, cy); p.arcTo(cx - rr + bw, cy - rr + bw, cx + rr - bw, cy + rr - bw, 0, 180)
            p.close(); self.c.drawPath(p, stroke=1, fill=1)

    def house(self, x, y, w=110, h=90, door=True, window=True, stairs=False):
        self.rect(x, y, w, h)
        self.rect(x - 6, y + h, w + 12, 10)
        if door:
            p = self.path(); p.moveTo(x + w * .38, y); p.lineTo(x + w * .38, y + h * .45)
            p.curveTo(x + w * .38, y + h * .62, x + w * .62, y + h * .62, x + w * .62, y + h * .45)
            p.lineTo(x + w * .62, y); self.draw(p, fill=True, w=THIN + .5)
        if window:
            self.rect(x + w * .72, y + h * .55, w * .18, h * .2, w=THIN + .5)
            self.rect(x + w * .1, y + h * .55, w * .18, h * .2, w=THIN + .5)

    def tent(self, x, y, w=150, h=100):
        self.poly([(x, y), (x + w / 2, y + h), (x + w, y)])
        self.poly([(x + w * .38, y), (x + w / 2, y + h * .55), (x + w * .62, y)], w=THIN + .5)
        self.line(x + w / 2, y + h, x + w / 2, y + h + 14)

    def bricks(self, x, y, w, h, bw=40, bh=20):
        self.rect(x, y, w, h)
        rows = int(h // bh)
        self.c.saveState(); p = self.path(); p.rect(x, y, w, h); self.c.clipPath(p, stroke=0, fill=0)
        for r in range(1, rows + 1):
            self.line(x, y + r * bh, x + w, y + r * bh)
        for r in range(rows + 1):
            off = (bw / 2) * (r % 2)
            xx = x + off
            while xx < x + w:
                self.line(xx, y + r * bh, xx, y + min((r + 1) * bh, h))
                xx += bw
        self.c.restoreState()
        self.rect(x, y, w, h, fill=False)

    # ---------- things ----------
    def boat(self, x, y, s=1, sail=True, w=220):
        W = w * s
        p = self.path(); p.moveTo(x - W / 2, y + 40 * s)
        p.curveTo(x - W / 2 + 20 * s, y, x - W / 4, y - 8 * s, x, y - 8 * s)
        p.curveTo(x + W / 4, y - 8 * s, x + W / 2 - 20 * s, y, x + W / 2, y + 40 * s)
        p.close(); self.draw(p)
        self.line(x - W / 2 + 14 * s, y + 24 * s, x + W / 2 - 14 * s, y + 24 * s)
        if sail:
            self.rect(x - 3 * s, y + 40 * s, 6 * s, 150 * s)
            self.blob([(x + 6 * s, y + 70 * s), (x + 75 * s, y + 76 * s), (x + 60 * s, y + 130 * s), (x + 6 * s, y + 182 * s)])

    def basket(self, x, y, w=70, h=40, handle=False):
        p = self.path(); p.moveTo(x - w / 2, y + h)
        p.curveTo(x - w / 2, y + h * .2, x - w * .35, y, x, y)
        p.curveTo(x + w * .35, y, x + w / 2, y + h * .2, x + w / 2, y + h); p.close(); self.draw(p)
        self.ellipse(x, y + h, w / 2, h * .15)
        for i in (.35, .65): self.curve([(x - w / 2 * .95, y + h * i), (x, y + h * i - 4), (x + w / 2 * .95, y + h * i)])
        for f in (-.25, 0, .25): self.line(x + w * f, y + 2, x + w * f * 1.1, y + h * .85)
        if handle:
            self.arc(x, y + h, w * .4, 0, 180, w=LW)

    def loaf(self, x, y, s=1):
        self.blob([(x - 18 * s, y), (x - 20 * s, y + 10 * s), (x, y + 17 * s), (x + 20 * s, y + 10 * s), (x + 18 * s, y)])
        for d in (-8, 0, 8): self.line(x + d * s - 3 * s, y + 6 * s, x + d * s + 3 * s, y + 12 * s)

    def tablets(self, x, y, s=1):
        for dx in (-34, 34):
            p = self.path(); bx = x + dx * s - 30 * s
            p.moveTo(bx, y); p.lineTo(bx, y + 70 * s)
            p.curveTo(bx, y + 100 * s, bx + 60 * s, y + 100 * s, bx + 60 * s, y + 70 * s)
            p.lineTo(bx + 60 * s, y); p.close(); self.draw(p)
            for i in range(5):
                yy = y + (14 + i * 14) * s
                if i == 0: self.line(bx + 22 * s, yy + 2 * s, bx + 38 * s, yy + 2 * s)
                else: self.line(bx + 12 * s, yy, bx + 48 * s, yy)

    def trumpet(self, x, y, s=1, flip=False):
        d = -1 if flip else 1
        self.poly([(x, y), (x + d * 70 * s, y + 16 * s), (x + d * 88 * s, y + 34 * s),
                   (x + d * 94 * s, y + 6 * s), (x + d * 72 * s, y + 6 * s), (x, y - 6 * s)])

    def manger(self, x, y, w=120):
        self.poly([(x - w / 2, y + 50), (x + w / 2, y + 50), (x + w / 2 - 15, y + 15), (x - w / 2 + 15, y + 15)])
        self.tube([(x - w / 2 + 10, y + 40), (x - w / 2 + 2, y)], 6, False)
        self.tube([(x + w / 2 - 10, y + 40), (x + w / 2 - 2, y)], 6, False)
        for i in range(9):
            xx = x - w / 2 + 8 + i * (w - 16) / 8
            self.line(xx, y + 50, xx + (6 if i % 2 else -6), y + 64)

    def bed(self, x, y, w=170):
        for lx in (x + 6, x + w - 14): self.rect(lx, y - 26, 10, 30, w=THIN + .4)
        self.rect(x, y, w, 40, r=6)
        self.rect(x - 8, y - 26, 14, 96, r=4)

    def lamp(self, x, y, s=1):
        self.blob([(x - 22 * s, y + 8 * s), (x - 14 * s, y), (x + 14 * s, y), (x + 24 * s, y + 8 * s), (x + 30 * s, y + 14 * s), (x, y + 16 * s)])
        self.blob([(x + 30 * s, y + 16 * s), (x + 26 * s, y + 30 * s), (x + 33 * s, y + 46 * s), (x + 38 * s, y + 30 * s)], w=THIN + .4)

    def cup(self, x, y, s=1):
        self.poly([(x - 16 * s, y + 40 * s), (x + 16 * s, y + 40 * s), (x + 10 * s, y + 18 * s), (x - 10 * s, y + 18 * s)])
        self.rect(x - 3 * s, y + 4 * s, 6 * s, 14 * s, w=THIN + .4)
        self.ellipse(x, y + 3 * s, 12 * s, 4 * s, w=THIN + .4)

    def coin(self, x, y, r=9):
        self.circle(x, y, r, w=THIN + .4); self.circle(x, y, r * .55, fill=False, w=THIN - .4)

    def chest(self, x, y, s=1):
        self.rect(x - 28 * s, y, 56 * s, 32 * s, r=3 * s)
        self.blob([(x - 28 * s, y + 32 * s), (x - 24 * s, y + 46 * s), (x, y + 51 * s), (x + 24 * s, y + 46 * s), (x + 28 * s, y + 32 * s)])
        self.rect(x - 6 * s, y + 24 * s, 12 * s, 14 * s, w=THIN)

    def jar(self, x, y, s=1):
        self.blob([(x - 12 * s, y), (x - 20 * s, y + 22 * s), (x - 10 * s, y + 38 * s), (x + 10 * s, y + 38 * s), (x + 20 * s, y + 22 * s), (x + 12 * s, y)])
        self.rect(x - 8 * s, y + 36 * s, 16 * s, 10 * s, w=THIN + .4)

    def sack(self, x, y, s=1):
        self.blob([(x - 24 * s, y), (x - 28 * s, y + 30 * s), (x - 10 * s, y + 48 * s), (x, y + 56 * s), (x + 10 * s, y + 48 * s), (x + 28 * s, y + 30 * s), (x + 24 * s, y)])
        self.curve([(x - 10 * s, y + 46 * s), (x, y + 42 * s), (x + 10 * s, y + 46 * s)])

    def wheat(self, x, y, s=1, h=90, lean=0):
        self.curve([(x, y), (x + lean * .5, y + h * .6 * s), (x + lean, y + h * s)], w=THIN + .4)
        tx, ty = x + lean, y + h * s
        for i in range(4):
            yy = ty - i * 10 * s
            self.ellipse(tx - 6 * s, yy, 4 * s, 7 * s, w=THIN)
            self.ellipse(tx + 6 * s, yy, 4 * s, 7 * s, w=THIN)
        self.ellipse(tx, ty + 9 * s, 4 * s, 7 * s, w=THIN)

    def reeds(self, x, y, s=1, n=5):
        for i in range(n):
            xx = x + i * 12 * s; hh = (70 + (i * 17) % 30) * s
            self.blob([(xx - 4 * s, y), (xx - 1 * s, y + hh * .7), (xx + 2 * s, y + hh), (xx + 4 * s, y)], w=THIN + .4)
            if i % 2 == 0:
                self.rect(xx - 3 * s, y + hh * .8, 8 * s, 22 * s, r=4 * s, w=THIN + .4)

    def pyramid(self, x, y, w=200, h=140):
        self.poly([(x - w / 2, y), (x, y + h), (x + w / 2, y)])
        self.line(x, y + h, x + w * .12, y, w=THIN)
        for i in range(1, 5):
            yy = y + h * i / 5
            half = (w / 2) * (1 - i / 5)
            self.line(x - half, yy, x + half, yy, w=THIN - .5)

    def cross(self, x, y, s=1):
        self.rect(x - 6 * s, y, 12 * s, 110 * s)
        self.rect(x - 34 * s, y + 70 * s, 68 * s, 12 * s)

    def heart(self, x, y, s=1):
        p = self.path(); p.moveTo(x, y)
        p.curveTo(x - 30 * s, y + 20 * s, x - 22 * s, y + 46 * s, x, y + 32 * s)
        p.curveTo(x + 22 * s, y + 46 * s, x + 30 * s, y + 20 * s, x, y); p.close(); self.draw(p)

    def sling(self, x, y, s=1):
        self.curve([(x, y), (x + 10 * s, y + 40 * s), (x + 30 * s, y + 70 * s)], w=THIN + .4)
        self.curve([(x, y), (x - 10 * s, y + 40 * s), (x + 22 * s, y + 70 * s)], w=THIN + .4)
        self.ellipse(x + 26 * s, y + 72 * s, 9 * s, 6 * s, w=THIN + .4)

    def fire(self, x, y, s=1):
        self.blob([(x - 40 * s, y), (x - 46 * s, y + 40 * s), (x - 28 * s, y + 30 * s), (x - 22 * s, y + 80 * s),
                   (x - 6 * s, y + 52 * s), (x + 4 * s, y + 104 * s), (x + 16 * s, y + 56 * s), (x + 30 * s, y + 82 * s),
                   (x + 32 * s, y + 34 * s), (x + 46 * s, y + 44 * s), (x + 40 * s, y)])
        self.blob([(x - 18 * s, y + 10 * s), (x - 16 * s, y + 38 * s), (x - 4 * s, y + 30 * s), (x + 4 * s, y + 60 * s),
                   (x + 12 * s, y + 32 * s), (x + 20 * s, y + 40 * s), (x + 18 * s, y + 10 * s)], w=THIN + .4)

    def coat(self, x, y, s=1, stripes=7):
        """Joseph's coat laid flat: a robe shape with colorful stripes."""
        pts = [(x - 60 * s, y), (x - 48 * s, y + 140 * s), (x - 90 * s, y + 120 * s), (x - 100 * s, y + 140 * s),
               (x - 50 * s, y + 175 * s), (x - 16 * s, y + 180 * s), (x, y + 165 * s), (x + 16 * s, y + 180 * s),
               (x + 50 * s, y + 175 * s), (x + 100 * s, y + 140 * s), (x + 90 * s, y + 120 * s), (x + 48 * s, y + 140 * s),
               (x + 60 * s, y)]
        self.poly(pts)
        self.c.saveState(); p = self.path(); p.moveTo(*pts[0])
        for q in pts[1:]: p.lineTo(*q)
        p.close(); self.c.clipPath(p, stroke=0, fill=0)
        for i in range(1, stripes):
            yy = y + i * 180 * s / stripes
            self.curve([(x - 110 * s, yy), (x - 40 * s, yy + 8 * s), (x + 40 * s, yy - 8 * s), (x + 110 * s, yy)], w=THIN + .4)
        self.c.restoreState()
        self.poly(pts, fill=False)

    # ---------- people ----------
    def person(self, x, y, s=1.0, arms="down", beard=False, hair="short", head="none", child=False,
               robe="plain", hold=None, eyes="open", mouth="smile", belt=True, wings=False, feet=True, flip=False):
        """Friendly front-facing figure; (x, y) is between the feet."""
        k = s * (0.78 if child else 1.0)
        hr = (25 if child else 22) * s                     # head radius
        sh = y + (78 if child else 96) * k                   # shoulder height
        hy = sh + hr * 0.95                                  # head center
        bw = (30 if child else 34) * k                       # half width at hem
        if wings:
            for d in (-1, 1):
                self.blob([(x + d * 10 * k, sh - 10 * k), (x + d * 70 * k, sh + 30 * k), (x + d * 95 * k, sh + 70 * k),
                           (x + d * 60 * k, sh + 20 * k), (x + d * 80 * k, sh - 20 * k), (x + d * 40 * k, sh - 40 * k)])
        if hair == "long":
            self.blob([(x - hr * 1.05, hy - hr * 1.6), (x - hr * 1.2, hy), (x, hy + hr * 1.12), (x + hr * 1.2, hy), (x + hr * 1.05, hy - hr * 1.6)])
        if head == "cloth":
            self.blob([(x - hr * 1.25, hy - hr * 1.7), (x - hr * 1.25, hy + hr * .2), (x, hy + hr * 1.3), (x + hr * 1.25, hy + hr * .2), (x + hr * 1.25, hy - hr * 1.7)])
        if head == "veil":
            self.blob([(x - hr * 1.3, sh - 30 * k), (x - hr * 1.3, hy + hr * .2), (x, hy + hr * 1.35), (x + hr * 1.3, hy + hr * .2), (x + hr * 1.3, sh - 30 * k)])
        if feet:
            self.ellipse(x - 12 * k, y + 3 * k, 11 * k, 6 * k, w=THIN + .4)
            self.ellipse(x + 12 * k, y + 3 * k, 11 * k, 6 * k, w=THIN + .4)
        # robe
        p = self.path(); p.moveTo(x - bw, y + 6 * k)
        p.curveTo(x - bw * .9, sh - 40 * k, x - 22 * k, sh - 6 * k, x - 16 * k, sh)
        p.lineTo(x + 16 * k, sh); p.curveTo(x + 22 * k, sh - 6 * k, x + bw * .9, sh - 40 * k, x + bw, y + 6 * k)
        p.curveTo(x + bw * .4, y + 1 * k, x - bw * .4, y + 1 * k, x - bw, y + 6 * k); p.close(); self.draw(p)
        if belt:
            by = y + (40 if child else 52) * k
            self.curve([(x - bw * .78, by), (x, by - 4 * k), (x + bw * .78, by)], w=THIN + .4)
            self.curve([(x - bw * .76, by + 7 * k), (x, by + 3 * k), (x + bw * .76, by + 7 * k)], w=THIN + .4)
        if robe == "stripes":
            for f in (-.45, .45):
                self.curve([(x + f * 22 * k, sh - 2 * k), (x + f * bw * 1.02, y + 8 * k)], w=THIN)
        if robe == "v":
            self.lines([(x - 9 * k, sh), (x, sh - 16 * k), (x + 9 * k, sh)])
        if robe == "armor":
            self.rect(x - 24 * k, sh - 60 * k, 48 * k, 56 * k, r=8 * k)
            for i in range(3): self.line(x - 20 * k, sh - 18 * k - i * 14 * k, x + 20 * k, sh - 18 * k - i * 14 * k)
        # arms
        L = (40 if child else 50) * k; aw = 12 * k
        lS, rS = (x - 18 * k, sh - 6 * k), (x + 18 * k, sh - 6 * k)
        def arm(S, d, kind):
            if kind == "down": pts = [S, (S[0] + d * 12 * k, S[1] - L * .55), (S[0] + d * 10 * k, S[1] - L)]
            elif kind == "up": pts = [S, (S[0] + d * 20 * k, S[1] + L * .5), (S[0] + d * 26 * k, S[1] + L * 1.0)]
            elif kind == "out": pts = [S, (S[0] + d * L * .55, S[1] - 14 * k), (S[0] + d * L * 1.05, S[1] - 6 * k)]
            elif kind == "wide": pts = [S, (S[0] + d * L * .6, S[1] + 4 * k), (S[0] + d * L * 1.1, S[1] + 18 * k)]
            elif kind == "front": pts = [S, (S[0] + d * 8 * k, S[1] - L * .55), (S[0] - d * 8 * k, S[1] - L * .6)]
            elif kind == "pray": pts = [S, (S[0] + d * 10 * k, S[1] - L * .55), (x + d * 3 * k, S[1] - L * .35)]
            else: pts = kind(S, d)
            self.tube(pts, aw)
            self.circle(pts[-1][0], pts[-1][1], aw * .62, w=THIN + .4)
            return pts[-1]
        kinds = arms if isinstance(arms, tuple) else (arms, arms)
        hands = (arm(lS, -1, kinds[0]), arm(rS, 1, kinds[1]))
        # head
        self.circle(x, hy, hr)
        if head == "cloth" or head == "veil":
            self.curve([(x - hr * 1.02, hy + hr * .35), (x, hy + hr * .7), (x + hr * 1.02, hy + hr * .35)], w=THIN + .6)
            self.c.setFillColor(white)
            p = self.path(); p.moveTo(x - hr * 1.1, hy + hr * .32)
            p.curveTo(x - hr * 1.1, hy + hr * 1.55, x + hr * 1.1, hy + hr * 1.55, x + hr * 1.1, hy + hr * .32)
            p.curveTo(x + hr * .5, hy + hr * .62, x - hr * .5, hy + hr * .62, x - hr * 1.1, hy + hr * .32); p.close(); self.draw(p)
            self.line(x - hr * 1.12, hy + hr * .5, x + hr * 1.12, hy + hr * .5, w=THIN + .6)
        elif head == "crown":
            pts = [(x - hr * .9, hy + hr * .55), (x - hr * .95, hy + hr * 1.5), (x - hr * .5, hy + hr * 1.05), (x, hy + hr * 1.65),
                   (x + hr * .5, hy + hr * 1.05), (x + hr * .95, hy + hr * 1.5), (x + hr * .9, hy + hr * .55)]
            self.poly(pts)
        elif head == "helmet":
            p = self.path(); p.moveTo(x - hr * 1.12, hy + hr * .15)
            p.curveTo(x - hr * 1.12, hy + hr * 1.5, x + hr * 1.12, hy + hr * 1.5, x + hr * 1.12, hy + hr * .15); p.close(); self.draw(p)
            self.blob([(x - hr * .2, hy + hr * 1.08), (x - hr * .5, hy + hr * 1.9), (x, hy + hr * 2.1), (x + hr * .5, hy + hr * 1.9), (x + hr * .2, hy + hr * 1.08)], w=THIN + .4)
        elif hair == "short":
            p = self.path(); p.moveTo(x - hr * 1.02, hy + hr * .1)
            p.curveTo(x - hr * 1.15, hy + hr * 1.4, x + hr * 1.15, hy + hr * 1.4, x + hr * 1.02, hy + hr * .1)
            p.curveTo(x + hr * .6, hy + hr * .55, x - hr * .2, hy + hr * .75, x - hr * 1.02, hy + hr * .1); p.close(); self.draw(p)
        elif hair == "long":
            p = self.path(); p.moveTo(x - hr * 1.02, hy)
            p.curveTo(x - hr * 1.1, hy + hr * 1.4, x + hr * 1.1, hy + hr * 1.4, x + hr * 1.02, hy)
            p.curveTo(x + hr * .4, hy + hr * .7, x - hr * .4, hy + hr * .7, x - hr * 1.02, hy); p.close(); self.draw(p)
        elif hair == "bald":
            self.arc(x - hr * .95, hy, hr * .25, 90, 270); self.arc(x + hr * .95, hy, hr * .25, -90, 90)
        # face
        if beard:
            self.blob([(x - hr * .95, hy - hr * .05), (x - hr * .8, hy - hr * .9), (x, hy - hr * 1.45), (x + hr * .8, hy - hr * .9), (x + hr * .95, hy - hr * .05),
                       (x + hr * .5, hy - hr * .45), (x, hy - hr * .35), (x - hr * .5, hy - hr * .45)])
        ey = hy + hr * .08
        if eyes == "closed":
            self.arc(x - hr * .38, ey + 2, hr * .17, 200, 340); self.arc(x + hr * .38, ey + 2, hr * .17, 200, 340)
        else:
            self.dot(x - hr * .38, ey, hr * .1 + .8); self.dot(x + hr * .38, ey, hr * .1 + .8)
        if mouth == "smile":
            self.arc(x, hy - hr * .12, hr * .38, 215, 325)
        elif mouth == "open":
            self.ellipse(x, hy - hr * .42, hr * .17, hr * .2, w=THIN)
        elif mouth == "sad":
            self.arc(x, hy - hr * .7, hr * .3, 40, 140)
        return {"head": (x, hy, hr), "hands": hands, "shoulder": sh}

    def baby(self, x, y, s=1):
        """Swaddled baby lying down, head to the left."""
        self.blob([(x - 30 * s, y), (x - 34 * s, y + 18 * s), (x, y + 24 * s), (x + 40 * s, y + 18 * s), (x + 46 * s, y + 6 * s), (x + 36 * s, y - 4 * s)])
        for d in (0, 14, 28): self.curve([(x + d * s - 6 * s, y + 1 * s), (x + d * s, y + 12 * s), (x + d * s - 4 * s, y + 22 * s)])
        self.circle(x - 42 * s, y + 13 * s, 16 * s)
        self.arc(x - 44 * s, y + 15 * s, 3.5 * s, 200, 340); self.arc(x - 36 * s, y + 15 * s, 3.5 * s, 200, 340)
        self.arc(x - 40 * s, y + 8 * s, 5 * s, 210, 330)

    # ---------- animals ----------
    def sheep(self, x, y, s=1, flip=False):
        d = -1 if flip else 1
        for lx in (-22, -8, 10, 24): self.tube([(x + lx * s, y + 20 * s), (x + lx * s, y)], 7 * s, False)
        pts = []
        for i in range(14):
            a = 2 * math.pi * i / 14
            r = 1.0 if i % 2 == 0 else .82
            pts.append((x + 40 * s * r * math.cos(a), y + 36 * s + 24 * s * r * math.sin(a)))
        self.blob(pts)
        hx = x + d * 42 * s; hy = y + 46 * s
        self.ellipse(hx + d * 4 * s, hy - 4 * s, 13 * s, 16 * s)
        self.ellipse(hx - d * 9 * s, hy + 6 * s, 9 * s, 5 * s, w=THIN + .4)
        self.dot(hx + d * 7 * s, hy, 2.2 * s)

    def lion(self, x, y, s=1, flip=False, sleepy=False):
        d = -1 if flip else 1
        self.tube([(x - d * 50 * s, y + 40 * s), (x - d * 72 * s, y + 60 * s), (x - d * 74 * s, y + 80 * s)], 7 * s)
        self.circle(x - d * 74 * s, y + 84 * s, 8 * s, w=THIN + .4)
        for lx in (-38, -20, 22, 40): self.tube([(x + lx * s, y + 30 * s), (x + lx * s, y + 2 * s)], 12 * s, False)
        self.ellipse(x, y + 36 * s, 58 * s, 28 * s)
        hx, hy = x + d * 52 * s, y + 66 * s
        pts = []
        for i in range(16):
            a = 2 * math.pi * i / 16
            r = 38 if i % 2 == 0 else 30
            pts.append((hx + r * s * math.cos(a), hy + r * s * math.sin(a)))
        self.poly(pts)
        self.circle(hx, hy, 22 * s)
        for ex in (-16, 16): self.circle(hx + ex * s, hy + 18 * s, 6 * s, w=THIN + .4)
        if sleepy:
            self.arc(hx - 8 * s, hy + 4 * s, 4 * s, 200, 340); self.arc(hx + 8 * s, hy + 4 * s, 4 * s, 200, 340)
        else:
            self.dot(hx - 8 * s, hy + 4 * s, 2.4 * s); self.dot(hx + 8 * s, hy + 4 * s, 2.4 * s)
        self.poly([(hx - 5 * s, hy - 4 * s), (hx + 5 * s, hy - 4 * s), (hx, hy - 9 * s)], w=THIN)
        self.arc(hx - 4 * s, hy - 10 * s, 4 * s, 200, 340); self.arc(hx + 4 * s, hy - 10 * s, 4 * s, 200, 340)

    def bird(self, x, y, s=1, flip=False, branch=False, raven=False):
        d = -1 if flip else 1
        self.blob([(x - d * 22 * s, y + 4 * s), (x - d * 30 * s, y + 10 * s), (x - d * 10 * s, y + 14 * s), (x + d * 10 * s, y + 16 * s),
                   (x + d * 18 * s, y + 8 * s), (x + d * 6 * s, y)])
        self.blob([(x - d * 6 * s, y + 12 * s), (x - d * 26 * s, y + 38 * s), (x + d * 4 * s, y + 30 * s), (x + d * 6 * s, y + 14 * s)], w=THIN + .4)
        self.circle(x + d * 18 * s, y + 18 * s, 8 * s, w=THIN + .4)
        self.poly([(x + d * 25 * s, y + 20 * s), (x + d * 34 * s, y + 16 * s), (x + d * 25 * s, y + 14 * s)], w=THIN)
        self.dot(x + d * 20 * s, y + 20 * s, 1.6 * s)
        if branch:
            self.curve([(x + d * 32 * s, y + 16 * s), (x + d * 44 * s, y + 10 * s), (x + d * 54 * s, y + 12 * s)], w=THIN)
            for t in (40, 50): self.blob([(x + d * t * s, y + 11 * s), (x + d * (t + 4) * s, y + 20 * s), (x + d * (t + 8) * s, y + 12 * s)], w=THIN - .2)

    def fish(self, x, y, s=1, flip=False):
        d = -1 if flip else 1
        self.poly([(x - d * 22 * s, y), (x - d * 38 * s, y + 12 * s), (x - d * 38 * s, y - 12 * s)], w=THIN + .4)
        self.blob([(x - d * 26 * s, y), (x - d * 4 * s, y + 14 * s), (x + d * 20 * s, y + 8 * s), (x + d * 28 * s, y), (x + d * 20 * s, y - 8 * s), (x - d * 4 * s, y - 14 * s)], w=THIN + .4)
        self.dot(x + d * 16 * s, y + 3 * s, 1.8 * s)
        self.arc(x + d * 4 * s, y, 9 * s, 120 if d > 0 else -60, 240 if d > 0 else 60, w=THIN - .4)

    def bigfish(self, x, y, s=1):
        self.poly([(x - 150 * s, y + 20 * s), (x - 220 * s, y + 80 * s), (x - 200 * s, y + 20 * s), (x - 225 * s, y - 40 * s)])
        self.blob([(x - 160 * s, y + 20 * s), (x - 90 * s, y + 85 * s), (x + 30 * s, y + 100 * s), (x + 120 * s, y + 70 * s),
                   (x + 165 * s, y + 20 * s), (x + 120 * s, y - 30 * s), (x, y - 45 * s), (x - 110 * s, y - 20 * s)])
        self.curve([(x + 160 * s, y + 18 * s), (x + 110 * s, y + 6 * s), (x + 60 * s, y + 10 * s)], w=LW)
        self.circle(x + 95 * s, y + 52 * s, 12 * s, w=THIN + .4); self.dot(x + 98 * s, y + 52 * s, 4 * s)
        self.blob([(x - 10 * s, y + 20 * s), (x - 40 * s, y - 10 * s), (x + 20 * s, y + 4 * s)], w=THIN + .4)
        for i in range(4): self.arc(x - 70 * s + i * 30 * s, y + 40 * s, 14 * s, 200, 340, w=THIN - .2)

    def camel(self, x, y, s=1, flip=False, load=True):
        d = -1 if flip else 1
        for lx in (-36, -24, 26, 38): self.tube([(x + lx * s * d, y + 50 * s), (x + lx * s * d, y)], 9 * s, False)
        self.blob([(x - d * 55 * s, y + 52 * s), (x - d * 40 * s, y + 90 * s), (x - d * 20 * s, y + 112 * s), (x, y + 92 * s),
                   (x + d * 22 * s, y + 110 * s), (x + d * 44 * s, y + 88 * s), (x + d * 55 * s, y + 52 * s)])
        self.tube([(x + d * 48 * s, y + 70 * s), (x + d * 70 * s, y + 100 * s), (x + d * 74 * s, y + 130 * s)], 16 * s)
        self.ellipse(x + d * 86 * s, y + 134 * s, 20 * s, 11 * s)
        self.dot(x + d * 86 * s, y + 138 * s, 2.2 * s)
        self.ellipse(x + d * 72 * s, y + 144 * s, 4 * s, 6 * s, w=THIN)
        if load:
            self.rect(x - 22 * s, y + 92 * s, 44 * s, 16 * s, r=4 * s, w=THIN + .4)

    def donkey(self, x, y, s=1, flip=False):
        d = -1 if flip else 1
        for lx in (-30, -18, 22, 34): self.tube([(x + lx * s * d, y + 34 * s), (x + lx * s * d, y)], 9 * s, False)
        self.tube([(x - d * 44 * s, y + 56 * s), (x - d * 58 * s, y + 30 * s)], 5 * s)
        self.ellipse(x, y + 52 * s, 48 * s, 24 * s)
        self.tube([(x + d * 34 * s, y + 60 * s), (x + d * 50 * s, y + 90 * s)], 22 * s, False)
        self.blob([(x + d * 40 * s, y + 96 * s), (x + d * 54 * s, y + 108 * s), (x + d * 80 * s, y + 86 * s), (x + d * 74 * s, y + 74 * s), (x + d * 52 * s, y + 80 * s)])
        for e in (0, 10): self.ellipse(x + d * (44 + e) * s, y + 120 * s, 5 * s, 15 * s, w=THIN + .4)
        self.dot(x + d * 58 * s, y + 96 * s, 2.2 * s)
        self.dot(x + d * 76 * s, y + 82 * s, 1.6 * s)

    def elephant(self, x, y, s=1, flip=False):
        d = -1 if flip else 1
        for lx in (-28, -10, 14, 30): self.tube([(x + lx * s * d, y + 30 * s), (x + lx * s * d, y)], 14 * s, False)
        self.ellipse(x, y + 46 * s, 46 * s, 32 * s)
        self.tube([(x + d * 52 * s, y + 50 * s), (x + d * 66 * s, y + 20 * s), (x + d * 74 * s, y + 10 * s)], 12 * s)
        self.circle(x + d * 46 * s, y + 62 * s, 24 * s)
        self.blob([(x + d * 30 * s, y + 76 * s), (x + d * 14 * s, y + 70 * s), (x + d * 12 * s, y + 46 * s), (x + d * 30 * s, y + 46 * s)])
        self.dot(x + d * 56 * s, y + 68 * s, 2.2 * s)

    def giraffe(self, x, y, s=1, flip=False):
        d = -1 if flip else 1
        for lx in (-18, -8, 12, 22): self.tube([(x + lx * s * d, y + 40 * s), (x + lx * s * d, y)], 7 * s, False)
        self.ellipse(x, y + 46 * s, 32 * s, 16 * s)
        self.tube([(x + d * 24 * s, y + 52 * s), (x + d * 34 * s, y + 130 * s)], 14 * s, False)
        self.ellipse(x + d * 44 * s, y + 136 * s, 16 * s, 9 * s)
        for o in (-4, 4): self.line(x + d * (34 + o) * s, y + 142 * s, x + d * (34 + o) * s, y + 152 * s)
        self.dot(x + d * 42 * s, y + 139 * s, 2 * s)
        for (sx, sy) in ((-10, 46), (10, 50), (28, 80), (31, 108), (0, 38)):
            self.circle(x + d * sx * s, y + sy * s, 4 * s, w=THIN - .2)

    def duck(self, x, y, s=1, flip=False):
        d = -1 if flip else 1
        self.blob([(x - d * 22 * s, y + 6 * s), (x - d * 26 * s, y + 18 * s), (x, y + 20 * s), (x + d * 16 * s, y + 14 * s), (x + d * 10 * s, y)])
        self.circle(x + d * 14 * s, y + 28 * s, 9 * s, w=THIN + .4)
        self.blob([(x + d * 21 * s, y + 27 * s), (x + d * 32 * s, y + 26 * s), (x + d * 22 * s, y + 22 * s)], w=THIN)
        self.dot(x + d * 16 * s, y + 31 * s, 1.6 * s)

    def snake(self, x, y, s=1):
        self.tube([(x - 60 * s, y), (x - 30 * s, y + 20 * s), (x, y), (x + 26 * s, y + 24 * s), (x + 40 * s, y + 60 * s), (x + 30 * s, y + 90 * s)], 12 * s)
        self.ellipse(x + 34 * s, y + 98 * s, 14 * s, 10 * s)
        self.dot(x + 38 * s, y + 101 * s, 2 * s)
        self.lines([(x + 46 * s, y + 96 * s), (x + 56 * s, y + 96 * s), (x + 60 * s, y + 100 * s)])

    def raven(self, x, y, s=1, flip=False, bread=True):
        self.bird(x, y, s, flip)
        d = -1 if flip else 1
        if bread: self.ellipse(x + d * 38 * s, y + 13 * s, 8 * s, 5 * s, w=THIN)

    def cow(self, x, y, s=1, flip=False):
        d = -1 if flip else 1
        for lx in (-30, -16, 20, 32): self.tube([(x + lx * s * d, y + 30 * s), (x + lx * s * d, y)], 9 * s, False)
        self.rect(x - 44 * s, y + 26 * s, 88 * s, 44 * s, r=18 * s)
        self.blob([(x - 10 * s, y + 50 * s), (x - 20 * s, y + 62 * s), (x + 4 * s, y + 66 * s), (x + 6 * s, y + 54 * s)], w=THIN)
        self.ellipse(x + d * 52 * s, y + 66 * s, 18 * s, 22 * s)
        self.ellipse(x + d * 54 * s, y + 52 * s, 13 * s, 8 * s, w=THIN + .4)
        for o in (-10, 10): self.dot(x + d * 52 * s + o * s * .6, y + 74 * s, 2 * s)
        for o in (-1, 1): self.lines([(x + d * 52 * s + o * 12 * s, y + 84 * s), (x + d * 52 * s + o * 20 * s, y + 94 * s)], w=LW)
