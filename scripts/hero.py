"""The title picture: the heroine under a cherry bough, and the name."""
import math
import os

from flora import BUD, NEAR, PETALS, blossom, bough, leaf
from lettering import ART, line, pixels
from pixel import Art, dither, edge, ellipse

W, H = 414, 268
HX, HY = 247, 6          # where the heroine sprite sits
DISC = (HX + 70, HY + 92, 90)

NAME = 'JAHSEH'
LINES = ['AI agents · local LLM inference', '0→1 products']


def load(name):
    """Read a text sprite; an optional first line '@ x y' is its offset."""
    with open(os.path.join(ART, name), encoding='utf-8') as fh:
        rows = fh.read().split('\n')
    dx = dy = 0
    if rows[0].startswith('@'):
        dx, dy = map(int, rows.pop(0)[1:].split())
    return {(x + dx, y + dy): ch for y, r in enumerate(rows) for x, ch in enumerate(r) if ch != '.'}


def disc(c, night):
    """Sun by day, moon by night: a flat circle that thins out towards the foot."""
    cx, cy, r = DISC
    for x, y in ellipse(cx, cy, r):
        fade = 1 - (y - cy - 8) / 78
        if fade >= 1 or dither(x, y) < fade:
            c.fill({(x, y)}, 'D')
    for x, y in ellipse(cx, cy, r):                 # lighter towards the upper left
        d = math.hypot(x - cx + 34, y - cy + 34)
        if d < 62 and dither(x, y) < (62 - d) / 34:
            c.fill({(x, y)}, 'C')
    if night:                                       # halo
        for x, y in ellipse(cx, cy, r + 16) - ellipse(cx, cy, r):
            d = math.hypot(x - cx, y - cy) - r
            if y < cy + 40 and dither(x, y) < .30 * (1 - d / 16) * min(1, (cy + 40 - y) / 60):
                c.fill({(x, y)}, 'D')


def upper_bough(c):
    d = math.radians
    bough(c, [(-8, 47), (18, 41), (46, 30), (78, 27), (104, 19), (132, 18)], 9, 3.5)
    bough(c, [(126, 18), (150, 12), (172, 14), (196, 8)], 3.4, 1.6)
    bough(c, [(60, 28), (74, 40), (94, 47), (112, 58)], 3.6, 1.6)
    bough(c, [(100, 20), (110, 9), (124, -6)], 3.6, 2.4)
    bough(c, [(24, 38), (32, 56), (28, 74)], 3.2, 1.4)
    for a in ((60, 28, 24, d(250)), (92, 46, 20, d(75)), (150, 13, 20, d(60)), (30, 62, 19, d(20)), (196, 8, 17, d(-25)), (14, 42, 20, d(120)), (118, 60, 17, d(35))):
        leaf(c, *a)
    # stems and buds
    for pts, (bx, by) in (([(112, 58), (118, 66), (119, 74)], (117, 73)), ([(172, 14), (176, 24), (175, 32)], (173, 31)), ([(28, 72), (33, 80), (32, 87)], (30, 86)),
                          ([(140, 16), (138, 28), (141, 37)], (139, 36))):
        c.line(pts, 'l')
        c.sprite(bx, by, BUD[::-1])
    for a in ((8, 22, 14, d(-70), .8, d(-30), True), (128, 2, 13, d(-20), .8, d(40), True), (184, 16, 9, d(-50), .75, d(20), True), (84, 50, 9, d(-100), .7, d(-40), True)):
        blossom(c, *a)
    for a in ((42, 21, 18, d(-84)), (82, 12, 16, d(-52)), (18, 53, 15, d(-110)), (100, 38, 15, d(-76)), (151, 17, 14, d(-96)), (64, 44, 12, d(-60)), (119, 26, 10, d(-90)),
              (42, 66, 9, d(-80)), (168, 5, 9, d(-70)), (201, 9, 8, d(-90))):
        blossom(c, *a)


def lower_bough(c):
    """The flowering branch in front of her; it closes the picture at the foot."""
    d = math.radians
    bough(c, [(424, 238), (396, 247), (366, 250), (330, 252), (296, 249), (262, 254), (232, 250), (204, 255), (176, 251), (152, 256)], 9, 1.4)
    bough(c, [(300, 250), (280, 240), (262, 238), (246, 230)], 3, 1.5)
    for a in ((232, 250, 22, d(150)), (262, 238, 19, d(235)), (324, 250, 20, d(70)), (384, 246, 21, d(100)), (206, 254, 17, d(190)), (284, 252, 19, d(100)), (404, 240, 18, d(-60)), (180, 252, 15, d(-40))):
        leaf(c, *a)
    for a in ((352, 257, 12, d(-20), .8, d(20), True), (300, 256, 12, d(-60), .8, d(-20), True), (404, 254, 13, d(-60), .8, d(30), True), (256, 252, 11, d(-30), .75, d(-10), True)):
        blossom(c, *a)
    for a in ((386, 246, 17, d(-80)), (326, 250, 16, d(-100)), (276, 249, 15, d(-64)), (412, 232, 14, d(-90)), (358, 243, 12, d(-70)), (302, 243, 11, d(-88)), (241, 243, 11, d(-96)),
              (218, 251, 9, d(-70)), (197, 255, 7, d(-90))):
        blossom(c, *a)
    for pts, (bx, by) in (([(246, 230), (240, 224), (239, 219)], (236, 214)), ([(170, 252), (164, 247), (162, 242)], (159, 237)), ([(152, 256), (147, 253), (143, 252)], (139, 247))):
        c.line(pts, 'l')
        c.sprite(bx, by, BUD)


def lettering(c):
    c.fill(pixels(NAME, 'name', 10, 156), 'A')
    for k, words in enumerate(LINES):
        line(c, words, 'lead', 13, 183 + 17 * k, 'B', 'left', 'K')


def compose(night=False):
    c = Art(W, H)
    disc(c, night)
    upper_bough(c)

    front = Art(W, H)
    lower_bough(front)
    foot = {}
    for x, y in front.g:
        foot[x] = max(foot.get(x, 0), y)
    girl = {(x + HX, y + HY): ch for (x, y), ch in load('heroine.txt').items()}
    for (x, y), ch in girl.items():
        if y < foot.get(x, H) - 5:                # nothing of her shows below the blossom
            c.fill({(x, y)}, ch)
    if night:                                    # rim of moonlight where dark hair meets the page
        cx, cy, r = DISC
        body = set(girl)
        rim = {p for p in edge(body) if girl[p] in '0123456t' and math.hypot(p[0] - cx, p[1] - cy) > r - 2}
        c.fill(rim, 'x')
    c.paste(front)

    c.act(lambda a, f: lettering(a), [(0, 1)])
    # she blinks; everything else that moves is petals
    lids = {(x + HX, y + HY): ch for (x, y), ch in load('heroine-blink.txt').items()}
    c.act(lambda a, f: a.g.update(lids if f else {}), [(0, 3.4), (1, .14), (0, 2.9), (1, .11), (0, .17), (1, .11), (0, 1.8)])
    for i, (x, y, k) in enumerate(((205, 66, 0), (152, 84, 1), (96, 95, 3), (60, 101, 6), (226, 206, 2), (118, 222, 0), (74, 232, 5), (30, 222, 3), (192, 224, 6), (100, 246, 1), (16, 247, 7), (232, 96, 7))):
        c.petal(PETALS[k], x, y, 15 + i * 7 % 6, i * 5.3 % 16)
    for i, (x, y, k) in enumerate(((222, 82, 0), (50, 238, 1), (134, 212, 2), (224, 172, 3))):
        c.petal(NEAR[k], x, y, 9 + i, i * 2.7)
    return c

