#!/usr/bin/env python3
"""Pixel-art generator for the profile README.

Every SVG in assets/ is drawn here on an integer grid and written out as plain
<path> rectangles, so nothing depends on fonts or external resources. One art
pixel is 2 CSS px at the README's native width.

    python3 scripts/build.py

Each file name carries a hash of its contents, and README.md is re-pointed at
the new names, so a change is never hidden behind a cached copy of the old
image. Standard library only.
"""
import hashlib
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, 'assets')
PX = 2

sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
import heroine  # noqa: E402  (the character sprite lives in its own module)

# Sweetie 16 (GrafxKid) plus three sakura pinks: q, h, i.
PAL = {
    'k': '#1a1c2c', 'p': '#5d275d', 'r': '#b13e53', 'o': '#ef7d57',
    'y': '#ffcd75', 'l': '#a7f070', 'g': '#38b764', 't': '#257179',
    'n': '#29366f', 'b': '#3b5dc9', 'a': '#41a6f6', 'c': '#73eff7',
    'w': '#f4f4f4', 's': '#94b0c2', 'd': '#566c86', 'm': '#333c57',
    'q': '#e8769a', 'h': '#f7b0c5', 'i': '#fde3ea',
}

# One window skin for the whole page, in both themes: the game brings its own light.
WIN, WIN_LIT = '#1b2150', '#2b3478'      # window fill, and its lighter band
EDGE, RIM = '#f4f1ea', '#090b1c'         # white inner border, dark outer rim
INK, SUB, DIM = '#f6f6fb', '#c3cbf2', '#98a2e2'   # text on a window: main, secondary, quiet
PLATE, PLATE_INK = '#f4f1ea', '#1b2150'  # inverted plate: names, headings, the selected choice
CUE = '#f6d27a'                          # lamp yellow: cursor and advance mark
RULE = '#37428f'

TITLE, BODY, LOGO = 'jersey15', 'departure', 'jersey25'
LEAD = 12  # line pitch of body text


# ── fonts ────────────────────────────────────────────────────────────────────
def _load_fonts():
    with open(os.path.join(HERE, 'glyphs.json'), encoding='utf-8') as fh:
        fonts = json.load(fh)
    for font in fonts.values():
        for ch, (adv, xo, w, rows) in list(font['g'].items()):
            bits = [[(int(r, 16) >> (w - 1 - i)) & 1 for i in range(w)]
                    for r in rows.split(',')]
            font['g'][ch] = (adv, xo, bits)
    return fonts


FONTS = _load_fonts()


def glyphs(s, font):
    table = FONTS[font]['g']
    return [table.get(ch) or table['?'] for ch in s]


def text_w(s, font):
    gs = glyphs(s, font)
    if not gs:
        return 0
    adv, xo, bits = gs[-1]
    return sum(g[0] for g in gs[:-1]) + xo + (len(bits[0]) if bits and bits[0] else adv)


def text_pts(s, font, x, y):
    """Pixels of `s` with the top of capital letters at row y."""
    f = FONTS[font]
    top = y - (f['base'] - f['cap'])
    pts = []
    for adv, xo, bits in glyphs(s, font):
        for j, row in enumerate(bits):
            for i, v in enumerate(row):
                if v:
                    pts.append((x + xo + i, top + j))
        x += adv
    return pts


def wrap(s, font, maxw):
    lines, cur = [], ''
    for word in s.split(' '):
        trial = (cur + ' ' + word).strip()
        if cur and text_w(trial, font) > maxw:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    if cur:
        lines.append(cur)
    return lines


# ── canvas ───────────────────────────────────────────────────────────────────
class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.g = [[None] * w for _ in range(h)]

    def px(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.g[y][x] = PAL.get(c, c)

    def clear(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.g[y][x] = None

    def rect(self, x, y, w, h, c):
        for j in range(y, y + h):
            for i in range(x, x + w):
                self.px(i, j, c)

    def pts(self, pts, c, dx=0, dy=0):
        for x, y in pts:
            self.px(x + dx, y + dy, c)

    def text(self, s, font, x, y, c):
        self.pts(text_pts(s, font, x, y), c)
        return x + text_w(s, font)

    def text_right(self, s, font, right, y, c):
        return self.text(s, font, right - text_w(s, font) + 1, y, c)

    def sprite(self, x, y, rows, cmap=None):
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch in '. ':
                    continue
                self.px(x + i, y + j, (cmap or {}).get(ch, ch))

    def dots(self, x0, x1, y, c, step=2):
        for x in range(x0, x1 + 1, step):
            self.px(x, y, c)

    def paths(self):
        """Merge pixels into rectangles, one <path> per colour."""
        by_colour, live = {}, {}
        for y in range(self.h):
            row, x, nxt = self.g[y], 0, {}
            while x < self.w:
                c = row[x]
                if c is None:
                    x += 1
                    continue
                x0 = x
                while x < self.w and row[x] == c:
                    x += 1
                key = (x0, x - x0, c)
                rec = live.get(key)
                if rec:
                    rec[3] += 1
                else:
                    rec = [x0, y, x - x0, 1]
                    by_colour.setdefault(c, []).append(rec)
                nxt[key] = rec
            live = nxt
        out = []
        for c, recs in by_colour.items():
            d = ''.join('M%d %dh%dv%dh-%dz' % (x, y, w, h, w) for x, y, w, h in recs)
            out.append('<path fill="%s" d="%s"/>' % (c, d))
        return ''.join(out)

    def svg(self):
        """Paint the most common colour as one flat backdrop, the rest on top."""
        count = {}
        for row in self.g:
            for c in row:
                if c is not None:
                    count[c] = count.get(c, 0) + 1
        if len(count) < 2:
            return self.paths()
        base = max(count, key=count.get)
        under, over = Canvas(self.w, self.h), Canvas(self.w, self.h)
        for y, row in enumerate(self.g):
            for x, c in enumerate(row):
                if c is not None:
                    under.g[y][x] = base
                    if c != base:
                        over.g[y][x] = c
        return under.paths() + over.paths()


# Stepped animations only: things blink, hop and drift a whole pixel at a time.
# Every one of them rests in its finished state, so with motion turned off the
# picture is simply complete and still.
ANIM = {
    'b': '@keyframes b{50%{opacity:0}}.b{animation:b 2s steps(1) infinite}',
    'n': '@keyframes n{50%{transform:translateX(2px)}}.n{animation:n .9s steps(1) infinite}',
    'f': '@keyframes f{to{transform:translate(90px,230px)}}.f{animation:f 14s steps(115) infinite}',
    'r': '@keyframes r{from{opacity:0}}.r{animation:r .02s linear both}',
    'e': '@keyframes e{0%,94%{opacity:0}95%,100%{opacity:1}}.e{opacity:0;animation:e 5.2s steps(1) infinite}',
}


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


WRITTEN = {}  # logical name -> hashed file name


def write(name, canvas, title, desc='', layers=()):
    """layers: (animation class or '', inline style, Canvas), drawn in order above the base."""
    used = sorted({cls for cls, _, _ in layers if cls})
    style = ''
    if used:
        style = '<style>%s@media (prefers-reduced-motion:reduce){*{animation:none!important}}</style>' % (
            ''.join(ANIM[k] for k in used))
    body = canvas.svg()
    for cls, inline, layer in layers:
        body += '<g%s%s>%s</g>' % (
            ' class="%s"' % cls if cls else '', ' style="%s"' % inline if inline else '', layer.paths())
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" '
           'viewBox="0 0 %d %d" shape-rendering="crispEdges" role="img" '
           'aria-labelledby="t%s"><title id="t">%s</title>%s%s%s</svg>\n') % (
        canvas.w * PX, canvas.h * PX, canvas.w, canvas.h,
        ' d' if desc else '', esc(title),
        '<desc id="d">%s</desc>' % esc(desc) if desc else '', style, body)
    fname = '%s.%s.svg' % (name, hashlib.sha1(svg.encode('utf-8')).hexdigest()[:8])
    WRITTEN[name] = fname
    with open(os.path.join(OUT, fname), 'w', encoding='utf-8') as fh:
        fh.write(svg)


def relink():
    """Point README.md at the files just written."""
    path = os.path.join(ROOT, 'README.md')
    with open(path, encoding='utf-8') as fh:
        text = fh.read()
    seen = set()

    def swap(m):
        if m.group(1) not in WRITTEN:
            raise SystemExit('README.md refers to %s, which this script does not draw' % m.group(0))
        seen.add(m.group(1))
        return './assets/' + WRITTEN[m.group(1)]

    text = re.sub(r'\./assets/([a-z0-9-]+)(?:\.[0-9a-f]{8})?\.svg', swap, text)
    with open(path, 'w', encoding='utf-8') as fh:
        fh.write(text)
    for name in sorted(set(WRITTEN) - seen):
        print('note: %s is drawn but README.md does not use it' % name)


class Rng:
    """Tiny LCG so the scene is identical on every run."""

    def __init__(self, seed):
        self.s = seed

    def next(self):
        self.s = (self.s * 1103515245 + 12345) & 0x7fffffff
        return self.s >> 8

    def range(self, a, b):
        return a + self.next() % (b - a + 1)

    def chance(self, p):
        return self.next() % 1000 < p * 1000

    def pick(self, seq):
        return seq[self.next() % len(seq)]


BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]


def dither(x, y):
    return (BAYER[y % 4][x % 4] + 0.5) / 16


def disc(cx, cy, r):
    lim = r * r + r * 0.8
    return [(cx + dx, cy + dy) for dy in range(-r, r + 1) for dx in range(-r, r + 1)
            if dx * dx + dy * dy <= lim]


# ── sakura ───────────────────────────────────────────────────────────────────
BLOSSOM = [  # marks a section
    '....hh.....',
    '...hhhh....',
    '.hhhqqhhhh.',
    'hhhqqrqqhhh',
    'hhqqrrrqqhh',
    '.hhqqrqqhh.',
    '..hqq.qqh..',
    '.hhhh.hhhh.',
    '.hhh...hhh.',
]

def branch(c, pts, w0, w1, col):
    """Polyline brush that tapers from w0 to w1."""
    segs = list(zip(pts, pts[1:]))
    total = sum(max(abs(bx - ax), abs(by - ay)) for (ax, ay), (bx, by) in segs)
    done = 0
    for (ax, ay), (bx, by) in segs:
        n = max(abs(bx - ax), abs(by - ay))
        for i in range(n + 1):
            t = (done + i) / float(total)
            w = int(round(w0 + (w1 - w0) * t))
            x = int(round(ax + (bx - ax) * i / float(n)))
            y = int(round(ay + (by - ay) * i / float(n)))
            c.rect(x - w // 2, y - w // 2, w, w, col)
        done += n


def puffs(c, clusters, rng):
    """Boughs of blossom: flattened puffs, pale on top, ragged at the rim."""
    for cx, cy, rx, ry in clusters:
        for y in range(cy - ry, cy + ry + 1):
            for x in range(cx - rx, cx + rx + 1):
                dx, dy = (x - cx) / (rx + 0.4), (y - cy) / (ry + 0.4)
                d = dx * dx + dy * dy
                if d > 1 or (d > 0.62 and rng.chance(0.4)):
                    continue
                v = dy * 0.9 + dx * 0.3 + (dither(x, y) - 0.5) * 0.7 + (rng.range(0, 100) - 50) / 250.0
                col = 'r' if v > 0.5 else 'h' if v < -0.2 else 'q'
                if col == 'h' and rng.chance(0.14):
                    col = 'i'
                c.px(x, y, col)
        for _ in range(rx):  # loose petals around the bough
            c.px(cx + rng.range(-rx - 2, rx + 2), cy + rng.range(-ry - 1, ry + 3), rng.pick(['h', 'q']))

# ── the window skin ──────────────────────────────────────────────────────────
def window(c, x, y, w, h, fill=WIN, edge=EDGE):
    """Dark rim, white border, flat fill; the four corner pixels are cut."""
    c.rect(x, y, w, h, RIM)
    c.rect(x + 1, y + 1, w - 2, h - 2, edge)
    c.rect(x + 2, y + 2, w - 4, h - 4, fill)
    for cx, cy in ((x, y), (x + w - 1, y), (x, y + h - 1), (x + w - 1, y + h - 1)):
        c.clear(cx, cy)
    for cx, cy in ((x + 1, y + 1), (x + w - 2, y + 1), (x + 1, y + h - 2), (x + w - 2, y + h - 2)):
        c.px(cx, cy, RIM)


def plate(c, x, y, w, h):
    """The inverted plate: white, with a dark rim."""
    window(c, x, y, w, h, PLATE, PLATE)


CURSOR = ['#....', '##...', '###..', '####.', '#####', '####.', '###..', '##...', '#....']
ADVANCE = ['#######', '.#####.', '..###..', '...#...']
HOLLOW = ['#....', '#.#..', '#..#.', '#...#', '#..#.', '#.#..', '#....']
ARROW = ['......##...', '.......##..', '###########', '###########', '.......##..', '......##...']


# ── hero: the game screen ────────────────────────────────────────────────────
NAME = 'JAHSEH'
LINE = 'AI agents · local LLM inference · 0→1 products'

SCENE = {
    'dark': dict(
        sky=[('#0c0e24', 0), ('#141940', 34), ('#212a68', 68), ('#35408e', 100), ('#5559aa', 128)],
        star=['#7f8bd0', '#7f8bd0', '#aab4ea', '#f2f2f7'], orb='#f5efd6', orb_shade='#d8cfb2', halo='#35408e',
        hill='#262c6b', town='#171b45', town_win=['#f6d27a', '#f6d27a', '#e9935c'], win_p=0.16,
        near='#0b0d22', road='#161a3e', rail=('#c9cfea', '#8d97c9', '#4a5391'), bark='#2a1a30', lamp=True),
    'light': dict(
        sky=[('#3b86de', 0), ('#5ba2ec', 34), ('#85c0f4', 68), ('#b3dbf9', 100), ('#e2f2fd', 128)],
        star=None, orb=None, orb_shade=None, halo=None,
        hill='#9cc1e4', town='#b9d3ec', town_win=['#eef6fd'], win_p=0.22,
        near='#587fae', road='#8a9bb8', rail=('#ffffff', '#d2deef', '#8aa3c6'), bark='#4a2f35', lamp=False),
}

CAT = [  # sits on the rail and watches the town
    '........w..w',
    '........wwww',
    '........wwkw',
    '..wwwwwwwww.',
    '.wwwwwwwww..',
    'w.wwwwwwww..',
    'ww.ww..www..',
]
CLOUD = ['......wwwwww..........', '...wwwwwwwwwww...ww...', '.wwwwwwwwwwwwwwwwwwww.', 'wwwwwwwwwwwwwwwwwwwwww',
         '.sssswwwwwwwwwwwssss..']
GIRL_X, GIRL_FOOT = 318, 166  # centre of her sprite, and the row it runs down to


def hero(theme):
    S = SCENE[theme]
    night = theme == 'dark'
    W, H, HORIZON = 414, 206, 126
    c = Canvas(W, H)
    layers = []
    rng = Rng(618)

    # sky: flat bands joined by ordered dithering
    bands = S['sky']
    for y in range(H):
        for x in range(W):
            col = bands[0][0]
            for cb, yb in bands[1:]:
                t = (y - (yb - 9)) / 18.0
                if t >= 1 or (t > 0 and dither(x, y) < t):
                    col = cb
            c.px(x, y, col)

    ox, oy = 122, 50
    if night:
        for _ in range(150):
            x, y = rng.range(2, W - 3), rng.range(2, 104)
            if (x - ox) ** 2 + (y - oy) ** 2 > 34 ** 2:
                c.px(x, y, rng.pick(S['star']))
        for i in range(6):
            x, y = rng.range(150, 260), rng.range(8, 78)
            c.px(x, y, '#f2f2f7')
            twinkle = Canvas(W, H)
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                twinkle.px(x + dx, y + dy, '#aab4ea')
            layers.append(('b', 'animation-duration:%.1fs;animation-delay:-%.1fs' % (2.4 + i * 0.7, i * 0.9), twinkle))
        for x, y in disc(ox, oy, 30):  # a dithered halo, then the moon
            d = ((x - ox) ** 2 + (y - oy) ** 2) ** 0.5
            if d > 21 and dither(x, y) < (31 - d) / 12.0:
                c.px(x, y, S['halo'])
        c.pts(disc(ox, oy, 21), S['orb'])
        for x, y in ((-9, -8), (-8, -8), (-9, -7), (-8, -7), (-7, -7), (7, 2), (8, 2), (8, 3), (7, 3), (5, 11),
                     (6, 11), (7, 11), (6, 12), (-12, 6), (-11, 6), (-11, 7), (-3, 3), (-2, 3), (-2, 4), (11, -6),
                     (12, -6), (12, -5), (1, -13), (2, -13), (2, -12), (-4, 14), (-3, 14)):
            c.px(ox + x, oy + y, S['orb_shade'])
    else:
        for x, y in ((92, 40), (206, 16), (150, 86), (16, 92)):
            c.sprite(x, y, CLOUD, {'w': '#ffffff', 's': '#d3e6f8'})

    # far hills, then the town below the slope
    for x in range(W):
        top = HORIZON - 9 - int(5 * math.sin(x / 37.0) + 3 * math.sin(x / 13.0 + 1))
        c.rect(x, top, 1, H - top, S['hill'])
    x = 0
    while x < W:
        w, h = rng.range(7, 15), rng.range(8, 22)
        top = HORIZON + 14 - h
        c.rect(x, top, w, H - top, S['town'])
        for j in range(top + 2, HORIZON + 16, 2):
            for i in range(x + 1, x + w - 1, 2):
                if rng.chance(S['win_p']):
                    c.px(i, j, rng.pick(S['town_win']))
        if rng.chance(0.25):
            c.rect(x + w // 2, top - rng.range(2, 5), 1, 5, S['town'])
        x += w + rng.pick([0, 0, 1, 2])
    for x in range(W):  # the dark edge of the slope
        top = HORIZON + 15 + int(2 * math.sin(x / 9.0) + 2 * math.sin(x / 23.0 + 2))
        c.rect(x, top, 1, H - top, S['near'])

    # guard rail
    hi, mid, lo = S['rail']
    ry = HORIZON + 10
    c.rect(0, ry + 17, W, H - ry - 17, S['road'])
    c.rect(0, ry + 17, W, 1, lo)
    for px in range(14, W, 46):
        c.rect(px, ry + 2, 3, 16, mid)
        c.rect(px + 2, ry + 2, 1, 16, lo)
    c.rect(0, ry, W, 1, hi)
    c.rect(0, ry + 1, W, 3, mid)
    c.rect(0, ry + 4, W, 1, lo)
    c.sprite(178, ry - 7, CAT, {'w': hi, 'k': S['near']})

    # street lamp
    lx = 58
    c.rect(lx, 74, 2, ry + 18 - 74, S['near'])
    c.rect(lx - 1, 72, 9, 2, S['near'])
    c.rect(lx + 4, 74, 5, 3, CUE if S['lamp'] else hi)
    if S['lamp']:
        for x, y in disc(lx + 6, 78, 15):
            d = ((x - lx - 6) ** 2 + (y - 78) ** 2) ** 0.5
            if y > 76 and dither(x, y) < (16 - d) / 22.0:
                c.px(x, y, CUE)

    # cherry: a trunk at the right edge, boughs across the top, a branch from the left
    bark = S['bark']
    puffs(c, [(396, 44, 16, 9), (372, 26, 20, 10), (336, 14, 22, 9), (296, 10, 18, 7), (258, 8, 16, 6),
              (404, 80, 10, 8), (388, 62, 12, 7), (222, 12, 12, 5)], rng)
    branch(c, [(408, H), (404, 120), (398, 84), (392, 56)], 9, 5, bark)
    branch(c, [(392, 56), (372, 36), (344, 22), (306, 16), (262, 12), (224, 14)], 4, 1, bark)
    branch(c, [(398, 84), (384, 70), (366, 64)], 3, 1, bark)
    branch(c, [(372, 36), (378, 18), (388, 6)], 3, 1, bark)
    puffs(c, [(366, 64, 8, 5), (350, 30, 10, 5), (312, 22, 9, 4), (270, 16, 8, 4), (230, 16, 7, 3),
              (386, 10, 9, 5), (406, 24, 7, 6), (400, 100, 7, 5), (330, 6, 9, 4), (204, 12, 6, 3)], rng)
    puffs(c, [(8, 14, 14, 10), (36, 8, 16, 7), (70, 10, 13, 6), (100, 14, 9, 4)], rng)
    branch(c, [(0, 30), (22, 18), (50, 14), (82, 16), (106, 20)], 4, 1, bark)
    branch(c, [(22, 18), (30, 30), (42, 36)], 2, 1, bark)
    puffs(c, [(20, 22, 9, 5), (54, 17, 9, 4), (88, 18, 8, 4), (112, 21, 6, 3), (6, 34, 6, 5), (42, 36, 7, 4),
              (2, 4, 6, 4)], rng)

    for _ in range(46):  # petals caught mid-air for the still frame
        x, y = rng.range(20, 400), rng.range(20, 150)
        if (x - ox) ** 2 + (y - oy) ** 2 < 24 ** 2:
            continue
        col = rng.pick(['h', 'q', 'h', 'i'])
        c.px(x, y, col)
        if rng.chance(0.5):
            c.px(x + 1, y + rng.pick([0, 1]), col)

    # the heroine
    girl, shut = heroine.build(), heroine.build(blink=True)
    gx, gy = GIRL_X - heroine.W // 2, GIRL_FOOT - heroine.H
    eyes = Canvas(W, H)
    for (x, y), col in girl.items():
        c.px(gx + x, gy + y, col)
    for (x, y), col in shut.items():
        if girl.get((x, y)) != col:
            eyes.px(gx + x, gy + y, col)
    layers.append(('e', '', eyes))

    for i in range(24):  # petals drifting across, in front of her
        petal = Canvas(W, H)
        x, y = rng.range(-80, 360), -rng.range(3, 12)
        col = rng.pick(['h', 'q', 'h', 'i'])
        petal.px(x, y, col)
        petal.px(x + 1, y + (i % 2), col)
        if i % 3 == 0:
            petal.px(x + 1, y + 1, 'q')
        layers.append(('f', 'animation-duration:%ds;animation-delay:-%.1fs' % (
            rng.range(11, 19), rng.range(0, 180) / 10.0), petal))

    # message window, with the name plate breaking its corner
    ui = Canvas(W, H)
    wy = 162
    window(ui, 8, wy, W - 16, 36)
    name_w = text_w(NAME, LOGO)
    plate(ui, 18, wy - 22, name_w + 26, 35)
    ui.text(NAME, LOGO, 31, wy - 17, PLATE_INK)
    for x in range(W):  # the frame of the screen itself
        for y in (0, H - 1):
            ui.px(x, y, RIM)
    for y in range(H):
        for x in (0, W - 1):
            ui.px(x, y, RIM)
    for cx, cy in ((0, 0), (W - 1, 0), (0, H - 1), (W - 1, H - 1)):
        ui.clear(cx, cy)
        c.clear(cx, cy)
    layers.append(('', '', ui))
    x, delay = 22, 0.8
    for ch in LINE:
        if ch != ' ':
            letter = Canvas(W, H)
            letter.text(ch, BODY, x, wy + 19, INK)
            layers.append(('r', 'animation-delay:%.2fs' % delay, letter))
        x += glyphs(ch, BODY)[0][0]
        delay += 0.045
    cue = Canvas(W, H)
    cue.sprite(W - 26, wy + 23, ADVANCE, {'#': CUE})
    layers.append(('b', 'animation-duration:1.1s', cue))

    write('hero-%s' % theme, c, 'JAHSEH — AI agents, local LLM inference, 0→1 products.',
          'A screen from a pixel-art adventure game. A girl in a white beret and a red cardigan stands by a '
          'guard rail under cherry trees, above a town at %s; petals drift past. In the message window, '
          'JAHSEH says: "AI agents, local LLM inference, 0→1 products".' % ('night' if night else 'midday'),
          layers)


# ── choices ──────────────────────────────────────────────────────────────────
PAD, GUT = 12, 26  # left edge of the cursor, left edge of the text


def choice(slug, label):
    """The selected choice: an inverted bar with the cursor on it."""
    W, H = 414, 25
    c = Canvas(W, H)
    plate(c, 0, 0, W, H)
    c.text(label, TITLE, GUT, 5, PLATE_INK)
    c.sprite(W - PAD - 11, 10, ARROW, {'#': PLATE_INK})
    cur = Canvas(W, H)
    cur.sprite(PAD, 8, CURSOR, {'#': PLATE_INK})
    write('choice-%s' % slug, c, label, layers=[('n', '', cur)])


PROJECTS = [
    dict(id='clappaw', name='ClapPaw', status='PRIVATE · IN DEV',
         text='Pet AI agent with 3-tier memory, deterministic tools, medical guardrails and an eval loop.',
         tags='FastAPI · Postgres · Flutter'),
    dict(id='shopify', name='Shopify Apps', status='0→1 PRODUCTS',
         text='Discoverly · MaxProof · ShipLedger · StockSteer',
         tags='GEO · Shoppable video · 3PL · Inventory'),
    dict(id='more', name='More repos', status='PUBLIC',
         rows=[('meeting', 'local diarization + RAG'), ('bid', 'LangGraph proposal agent'),
               ('markdown2html', 'WeChat layout tool')],
         tags='All repositories →'),
]


def project(p):
    W = 414
    edge = W - 1 - PAD
    lines = wrap(p['text'], BODY, edge - GUT) if 'text' in p else []
    n = len(lines) or len(p['rows'])
    H = 9 + 15 + 8 + n * LEAD + 6 + 8 + 10
    c = Canvas(W, H)
    window(c, 0, 0, W, H)
    c.sprite(PAD, 13, HOLLOW, {'#': DIM})
    c.text(p['name'], TITLE, GUT, 9, INK)
    c.text_right(p['status'], BODY, edge, 13, DIM)
    y = 32
    for line in lines:
        c.text(line, BODY, GUT, y, SUB)
        y += LEAD
    for name, note in p.get('rows', ()):
        x0 = c.text(name, BODY, GUT, y, INK)
        x1 = edge - text_w(note, BODY) + 1
        c.text(note, BODY, x1, y, SUB)
        c.dots(x0 + 6 + (x0 + 6) % 4, x1 - 6, y + 7, RULE, 4)
        y += LEAD
    y += 6
    c.text(p['tags'], BODY, GUT, y, DIM)
    write('project-%s' % p['id'], c, p['name'],
          p.get('text') or '; '.join('%s: %s' % r for r in p['rows']))


# ── section tabs and the stack ───────────────────────────────────────────────
SECTIONS = ['PROJECTS', 'STACK', 'CONTRIBUTIONS']


def heading(label):
    W, H = 414, 33
    c = Canvas(W, H)
    w = text_w(label, TITLE) + 40
    c.rect(0, H - 2, W, 2, RULE)
    window(c, 0, 10, w, 23)
    c.sprite(10, 17, BLOSSOM)
    c.text(label, TITLE, 27, 14, INK)
    write('h-%s' % label.lower(), c, label)


TOOLS = {
    'Python': [
        '....aaaaa.....',
        '...awaaaaa....',
        '...aaaaaaa....',
        '......aaaa....',
        '.aaaaaaaaa.yy.',
        'aaaaaaaaaa.yyy',
        'aaaaaaaaa..yyy',
        'aaa..yyyyyyyyy',
        'aaa.yyyyyyyyyy',
        '.aa.yyyyyyyyy.',
        '....yyyy......',
        '....yyyyyyy...',
        '....yyyyywy...',
        '.....yyyyy....'],
    'TypeScript': [
        '.bbbbbbbbbbbb.',
        'bbbbbbbbbbbbbb',
        'bbbbbbbbbbbbbb',
        'bbbbbbbbbbbbbb',
        'bbbbbbbbbbbbbb',
        'bbbbbbbbbbbbbb',
        'bwwwwwbbbwwwbb',
        'bbbwbbbbwbbbbb',
        'bbbwbbbbbwwbbb',
        'bbbwbbbbbbbwbb',
        'bbbwbbbbwwwbbb',
        'bbbbbbbbbbbbbb',
        'bbbbbbbbbbbbbb',
        '.bbbbbbbbbbbb.'],
    'LangGraph': [
        '..............',
        '..ll..........',
        '.llll.........',
        '.llll.ss......',
        '..ll....ss....',
        '..s.......ll..',
        '..s......llll.',
        '..s......llll.',
        '..s.......ll..',
        '..s.....ss....',
        '..ll..ss......',
        '.llll.........',
        '.llll.........',
        '..ll..........'],
    'FastAPI': [
        '....ggggg.....',
        '..ggggggggg...',
        '.ggggggggggg..',
        '.gggggggwggg..',
        'ggggggwwggggg.',
        'gggggwwwggggg.',
        'ggggwwwwwwggg.',
        'gggggggwwgggg.',
        'ggggggwwggggg.',
        '.ggggwwggggg..',
        '.gggwggggggg..',
        '..ggggggggg...',
        '....ggggg.....',
        '..............'],
    'MLX': [
        '..............',
        '.www......www.',
        '.w..........w.',
        '.w..oo..yy..w.',
        '.w..oo..yy..w.',
        '.w..........w.',
        '.w..yy..oo..w.',
        '.w..yy..oo..w.',
        '.w..........w.',
        '.w..oo..yy..w.',
        '.w..oo..yy..w.',
        '.w..........w.',
        '.www......www.',
        '..............'],
    'PyTorch': [
        '......oo......',
        '.....ooo......',
        '....ooo..oo...',
        '...ooo...oo...',
        '..ooo.........',
        '.ooo.......oo.',
        '.oo.........oo',
        '.oo.........oo',
        '.oo.........oo',
        '.ooo.......ooo',
        '..ooo.....ooo.',
        '...ooooooooo..',
        '.....ooooo....',
        '..............'],
    'Postgres': [
        '...cccccccc...',
        '.cccccccccccc.',
        '.cccccccccccc.',
        '.aaccccccccaa.',
        '.aaaaaaaaaaaa.',
        '.aaaaaaaaaaaa.',
        '.baaaaaaaaaab.',
        '.abbbbbbbbbba.',
        '.aaaaaaaaaaaa.',
        '.aaaaaaaaaaaa.',
        '.baaaaaaaaaab.',
        '.abbbbbbbbbba.',
        '.aaaaaaaaaaaa.',
        '...aaaaaaaa...'],
    'Flutter': [
        '..............',
        '.......ccc....',
        '......ccc.....',
        '.....ccc......',
        '....ccc.......',
        '...ccc........',
        '..ccc...ccc...',
        '...c...ccc....',
        '......ccc.....',
        '.....ccc......',
        '......aaa.....',
        '.......aaa....',
        '........aaa...',
        '..............'],
}

STACK = ['Python', 'TypeScript', 'LangGraph', 'FastAPI', 'MLX', 'PyTorch', 'Postgres', 'Flutter']


def stack():
    W, H = 414, 58
    c = Canvas(W, H)
    window(c, 0, 0, W, H)
    for i, name in enumerate(STACK):
        x, y = PAD + 2 + (i % 4) * 99, 11 + (i // 4) * 21
        c.sprite(x, y, TOOLS[name])
        assert c.text(name, BODY, x + 20, y + 3, INK) <= x + 97, name
    write('stack', c, 'Stack: ' + ', '.join(STACK))


def main():
    os.makedirs(OUT, exist_ok=True)
    for name in os.listdir(OUT):
        if name.endswith('.svg'):
            os.remove(os.path.join(OUT, name))
    for theme in ('dark', 'light'):
        hero(theme)
    choice('x', 'Follow @JahsehLiu on X')
    for p in PROJECTS:
        project(p)
    for label in SECTIONS:
        heading(label)
    stack()
    relink()


if __name__ == '__main__':
    main()
