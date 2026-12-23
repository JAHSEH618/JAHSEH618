#!/usr/bin/env python3
"""Pixel-art generator for the profile README.

Every SVG in assets/ is drawn here on a small integer grid and written out as
plain <path> rectangles, so nothing depends on fonts or external resources.
Edit the text / sprites below and run:

    python3 scripts/build.py

Standard library only. One art pixel is 3 CSS px at the README's native width.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), 'assets')
PX = 3

# Sweetie 16 (GrafxKid) plus three sakura pinks: q, h, i.
PAL = {
    'k': '#1a1c2c', 'p': '#5d275d', 'r': '#b13e53', 'o': '#ef7d57',
    'y': '#ffcd75', 'l': '#a7f070', 'g': '#38b764', 't': '#257179',
    'n': '#29366f', 'b': '#3b5dc9', 'a': '#41a6f6', 'c': '#73eff7',
    'w': '#f4f4f4', 's': '#94b0c2', 'd': '#566c86', 'm': '#333c57',
    'q': '#e8769a', 'h': '#f7b0c5', 'i': '#fde3ea',
}

UI = {
    'dark': dict(bg='k', edge='d', shadow='m', ink='w', body='s', dim='d',
                 accent='h', rule='m', slot='d'),
    'light': dict(bg='w', edge='k', shadow='s', ink='k', body='m', dim='d',
                  accent='r', rule='s', slot='k'),
}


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


def add_glyph(font, ch, rows):
    bits = [[1 if v == '#' else 0 for v in r] for r in rows]
    FONTS[font]['g'][ch] = (len(rows[0]) + 1, 0, bits)


# Arrows are not in Tiny5's Latin set; draw one to match.
add_glyph('tiny5', '→', ['....', '....', '..#.', '####', '..#.', '....', '....'])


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

    def sprite(self, x, y, rows, cmap=None):
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch in '. ':
                    continue
                self.px(x + i, y + j, (cmap or {}).get(ch, ch))

    def box(self, x, y, w, h, edge, fill=None, notch=True):
        """1px framed box with the corner pixels knocked out."""
        if fill:
            self.rect(x + 1, y + 1, w - 2, h - 2, fill)
        self.rect(x, y, w, 1, edge)
        self.rect(x, y + h - 1, w, 1, edge)
        self.rect(x, y, 1, h, edge)
        self.rect(x + w - 1, y, 1, h, edge)
        if notch:
            for cx, cy in ((x, y), (x + w - 1, y), (x, y + h - 1), (x + w - 1, y + h - 1)):
                self.clear(cx, cy)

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
ANIM = {
    'b': '@keyframes b{50%{opacity:0}}.b{animation:b 2s steps(1) infinite}',
    'u': '@keyframes u{50%{transform:translateY(-1px)}}.u{animation:u 1.2s steps(1) infinite}',
    's': '@keyframes s{to{transform:translateX(300px)}}.s{animation:s 120s steps(300) infinite}',
    'f': '@keyframes f{to{transform:translate(48px,96px)}}.f{animation:f 12s steps(48) infinite}',
}


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def write(name, canvas, title, desc='', layers=()):
    """layers: (animation class, inline style, Canvas) drawn above the base."""
    style = ''
    if layers:
        style = '<style>%s@media (prefers-reduced-motion:reduce){*{animation:none!important}}</style>' % (
            ''.join(ANIM[k] for k in sorted({cls for cls, _, _ in layers})))
    body = canvas.svg()
    for cls, inline, layer in layers:
        body += '<g class="%s"%s>%s</g>' % (
            cls, ' style="%s"' % inline if inline else '', layer.paths())
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" '
           'viewBox="0 0 %d %d" shape-rendering="crispEdges" role="img" '
           'aria-labelledby="t%s"><title id="t">%s</title>%s%s%s</svg>\n') % (
        canvas.w * PX, canvas.h * PX, canvas.w, canvas.h,
        ' d' if desc else '', esc(title),
        '<desc id="d">%s</desc>' % esc(desc) if desc else '', style, body)
    with open(os.path.join(OUT, name), 'w', encoding='utf-8') as fh:
        fh.write(svg)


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
BLOSSOM = [  # section marker
    '....h....',
    '...hhh...',
    '.hhqqqhh.',
    'hhqqrqqhh',
    '.hqrrrqh.',
    '..qqrqq..',
    '.hhq.qhh.',
    '..hh.hh..',
]
BLOSSOM_S = ['...h...', '..hhh..', 'hhqqqhh', 'hhqrqhh', '.hq.qh.', '.hh.hh.']
# Pale petals vanish on a white card, so light mode puts the darker pink on the rim.
PINK = {'dark': {'h': 'h', 'q': 'q', 'r': 'r'}, 'light': {'h': 'q', 'q': 'h', 'r': 'r'}}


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


# ── hero ─────────────────────────────────────────────────────────────────────
NAME = 'JAHSEH'
ROLE = 'AI agents · local LLM inference · 0→1 products'

SCENE = {
    'dark': dict(
        sky=[('k', 0), ('n', 56), ('b', 71)], frame='m', orb='w', orb_shade='s',
        far='p', far_win='r', near='k', win=['y', 'y', 'y', 'o'], win_p=0.42,
        bark='m', water='k', ripple='n', glint='b', quay='m',
        name='w', name_side='q', name_drop='r', outline=None, role='s',
        boat=dict(H='d', C='s', Y='y'),
    ),
    'light': dict(
        sky=[('a', 0), ('c', 56), ('i', 72)], frame='k', orb='y', orb_shade='w',
        far='s', far_win='w', near='m', win=['c', 'c', 'w', 'y'], win_p=0.5,
        bark='k', water='b', ripple='a', glint='w', quay='k',
        name='w', name_side='q', name_drop='r', outline='k', role='k',
        boat=dict(H='w', C='w', Y='r'),
    ),
}

CAT = [  # sits on the quay; the tail tip is animated separately
    '.....w.w',
    '.....www',
    '.....wkw',
    '....www.',
    '...wwww.',
    'w.wwwww.',
    'w.wwwww.',
    '.wwwwww.',
]


def hero(theme):
    S = SCENE[theme]
    night = theme == 'dark'
    W, H, GROUND = 276, 88, 78
    c = Canvas(W, H)
    layers = []
    rng = Rng(618)

    # sky: flat bands joined by ordered dithering
    bands = S['sky']
    for y in range(GROUND):
        for x in range(W):
            col = bands[0][0]
            for (_, _), (cb, yb) in zip(bands, bands[1:]):
                t = (y - (yb - 5)) / 10.0
                if t >= 1 or (t > 0 and dither(x, y) < t):
                    col = cb
            c.px(x, y, col)

    name_w, role_w = text_w(NAME, 'jersey25'), text_w(ROLE, 'tiny5')
    nx, ny = (W - name_w) // 2, 11
    rx, ry = (W - role_w) // 2, ny + 34

    def quiet(x, y):
        return (nx - 5 <= x <= nx + name_w + 6 and ny - 4 <= y <= ny + 30) or (
            rx - 4 <= x <= rx + role_w + 4 and ry - 4 <= y <= ry + 9)

    ox, oy = 236, 15
    if night:
        for _ in range(110):
            x, y = rng.range(2, W - 3), rng.range(2, 50)
            if not quiet(x, y):
                c.px(x, y, rng.pick(['d', 'd', 's', 's', 'w']))
        for i in range(6):
            x, y = rng.range(70, W - 8), rng.range(4, 40)
            if quiet(x, y) or quiet(x + 2, y) or quiet(x - 2, y):
                continue
            c.px(x, y, 'w')
            twinkle = Canvas(W, H)
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                twinkle.px(x + dx, y + dy, 's')
            layers.append(('b', 'animation-duration:%.1fs;animation-delay:-%.1fs' % (
                2.4 + i * 0.7, i * 0.9), twinkle))
        c.pts(disc(ox, oy, 7), S['orb'])
        for x, y in ((-3, -3), (-2, -3), (-3, -2), (3, 1), (2, 4), (3, 4), (-4, 3), (-1, 1), (0, 1), (4, -2)):
            c.px(ox + x, oy + y, S['orb_shade'])
    else:
        c.pts(disc(ox, oy, 7), S['orb'])
        c.pts(disc(ox - 1, oy - 1, 4), S['orb_shade'])
        for x, y, rows in (
                (203, 29, ['....wwww.....', '..wwwwwwww.w.', 'wwwwwwwwwwwww', '.sswwwwwwss..']),
                (201, 4, ['...www....', '.wwwwwww..', 'wwwwwwwwww', '.sswwwss..'])):
            c.sprite(x, y, rows)

    # a low, anonymous skyline across the river
    def block(x, y, w, h, col, wcol, p):
        c.rect(x, y, w, h, col)
        for j in range(y + 2, y + h - 1, 2):
            for i in range(x + 1, x + w - 1, 2):
                if rng.chance(p):
                    c.px(i, j, wcol)

    x = 0
    while x < W:
        w, h = rng.range(6, 11), rng.range(9, 19)
        block(x, GROUND - h, w, h, S['far'], S['far_win'], 0.2)
        if rng.chance(0.3):
            c.rect(x + w // 2, GROUND - h - rng.range(2, 4), 1, 4, S['far'])
        x += w + rng.pick([0, 0, 1, 2])
    blinkers = []
    x = 0
    while x < W:
        w, h = rng.range(7, 13), rng.range(4, 12)
        top = GROUND - h
        c.rect(x, top, w, h, S['near'])
        kind = rng.pick(['dots', 'dots', 'rows', 'cols'])
        for j in range(top + 2, GROUND - 1, 2):
            for i in range(x + 1, x + w - 1, 1 if kind == 'rows' else 2):
                if rng.chance(S['win_p']):
                    c.px(i, j, rng.pick(S['win']))
                    if 60 < i < 240 and rng.chance(0.07):
                        blinkers.append((i, j))
        roof = rng.pick(['tank', 'mast', 'step', 'none', 'none'])
        if roof == 'tank' and w > 7:
            c.rect(x + 2, top - 2, 3, 2, S['near'])
        elif roof == 'mast':
            c.rect(x + w - 3, top - 4, 1, 4, S['near'])
        elif roof == 'step' and w > 8:
            c.rect(x + 2, top - 2, w - 5, 2, S['near'])
        x += w + rng.pick([0, 1, 1])
    for i, (bx, by) in enumerate(blinkers[:8]):
        off = Canvas(W, H)
        off.px(bx, by, S['near'])
        layers.append(('b', 'animation-duration:%ds;animation-delay:-%.1fs' % (
            7 + i * 3, i * 2.3), off))

    # quay + water
    c.rect(0, GROUND, W, 1, S['quay'])
    c.rect(0, GROUND + 1, W, H - GROUND - 1, S['water'])
    for y in range(GROUND + 2, H - 1):
        for _ in range(16):
            c.rect(rng.range(1, W - 6), y, rng.range(2, 5), 1, S['ripple'])
    for x, col, hw in ((24, 'q', 13), (50, 'h', 5), (262, 'q', 9), (ox, S['orb'], 4)):
        for i, y in enumerate(range(GROUND + 2, H - 1, 2)):
            w = max(1, hw - i * 2)
            c.rect(x - w + (i % 2), y, w * 2 - 1, 1, col)
    for _ in range(22):
        c.px(rng.range(60, 228), rng.range(GROUND + 2, H - 2), rng.pick(S['win']) if night else S['glint'])
    for _ in range(26):  # petals on the water
        c.px(rng.range(2, W - 3), rng.range(GROUND + 2, H - 2), rng.pick(['h', 'q', 'h', 'i']))
    shimmer = Canvas(W, H)
    for _ in range(30):
        shimmer.rect(rng.range(1, W - 5), rng.range(GROUND + 2, H - 2), rng.range(1, 3), 1, S['glint'])
    layers.append(('b', 'animation-duration:1.8s', shimmer))
    boat = Canvas(W, H)
    boat.sprite(-14, GROUND + 3, ['...CCCC....', '...YCYC....', 'HHHHHHHHHHH', '.HHHHHHHHH.'], S['boat'])
    layers.append(('s', '', boat))

    # the big tree on the left, a smaller one cropped by the right edge,
    # and a stray bough reaching in over the moon
    bark = S['bark']
    puffs(c, [(11, 45, 10, 6), (31, 43, 8, 5), (22, 32, 13, 7), (6, 25, 7, 6), (39, 26, 10, 6),
              (17, 14, 10, 6), (49, 16, 10, 5), (33, 8, 8, 4), (62, 12, 7, 4)], rng)
    branch(c, [(19, 78), (21, 66), (24, 56), (27, 48)], 5, 3, bark)
    branch(c, [(17, 78), (16, 77)], 2, 2, bark)
    branch(c, [(22, 78), (24, 77)], 2, 2, bark)
    branch(c, [(24, 57), (15, 48), (7, 40)], 2, 1, bark)
    branch(c, [(27, 48), (36, 39), (45, 29), (57, 19), (69, 11)], 2, 1, bark)
    branch(c, [(27, 48), (26, 36), (20, 24), (17, 16)], 2, 1, bark)
    branch(c, [(36, 39), (45, 38)], 1, 1, bark)
    branch(c, [(45, 29), (52, 27)], 1, 1, bark)
    puffs(c, [(70, 9, 4, 3), (57, 20, 5, 3), (45, 37, 6, 3), (28, 24, 7, 4), (13, 37, 6, 4),
              (4, 38, 4, 4), (24, 5, 6, 3), (41, 13, 5, 3), (8, 14, 5, 4), (34, 34, 5, 3),
              (18, 51, 5, 3), (53, 27, 4, 2)], rng)

    puffs(c, [(258, 50, 7, 5), (270, 53, 6, 4), (263, 42, 9, 6), (273, 34, 6, 6), (252, 41, 5, 4),
              (268, 27, 6, 4)], rng)
    branch(c, [(266, 78), (265, 66), (262, 57)], 4, 2, bark)
    branch(c, [(262, 57), (255, 48), (251, 42)], 2, 1, bark)
    branch(c, [(262, 57), (268, 46), (270, 34)], 2, 1, bark)
    puffs(c, [(249, 43, 4, 3), (264, 36, 5, 3), (274, 44, 4, 3), (259, 55, 4, 3), (270, 22, 4, 3),
              (256, 34, 4, 3)], rng)

    branch(c, [(275, 2), (263, 5), (251, 4)], 2, 1, bark)
    puffs(c, [(269, 3, 5, 3), (257, 6, 4, 3), (249, 4, 3, 2)], rng)
    for _ in range(18):  # petals already on the ground
        c.px(rng.pick([rng.range(2, 70), rng.range(236, 273)]), GROUND - rng.pick([0, 0, 1]), rng.pick(['h', 'q']))
    for _ in range(26):  # and a few caught mid-air for the still frame
        x, y = rng.range(40, 250), rng.range(6, 70)
        if not quiet(x, y):
            c.px(x, y, rng.pick(['h', 'q', 'h']))

    # the cat
    cx, cy = 46, GROUND - 8
    c.sprite(cx, cy, CAT)
    c.px(cx + 5, cy - 1, 'q')
    for k, (dx, dy) in enumerate(((0, 4), (-1, 4))):
        tail = Canvas(W, H)
        tail.px(cx + dx, cy + dy, 'w')
        layers.append(('b', 'animation-duration:1.6s;animation-delay:-%.1fs' % (k * 0.8), tail))

    # lettering
    pts = text_pts(NAME, 'jersey25', nx, ny)
    if S['outline']:
        for dx in (-1, 0, 1, 2, 3):
            for dy in (-1, 0, 1, 2, 3):
                c.pts(pts, S['outline'], dx, dy)
    c.pts(pts, S['name_drop'], 2, 2)
    c.pts(pts, S['name_side'], 1, 1)
    c.pts(pts, S['name'])
    c.text(ROLE, 'tiny5', rx, ry, S['role'])

    # falling petals, in front of everything
    for i in range(20):
        petal = Canvas(W, H)
        x, y = rng.range(-40, 236), -rng.range(3, 8)
        petal.px(x, y, rng.pick(['h', 'q', 'h', 'i']))
        if i % 3 == 0:
            petal.px(x + 1, y + 1, 'q')
        layers.append(('f', 'animation-duration:%ds;animation-delay:-%.1fs' % (
            rng.range(9, 16), rng.range(0, 150) / 10.0), petal))

    c.box(0, 0, W, H, S['frame'])
    write('hero-%s.svg' % theme, c,
          'JAHSEH — AI agents, local LLM inference, 0→1 products.',
          'Pixel art: cherry trees in bloom on a riverbank at %s, petals drifting across '
          'a low skyline, a white cat watching the water.' % ('night' if night else 'midday'),
          layers)


# ── project cards ────────────────────────────────────────────────────────────
ICONS = {
    'paw': ('q', [
        '................',
        '................',
        '.....kk..kk.....',
        '....kwwkkwwk....',
        '....kwwkkwwk....',
        '..kk.kk..kk.kk..',
        '.kwwk......kwwk.',
        '.kwwk.kkkk.kwwk.',
        '..kk.kwwwwk.kk..',
        '....kwwwwwwk....',
        '...kwwwwwwwwk...',
        '...kwwwwwwwwk...',
        '...kwwwkkwwwk...',
        '....kkk..kkk....',
        '................',
        '................']),
    'chip': ('a', [
        '................',
        '....k.k..k.k....',
        '....k.k..k.k....',
        '...kkkkkkkkkk...',
        '.kkkddddddddkkk.',
        '...kddddddddk...',
        '.kkkddkkkkddkkk.',
        '...kddkyykddk...',
        '...kddkyykddk...',
        '.kkkddkkkkddkkk.',
        '...kddddddddk...',
        '.kkkddddddddkkk.',
        '...kkkkkkkkkk...',
        '....k.k..k.k....',
        '....k.k..k.k....',
        '................']),
    'book': ('t', [
        '................',
        '...kkkkkkkkkk...',
        '..krrrrrrrrrwk..',
        '..krrrrrrrrrwk..',
        '..krrrryrrrrwk..',
        '..krrryyyrrrwk..',
        '..krryyyyyrrwk..',
        '..krrryyyrrrwk..',
        '..krrrryrrrrwk..',
        '..krrrrrrrrrwk..',
        '..krrrrrrrrrwk..',
        '..kkkkkkkkkkwk..',
        '..kwwwwwwwwwwk..',
        '...kkkkkkkkkk...',
        '................',
        '................']),
    'term': ('b', [
        '................',
        '.kkkkkkkkkkkkkk.',
        '.ksssssssrsysgk.',
        '.kkkkkkkkkkkkkk.',
        '.kkkkkkkkkkkkkk.',
        '.kklkkkkkkkkkkk.',
        '.kkklkkkkkkkkkk.',
        '.kkkklkkkkkkkkk.',
        '.kkklkkkkkkkkkk.',
        '.kklkkklllkkkkk.',
        '.kkkkkkkkkkkkkk.',
        '.kkkkkkkkkkkkkk.',
        '.kkkkkkkkkkkkkk.',
        '................',
        '................',
        '................']),
    'bag': ('g', [
        '................',
        '.....kkkkkk.....',
        '....kk....kk....',
        '....k......k....',
        '..kkkkkkkkkkkk..',
        '..kwwwwwwwwwwk..',
        '..kwkwwwwwwkwk..',
        '..kwwwwwwwwwwk..',
        '..kwwwwwwwwwwk..',
        '..kwwwwllwwwwk..',
        '..kwwwllllwwwk..',
        '..kwwwwllwwwwk..',
        '..kwwwwwwwwwwk..',
        '..kkkkkkkkkkkk..',
        '................',
        '................']),
    'chest': ('p', [
        '................',
        '................',
        '...kkkkkkkkkk...',
        '..kooooooooook..',
        '.kooyooooooyook.',
        '.kooooooooooook.',
        '.kkkkkkkkkkkkkk.',
        '.koooookkoooook.',
        '.kooookyykooook.',
        '.koooookkoooook.',
        '.kooooooooooook.',
        '.kooyooooooyook.',
        '.kkkkkkkkkkkkkk.',
        '................',
        '................',
        '................']),
}

PROJECTS = [
    dict(id='clappaw', icon='paw', name='ClapPaw', kicker='PRIVATE · IN DEV',
         text='Pet AI agent with 3-tier memory, deterministic tools, medical guardrails and an eval loop.',
         tags=['FastAPI', 'Postgres', 'Flutter']),
    dict(id='omlx', icon='chip', name='oMLX', kicker='LOCAL INFERENCE',
         text='LLM inference engine for Apple Silicon with continuous batching and SSD KV caching.',
         tags=['MLX', 'Apple Silicon', 'KV cache']),
    dict(id='skillhub', icon='book', name='hisun-skillhub', kicker='AGENT INFRA',
         text='Self-hosted enterprise registry for agent skills, with workflow distribution.',
         tags=['Agent skills', 'Registry', 'Infra']),
    dict(id='codepilot', icon='term', name='CodePilot', kicker='0→1 PRODUCT',
         text='Native desktop GUI for agentic coding workflows.',
         tags=['TypeScript', 'Desktop', 'Agents']),
    dict(id='shopify', icon='bag', name='Shopify Apps', kicker='0→1 PRODUCTS',
         text='Discoverly · MaxProof · ShipLedger · StockSteer',
         tags=[['GEO', 'Shoppable video'], ['3PL', 'Inventory']]),
    dict(id='more', icon='chest', name='More repos', kicker='PUBLIC',
         rows=[('meeting', 'local diarization + RAG'), ('bid', 'LangGraph proposal agent'),
               ('markdown2html', 'WeChat layout tool')],
         tags=['All repositories →']),
]


def panel(w, h, theme):
    """A raised window: frame, fill and a hard one-pixel shadow."""
    u = UI[theme]
    c = Canvas(w, h)
    c.rect(1, 1, w - 1, h - 1, u['shadow'])
    for x, y in ((w - 1, h - 1), (w - 1, 1), (1, h - 1)):
        c.clear(x, y)
    c.box(0, 0, w - 1, h - 1, u['edge'], u['bg'])
    return c, u


def chips(c, x, bottom, rows, u):
    """Rows of outlined tags, stacked upward from `bottom`."""
    if rows and isinstance(rows[0], str):
        rows = [rows]
    top = bottom - 10 * len(rows) + 1
    for n, labels in enumerate(rows):
        cx, y = x, top + n * 10
        for label in labels:
            w = text_w(label, 'tiny5') + 6
            c.box(cx, y, w, 9, u['dim'])
            c.text(label, 'tiny5', cx + 3, y + 2, u['body'])
            cx += w + 2
        assert cx - 2 <= c.w - 6, 'tags too wide: %r' % (labels,)
    return top


def card(p, theme):
    W, H = 137, 68
    c, u = panel(W, H, theme)
    tile, rows = ICONS[p['icon']]
    c.box(5, 5, 18, 18, tile, tile)
    icon = Canvas(W, H)
    icon.sprite(6, 6, rows)
    c.text(p['name'], 'jersey10', 27, 6, u['ink'])
    c.text(p['kicker'], 'tiny5', 27, 18, u['accent'])
    pink = PINK[theme]
    c.sprite(W - 15, 5, BLOSSOM_S, pink)
    c.px(W - 19, 10, pink['h'])
    c.px(W - 12, 13, pink['q'])
    if 'rows' in p:
        lines = len(p['rows'])
        for i, (name, note) in enumerate(p['rows']):
            x = c.text(name, 'tiny5', 6, 29 + i * 8, u['ink']) + 4
            assert c.text(note, 'tiny5', x, 29 + i * 8, u['body']) <= W - 6, name
    else:
        lines = wrap(p['text'], 'tiny5', 124)
        for i, line in enumerate(lines):
            c.text(line, 'tiny5', 6, 29 + i * 8, u['body'])
        lines = len(lines)
    top = chips(c, 6, 63, p['tags'], u)
    assert 29 + lines * 8 <= top + 1, 'text runs into tags: %s' % p['id']
    desc = p.get('text') or '; '.join('%s: %s' % r for r in p['rows'])
    write('card-%s-%s.svg' % (p['id'], theme), c, p['name'], desc,
          [('u', 'animation-delay:-%.1fs' % (PROJECTS.index(p) * 0.37), icon)])


# ── section headings, button, stack ──────────────────────────────────────────
def heading(slug, label, theme):
    W, H = 276, 14
    u = UI[theme]
    c = Canvas(W, H)
    pink = PINK[theme]
    c.sprite(1, 3, BLOSSOM, pink)
    x = c.text(label, 'jersey10', 14, 2, u['ink']) + 5
    for i in range(x, W - 1):
        fade = (W - 1 - i) / 60.0
        for j in (6, 7):
            if fade >= 1 or dither(i, j) < fade:
                c.px(i, j, u['rule'])
    for i, j, col in ((W - 30, 3, 'h'), (W - 19, 10, 'q'), (W - 9, 5, 'h'), (W - 44, 11, 'q')):
        c.px(i, j, pink[col])
        c.px(i + 1, j + 1, pink['q'])
    write('h-%s-%s.svg' % (slug, theme), c, label)


def button(slug, label, theme):
    w = text_w(label, 'jersey10') + 14
    c = Canvas(w + 1, 19)
    c.rect(1, 2, w, 17, 'k' if theme == 'light' else 'm')
    c.clear(w, 18)
    c.clear(1, 18)
    c.box(0, 0, w, 17, 'k', 'h')
    c.rect(1, 1, w - 2, 1, 'i')
    c.rect(1, 15, w - 2, 1, 'q')
    c.text(label, 'jersey10', 7, 3, 'k')
    write('btn-%s-%s.svg' % (slug, theme), c, label)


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

STACK = [['Python', 'TypeScript', 'LangGraph', 'FastAPI'], ['MLX', 'PyTorch', 'Postgres', 'Flutter']]


def stack(index, names, theme):
    W, H = 137, 50
    c, u = panel(W, H, theme)
    for i, name in enumerate(names):
        x, y = 5 + (i % 2) * 65, 5 + (i // 2) * 21
        c.box(x, y, 18, 18, u['slot'], 'k', notch=False)
        c.sprite(x + 2, y + 2, TOOLS[name])
        c.text(name, 'tiny5', x + 22, y + 6, u['ink'])
    write('stack-%d-%s.svg' % (index, theme), c, ', '.join(names))


def main():
    os.makedirs(OUT, exist_ok=True)
    for name in os.listdir(OUT):
        if name.endswith('.svg'):
            os.remove(os.path.join(OUT, name))
    for theme in ('dark', 'light'):
        hero(theme)
        for p in PROJECTS:
            card(p, theme)
        heading('projects', 'PROJECTS', theme)
        heading('stack', 'STACK', theme)
        heading('contributions', 'CONTRIBUTIONS', theme)
        button('x', '@JahsehLiu on X', theme)
        for i, names in enumerate(STACK, 1):
            stack(i, names, theme)


if __name__ == '__main__':
    main()
