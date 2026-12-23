"""The lane: every project is a small shop with its name over the door."""
import math

from flora import PETALS, bough
from lettering import cap, line, pixels, width, wrap
from pixel import Art, Rng, dither, edge, ellipse, grow, poly, rect, spline, stroke

GROUND = 112             # top of the paving in every slice, so they line up


# ── parts ────────────────────────────────────────────────────────────────────
def paving(c, rng, h=7):
    c.rect(0, GROUND, c.w, h, '(')
    c.rect(0, GROUND, c.w, 1, ')')
    c.rect(0, GROUND + h - 1, c.w, 1, '[')
    for x in range(-3, c.w, 14):
        c.rect(x, GROUND + 1, 1, 2, ')')
        c.rect(x + 7, GROUND + 3, 1, 3, ')')
    c.rect(0, GROUND + 3, c.w, 1, ')')
    for _ in range(c.w // 9):
        x = rng.range(0, c.w - 3)
        c.sprite(x, GROUND + rng.range(0, 4), [rng.pick(['Pk', 'pP', 'P', 'k'])])


def spill(c, x0, x1):
    """Light from a window falling on the paving."""
    for y in range(GROUND, GROUND + 7):
        k = (y - GROUND) / 7
        for x in range(int(x0 - k * 6), int(x1 + k * 6) + 1):
            if c.g.get((x, y)) == '(' and (k < .45 or (x + y) % 2):
                c.fill({(x, y)}, '=')


def drift(c, falls):
    """Petals coming down: (x, y, seconds, delay)."""
    for k, (x, y, seconds, delay) in enumerate(falls):
        c.petal(PETALS[(k * 3 + x) % 5], x, y, seconds, delay)


def framed(c, x, y, w, h, fill, rim='j'):
    c.rect(x, y, w, h, rim)
    c.rect(x + 1, y + 1, w - 2, h - 2, fill)


def tiles(c, x0, x1, y0, y1, inset, pitch=6):
    """A tiled roof slope seen from the front, eave at y1."""
    m = poly([(x0 + inset, y0), (x1 - inset, y0), (x1, y1), (x0, y1)])
    c.fill(m, 'R')
    mid = (x0 + x1) / 2
    n = int((x1 - x0) / pitch)
    for i in range(-n // 2 - 1, n // 2 + 2):
        bx = mid + i * pitch
        tx = mid + i * pitch * (x1 - x0 - 2 * inset) / (x1 - x0)
        c.fill(stroke([(tx, y0), (bx, y1)], False), 'S', m)
        c.fill(stroke([(tx + 1, y0), (bx + 1, y1)], False), 'Q', m)
    for k, y in enumerate(range(y0 + 3, y1, 4)):
        c.fill({(x, yy) for x, yy in m if yy == y and (x + k * 3) % pitch not in (1, 2)}, 'S')
    c.fill({(x, y) for x, y in m if y <= y0}, 'Q')
    # round end tiles along the eave
    for x in range(int(x0), int(x1) + 1):
        c.fill({(x, y1 + 1)}, 'S')
    for i in range(-n // 2 - 1, n // 2 + 2):
        bx = int(round(mid + i * pitch))
        if x0 <= bx - 1 and bx + 1 <= x1:
            c.sprite(bx - 1, y1, ['QQR', 'QRS', '.S.'])
    c.fill(edge(m) & {(x, y) for x, y in m if y < y1}, 'j')
    # ridge
    c.rect(int(x0 + inset) - 2, y0 - 3, int(x1 - x0 - 2 * inset) + 5, 3, 'S')
    c.rect(int(x0 + inset) - 1, y0 - 3, int(x1 - x0 - 2 * inset) + 3, 1, 'Q')


def planks(c, x, y, w, h, pitch=5):
    c.rect(x, y, w, h, 'F')
    for i in range(x, x + w, pitch):
        c.rect(i, y, 1, h, 'G')
        c.rect(i + 1, y, 1, h, 'E')


def pane(c, x, y, w, h, cols=1, rows=1, wood='G'):
    """Window: frame, glass with a slanted reflection, glazing bars."""
    c.rect(x - 1, y - 1, w + 2, h + 2, 'j')
    c.rect(x, y, w, h, wood)
    g = rect(x + 1, y + 1, w - 2, h - 2)
    c.fill(g, 'U')
    c.fill({(a, b) for a, b in g if b < y + 1 + h * .4}, 'T')
    c.fill({(a, b) for a, b in g if b >= y + h - 4 and dither(a, b) < .5}, 'X')
    for k, wd in ((.18, 3), (.42, 1)):
        c.fill({(a, b) for a, b in g if 0 <= (a - x) + (b - y) * .6 - w * (k + .2) < wd}, 'w')
    for i in range(1, cols):
        c.rect(x + round(w * i / cols), y, 1, h, wood)
    for j in range(1, rows):
        c.rect(x, y + round(h * j / rows), w, 1, wood)


def awning(c, x, y, w, h, stripe, a, a2, b='w', b2='v'):
    """Striped canvas with a scalloped hem; a2/b2 are the shaded tones."""
    for i in range(w):
        k = i // stripe
        even = k % 2 == 0
        hem = h + round(1.6 * math.sin(math.pi * ((i % stripe) + .5) / stripe))
        for j in range(hem):
            ch = (a2 if even else b2) if j < 2 or j >= h - 1 else (a if even else b)
            c.fill({(x + i, y + j)}, ch)
        c.fill({(x + i, y + hem)}, 'j')
    c.rect(x, y - 1, w, 1, 'j')
    c.rect(x - 1, y, 1, h, 'j')
    c.rect(x + w, y, 1, h, 'j')
    for i in range(stripe, w, stripe):
        c.fill({(x + i, y + j) for j in range(2, h) if j % 2}, 'V')


def cloth(c, x, y, w, h, parts, col, dark, rod='G', sway=0, slit=3):
    """A noren: split curtain on a rod, cut from row `slit` down.
    `sway` pushes the hem sideways."""
    m = Art(c.w, c.h)
    m.rect(x, y, w, h, col)
    m.rect(x, y, w, 1, dark)
    for i in range(1, parts):
        cx = x + round(w * i / parts)
        m.rect(cx, y + slit, 1, h - slit, dark)
        m.fill({(cx, y + h - 1)}, None)
    for i in range(parts):                        # a fold in every other panel
        if i % 2:
            m.rect(x + round(w * i / parts) + 2, y + slit + 1, 1, h - slit - 1, dark)
    m.fill({(x + i, y + h) for i in range(w) if (i * parts // w) % 2}, col)
    for (px, py), ch in m.g.items():
        c.fill({(px + (sway if py > y + h * .55 else 0), py)}, ch)
    c.rect(x - 2, y - 1, w + 4, 1, rod)


def paper_lantern(c, x, y, w, h, body='Y', shade='Z', rib='P'):
    m = {(a, b) for a, b in ellipse(x + (w - 1) / 2, y + (h - 1) / 2, w / 2, h / 2 * 1.12) if y <= b < y + h}
    c.fill(m, body)
    c.fill({(a, b) for a, b in m if a > x + w * .62}, shade)
    c.fill({(a, b) for a, b in m if (b - y) % 3 == 2}, rib)
    c.fill(edge(m, ((1, 0), (-1, 0))), 'K' if rib in 'Pk' else rib)
    cw = max(3, w // 2)
    for yy in (y - 1, y + h):
        c.rect(x + (w - cw) // 2, yy, cw, 1, 'j')


def shrub(c, x, y, r, rng):
    m = {p for p in ellipse(x, y, r, r * .85) if p[1] <= y + r * .7}
    c.fill(grow(m), 'j')
    c.fill(m, 'M')
    for a, b in sorted(m):
        if a - x + b - y < rng.range(-3, 1) and rng.chance(.7):
            c.fill({(a, b)}, 'L')


def pot(c, x, y, w, h, rng, plant='shrub'):
    if plant == 'shrub':
        shrub(c, x + w // 2, y - 3, w * .55, rng)
    elif plant == 'grass':
        for k in range(-3, 4):
            c.line([(x + w // 2 + k // 2, y), (x + w // 2 + k * 1.4, y - 9 + abs(k))], 'M' if k % 2 else 'L')
    elif plant == 'flower':
        shrub(c, x + w // 2, y - 3, w * .5, rng)
        for k in range(4):
            c.sprite(x + rng.range(0, w - 2), y - rng.range(2, 7), ['.r', 'ru'] if k % 2 else ['.w', 'wP'])
    c.rect(x, y, w, h, 'j')
    c.rect(x + 1, y + 1, w - 2, h - 2, 'F')
    c.rect(x + 1, y + 1, 1, h - 2, 'E')
    c.rect(x, y, w, 1, 'E')


CAT_SIT = [            # facing us
    '.j...j......', 'jwj.jwj.....', 'jwwjwwj.....', 'jwwwwwj.....', 'j1ww1wj.....', 'jwwKwwj.....', '.jwwwjj.....', '.jwwwwwj....',
    'jwwwwwwwj...', 'jwvwwvwwj...', 'jwvwwvwwjj..', 'jwvwwvwwvj..', '.jjjjjjjj...']
CAT_TAIL = CAT_SIT[:6] + ['.jwwwjj..jj.', '.jwwwwwj.jwj', 'jwwwwwwwjjwj', 'jwvwwvwwjwj.', 'jwvwwvwwjwj.', 'jwvwwvwwjj..', '.jjjjjjjj...']
CAT_LOAF = [
    '.j..j..........', 'jwjjwj...jjjj..', 'jwwwwj.jjwwwwj.', 'j1w1wwjwwwwwwwj', 'jwKwwwwwwwwwwvj', '.jwwwwwwwwwvvvj', '.jwwwwwwwwvvvvj', '..jjjjjjjjjjjj.']
CAT_LOAF_TAIL = ['.j..j......jj..', 'jwjjwj...jjwwj.', 'jwwwwj.jjwwjwj.'] + CAT_LOAF[3:]
WHITE = {}
BLACK = {'w': '1', 'v': '0', '1': 'o', 'K': 'e', 'V': 'j'}
GINGER = {'w': 'E', 'v': 'O', '1': '0', 'K': 'l', 'V': 'G'}


def cat(c, x, y, coat=WHITE, flip=False, loaf=False, delay=0):
    """A cat that blinks now and then and flicks its tail."""
    rest, tail = (CAT_LOAF, CAT_LOAF_TAIL) if loaf else (CAT_SIT, CAT_TAIL)
    blink = [r.replace('1', 'V') for r in rest]

    def frame(a, f):
        a.sprite(x - (2 if flip and not loaf else 0), y, (rest, blink, tail)[f], coat, flip)
    c.act(frame, [(0, 2.6), (1, .16), (0, 1.9), (2, .32), (0, .28), (2, .32), (0, 2.2), (1, .14), (0, .18), (1, .14), (0, 1.8)], delay)


PAW = ['...pp.pp...', '.p.pp.pp.p.', 'pp.......pp', 'pp..ppp..pp', '...ppppp...', '..ppppppp..', '..ppppppp..', '...pp.pp...']
SEAL = ['..w.w..', 'w.....w', '..www..', '.wwwww.', '.ww.ww.']


def stem(c, pts, w0, w1):
    """An upright trunk: light down its left side, roots spreading at the foot."""
    path = spline(pts, False, 90)
    base = pts[0][1]
    rows = {}
    for i, (x, y) in enumerate(path):
        w = w0 + (w1 - w0) * i / (len(path) - 1)
        w += max(0, 3 - (base - y) * .8)
        rows[int(round(y))] = (x - w / 2, x + w / 2)
    m = set()
    for y, (a, b) in rows.items():
        a, b = int(round(a)), int(round(b))
        for x in range(a, b + 1):
            t = (x - a) / max(1, b - a)
            ch = 'm' if .12 < t < .42 and (y * 5 + x * 3) % 7 > 1 else 'N' if t > .68 or x == a else 'n'
            c.fill({(x, y)}, ch)
            m.add((x, y))
    for y in range(int(base) - 6, min(rows), -9):    # rings in the bark
        a, b = rows.get(y, (0, -1))
        c.fill({(x, y) for x in range(int(round(a)) + 1, int(round((a + b) / 2)) + 1)}, 'N', m)
    return m


def tree(c, x, base, s, rng, lean=0.0, trunk=True, rise=0):
    """A cherry in bloom, built from overlapping clusters lit from the upper left."""
    top = base - rise
    if trunk:
        bough(c, [(x + lean * 8, top - 28 * s), (x - 7 * s, top - 40 * s), (x - 18 * s, top - 50 * s)], 3.6 * s, 1.4)
        bough(c, [(x + lean * 6, top - 24 * s), (x + 8 * s, top - 38 * s), (x + 19 * s, top - 47 * s)], 3.6 * s, 1.4)
        stem(c, [(x, base), (x - 1 + lean * 4, top - 20 * s), (x + lean * 14, top - 46 * s)], 6.4 * s + 1, 3.6 * s)
    tx, ty = x + lean * 16, top - 62 * s
    puffs = [(-22, 8, 13), (22, 9, 13), (0, 12, 15), (-13, -4, 14), (13, -5, 14), (0, -15, 13), (-30, 14, 8), (31, 15, 8), (-6, 3, 13), (8, 4, 12)]
    balls = [(tx + a * s, ty + b * s, r * s) for a, b, r in puffs]
    canopy = set()
    for bx, by, r in balls:
        canopy |= ellipse(bx, by, r, r * .86)
    for p in sorted(edge(canopy)):               # ragged outline
        if rng.chance(.34):
            canopy |= {(p[0] + dx, p[1] + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1) if abs(dx) + abs(dy) < 2}
    c.fill(canopy, 'k')

    def light(px, py):
        best = -9
        for bx, by, r in balls:
            u, v = (px - bx) / r, (py - by) / r
            if u * u + v * v < 1.2:
                best = max(best, -(u * .55 + v * .9) + (ty - by) / (90 * s))
        return best
    pts = sorted(canopy)
    for _ in range(int(len(pts) * .42)):
        px, py = rng.pick(pts)
        l = light(px, py) + rng.uniform(-.28, .28)
        ch = 'w' if l > 1.02 else 'p' if l > .52 else 'P' if l > -.05 else 'k' if l > -.62 else 'K'
        stamp = [(0, 0), (1, 0), (0, 1), (-1, 0), (0, -1)] if rng.chance(.55) else [(0, 0), (1, 0), (0, 1), (1, 1)] if rng.chance(.6) else [(0, 0), (1, 0)]
        c.fill({(px + a, py + b) for a, b in stamp}, ch, canopy)
    low = {p for p in edge(canopy, ((0, 1), (1, 0)))}
    c.fill({p for p in low if light(*p) < .2}, 'K')
    c.fill({p for p in edge(canopy, ((0, -1), (-1, 0))) if light(*p) > .1}, 'P')


# ── shops ────────────────────────────────────────────────────────────────────
def lamp(c, x, y, flip=False):
    """Goose-neck lamp over a sign."""
    rows = ['..jjj.', '.j...j', 'jjj..j', 'oooo.j']
    c.sprite(x, y, rows, flip=flip)


def clappaw(c, rng):
    """A pet cafe that has not opened yet: ladder up, paint out, cats in."""
    g = GROUND
    x0, x1 = 50, 176
    tree(c, 33, g, .88, rng, -.05)
    # upper floor
    framed(c, x0 + 4, 26, x1 - x0 - 8, 36, 'H')
    c.rect(x0 + 5, 27, x1 - x0 - 10, 3, 'I')
    c.rect(x0 + 5, 30, 1, 30, 'I')
    tiles(c, x0 - 5, x1 + 5, 12, 25, 12)
    # name board
    name = 'ClapPaw'
    nw = width(name, 'title')
    w = nw + 27
    bx = (x0 + x1) // 2 - w // 2
    framed(c, bx, 33, w, 23, 'Y', 'G')
    c.rect(bx + 1, 54, w - 2, 1, 'Z')
    c.rect(bx + 1, 34, w - 2, 1, 'w')
    c.sprite(bx + 5, 40, PAW, {'p': 'r'})
    c.fill(pixels(name, 'title', bx + 20, 51), '1')
    for lx in (bx + 14, bx + w - 20):
        lamp(c, lx, 30)
    # ground floor
    framed(c, x0, 60, x1 - x0, g - 60, 'I')
    planks(c, x0 + 1, g - 13, x1 - x0 - 2, 13)
    c.rect(x0 + 1, g - 14, x1 - x0 - 2, 1, 'G')
    pane(c, x0 + 7, 72, 58, 27, 3, 1)
    cat(c, x0 + 13, 86, delay=1)
    cat(c, x0 + 45, 90, BLACK, flip=True, loaf=True, delay=4.5)
    c.rect(x0 + 8, 98, 56, 1, 'G')
    # door
    c.rect(x0 + 74, 72, 26, g - 72, 'j')
    c.rect(x0 + 75, 73, 24, g - 73, 'F')
    pane(c, x0 + 78, 82, 18, 19)
    c.rect(x0 + 95, 104, 1, 3, 'o')

    def noren(a, f):
        cloth(a, x0 + 75, 74, 24, 13, 3, 'r', 's', sway=f, slit=10)
        a.sprite(x0 + 84, 78, SEAL)
    c.act(noren, [(0, 2.4), (1, .6), (0, .5), (1, .6), (0, 1.3)])
    awning(c, x0 - 3, 60, x1 - x0 + 6, 9, 9, 'r', 'q')
    # round paw sign on a bracket
    c.rect(x1, 71, 12, 1, 'j')

    def sign(a, f):
        cx = x1 + 9 + (0, 1, -1)[f]
        a.rect(x1 + 9, 71, 1, 2, 'j')
        a.fill(ellipse(cx, 80, 8), 'j')
        a.fill(ellipse(cx, 80, 7), 'Y')
        a.sprite(cx - 5, 76, PAW, {'p': 'r'})
    c.act(sign, [(0, 2), (1, .4), (0, .4), (2, .4), (0, .4), (1, .4), (0, 1)])
    # still being built
    for a, b in (((x1 - 21, g - 1), (x1 - 12, 64)), ((x1 - 11, g - 1), (x1 - 3, 64))):
        c.line([a, b], 'G', False)
        c.line([(a[0] + 1, a[1]), (b[0] + 1, b[1])], 'E', False)
    for k in range(7):
        y = g - 5 - k * 6
        t = (g - 1 - y) / (g - 65)
        c.line([(x1 - 20 + 9 * t, y), (x1 - 11 + 8 * t, y)], 'G', False)
    c.rect(x1 + 2, g - 8, 9, 8, 'j')
    c.rect(x1 + 3, g - 7, 7, 6, 'v')
    c.rect(x1 + 3, g - 7, 7, 2, 'r')
    c.line([(x1 + 5, g - 3), (x1 + 5, g - 6)], 'r')
    pot(c, x0 - 9, g - 8, 11, 8, rng, 'flower')
    pot(c, x0 + 65, g - 7, 8, 7, rng, 'shrub')
    pot(c, x1 + 14, g - 9, 12, 9, rng, 'shrub')
    cat(c, x0 + 82, 4, loaf=True, delay=7)          # already moved in
    drift(c, ((22, 34, 11, 2), (6, 52, 13, 8), (40, 46, 12, 5)))
    spill(c, x0 + 8, x0 + 64)
    spill(c, x0 + 78, x0 + 95)


# Each app has its own flag colour and mark: compass, play button, parcel, wheel.
APPS = [
    ('Discoverly', 'GEO', 'r', 'q', [
        '...wwwww...', '..w.....w..', '.w.....w.w.', 'w.....ww..w', 'w...www...w', 'w...www...w', 'w...www...w', 'w..ww.....w', '.w.w.....w.', '..w.....w..', '...wwwww...']),
    ('MaxProof', 'Shoppable video', '3', '4', [
        '.wwwwwwwww.', 'wwwwwwwwwww', 'www.wwwwwww', 'www...wwwww', 'www.....www', 'www......ww', 'www.....www', 'www...wwwww', 'www.wwwwwww', 'wwwwwwwwwww', '.wwwwwwwww.']),
    ('ShipLedger', '3PL', 'M', 'i', [
        '.....w.....', '...wwwww...', '.wwwwwwwww.', 'w.wwwwwww.w', 'ww..www..ww', 'wwww.w.wwww', 'wwwww.wwwww', 'wwwww.wwwww', '.wwww.wwww.', '...ww.ww...', '.....w.....']),
    ('StockSteer', 'Inventory', '5', '6', [
        '.....w.....', '.w.wwwww.w.', '..w..w..w..', '.w.w.w.w.w.', '.w..www..w.', 'wwwwwwwwwww', '.w..www..w.', '.w.w.w.w.w.', '..w..w..w..', '.w.wwwww.w.', '.....w.....']),
]


def banner(c, x, y, h, col, dark, mark, wave=0):
    """A nobori: tall flag held out by a rod, laced to its pole."""
    c.rect(x, y - 3, 1, GROUND - y + 3, 'G')
    c.rect(x - 1, y - 4, 3, 1, 'o')
    c.rect(x, y - 1, 17, 1, 'G')
    m = Art(c.w, c.h)
    m.rect(x + 1, y, 16, h, col)
    m.rect(x + 16, y, 1, h, dark)
    m.rect(x + 1, y + h - 1, 16, 1, dark)
    m.fill({(i, j) for i, j in rect(x + 2, y + 18, 14, h - 23) if (i + j - wave) % 6 < 3}, dark)
    m.sprite(x + 3, y + 3, mark)
    m.rect(x + 2, y + 16, 14, 1, 'w')
    m.rect(x + 2, y + h - 4, 14, 1, 'w')
    for (px, py), ch in m.g.items():
        low = (py - y) / h
        c.fill({(px + (round(1.3 * math.sin(low * 5 - wave * 1.6) * low) if wave else 0), py)}, ch)
    for j in range(2, h, 6):
        c.fill({(x + 1, y + j)}, 'w')


def parcel(c, x, y, w, h):
    c.rect(x, y, w, h, 'j')
    c.rect(x + 1, y + 1, w - 2, h - 2, 'E')
    c.rect(x + w - 3, y + 1, 2, h - 2, 'F')
    c.rect(x + 1, y + h - 2, w - 2, 1, 'F')
    c.rect(x + w // 2 - 1, y + 1, 2, h - 2, 'Z')
    c.rect(x + 2, y + h - 4, 3, 1, 'G')


def shopify(c, rng):
    """One shop, four products: a flag and a window for each."""
    g = GROUND
    x0, x1 = 40, 166
    tree(c, 178, g, .74, rng, .03)
    # upper floor: four lit windows
    framed(c, x0 + 3, 19, x1 - x0 - 6, 26, 'H')
    c.rect(x0 + 4, 20, x1 - x0 - 8, 2, 'I')
    c.rect(x0, 13, x1 - x0, 6, 'j')
    c.rect(x0 + 1, 14, x1 - x0 - 2, 4, 'g')
    c.rect(x0 + 1, 14, x1 - x0 - 2, 1, 'v')
    c.rect(x0 + 1, 17, x1 - x0 - 2, 1, 'h')
    for k in range(4):
        wx = x0 + 8 + k * 29
        pane(c, wx, 25, 22, 14, 2, 1)
        c.rect(wx - 2, 40, 26, 3, 'j')            # window box
        c.rect(wx - 1, 41, 24, 1, 'F')
        for i in range(wx - 1, wx + 23):
            top = rng.range(0, 2)
            c.fill({(i, 40 - j) for j in range(top + 1)}, 'M')
            c.fill({(i, 40 - top)}, rng.pick('LLMPkp'))
    # fascia with the name
    framed(c, x0 - 2, 44, x1 - x0 + 4, 22, '1', '0')
    c.rect(x0 - 1, 45, x1 - x0 + 2, 1, '2')
    c.rect(x0 - 1, 63, x1 - x0 + 2, 1, 'o')
    c.fill(pixels('Shopify Apps', 'title', (x0 + x1) // 2 - width('Shopify Apps', 'title') // 2, 60), 'Y')
    # ground floor
    framed(c, x0, 65, x1 - x0, g - 65, 'I')
    c.rect(x0 + 1, g - 9, x1 - x0 - 2, 9, 'h')
    c.rect(x0 + 1, g - 9, x1 - x0 - 2, 1, 'g')
    c.rect(x0 + 1, g - 2, x1 - x0 - 2, 2, 'i')
    for wx in (x0 + 5, x1 - 45):
        pane(c, wx, 79, 40, 22, 2, 1)
        c.rect(wx + 1, 93, 38, 1, 'G')
        for k in range(4):                    # goods on the shelf
            gx = wx + 3 + k * 9 + (k > 1)
            kind = (k + (wx > 80)) % 4
            if kind == 0:
                c.sprite(gx, 87, ['.jj...', 'j..j..', 'rrrrr.', 'rwrrr.', 'rrrrq.', 'rrrrq.'])
            elif kind == 1:
                c.sprite(gx, 88, ['.oo.', '4334', '4344', '4334', '4444'])
            elif kind == 2:
                c.sprite(gx, 86, ['..K..', '.KpK.', '..K..', '..M..', '.LM..', '.www.', '.vww.'])
            else:
                c.sprite(gx, 89, ['EEZEE', 'EEZEF', 'EEZEF', 'FFZFF'])
        c.rect(wx + 1, 99, 38, 1, 'x')
    dx = (x0 + x1) // 2 - 14
    c.rect(dx, 77, 28, g - 77, 'j')
    for k in (0, 1):
        pane(c, dx + 2 + k * 13, 79, 11, g - 81, 1, 1, 'i')
        c.rect(dx + 11 + k * 5, 93, 1, 5, 'o')
    awning(c, x0 - 3, 66, x1 - x0 + 6, 9, 10, 'L', 'M', 'w', 'v')
    # flags
    for k, (_, _, col, dark, mark) in enumerate(APPS):
        def flag(a, f, k=k, look=(col, dark, mark)):
            banner(a, (2, 21, x1 + 2, x1 + 21)[k], 58 + (k % 2) * 4, 42, *look, wave=f)
        gust = [(1, .22), (2, .22), (3, .22)]
        c.act(flag, [(0, 1.6)] + gust * 3 + [(0, 1.4)], 5 - k * .35)
    # today's orders
    parcel(c, x1 - 46, g - 11, 15, 11)
    parcel(c, x1 - 44, g - 20, 11, 9)
    parcel(c, x1 - 30, g - 9, 12, 9)
    cat(c, x0 + 30, g - 13, GINGER, delay=3)
    drift(c, ((190, 34, 12, 4), (170, 30, 14, 9)))
    spill(c, x0 + 6, x1 - 6)


def board(c, cx, y, name, font='stall', pad=7, fill='Y', rim='G', ink='1', low='Z'):
    """A name board centred on cx."""
    w, h = width(name, font) + 2 * pad, cap(font) + 9
    x = cx - w // 2
    framed(c, x, y, w, h, fill, rim)
    c.rect(x + 1, y + h - 2, w - 2, 1, low)
    c.fill(pixels(name, font, x + pad, y + cap(font) + 4), ink)


def thatch(c, x0, x1, y0, y1, inset, rng):
    """A thick straw roof with a rounded ridge."""
    m = poly([(x0 + inset, y0 + 2), (x0 + inset + 3, y0), (x1 - inset - 3, y0), (x1 - inset, y0 + 2), (x1, y1), (x0, y1)])
    c.fill(m, 'F')
    mid = (x0 + x1) / 2
    for x, y in sorted(m):
        t = (y - y0) / (y1 - y0)
        lane = int((x - mid) / (1 - .32 * (1 - t)) + 400)
        if lane % 3 == 0 and dither(lane * 5, y // 5) < .62:
            c.fill({(x, y)}, 'E')
        elif lane % 5 == 1 and dither(lane * 3, y // 4 + 2) < .55:
            c.fill({(x, y)}, 'G')
    c.fill(edge(m), 'G')
    c.rect(x0, y1, x1 - x0 + 1, 4, 'G')
    for x in range(x0 + 1, x1):
        c.fill({(x, y1 + 1), (x, y1 + 2)}, 'E' if x % 3 else 'F')
    c.rect(x0 + inset - 2, y0 - 3, x1 - x0 - 2 * inset + 5, 4, 'G')
    c.rect(x0 + inset - 1, y0 - 2, x1 - x0 - 2 * inset + 3, 2, 'F')
    for x in range(x0 + inset + 6, x1 - inset - 2, 14):
        c.rect(x, y0 - 4, 3, 6, 'G')
        c.rect(x + 1, y0 - 3, 1, 4, 'E')


def bubble(c, x, y, w, col, bars, tail):
    """Speech bubble with a voice trace in it."""
    h = 13
    c.rect(x + 1, y, w - 2, h, col)
    c.rect(x, y + 1, w, h - 2, col)
    for k in range(3):
        c.rect(tail, y + h + k, 3 - k, 1, col)
    for i, b in enumerate(bars):
        c.rect(x + 3 + i * 2, y + h // 2 - b // 2, 1, b, 'w')


def meeting(c, rng):
    """A tea house where three cats talk, each in its own colour."""
    g = GROUND
    x0, x1 = 15, 123
    # room
    c.rect(x0, 40, x1 - x0, g - 40, 'j')
    c.rect(x0 + 1, 41, x1 - x0 - 2, g - 42, 'Y')
    c.rect(x0 + 1, 84, x1 - x0 - 2, 14, 'Z')
    for x in range(x0 + 9, x1 - 4, 18):           # shoji behind
        c.rect(x, 64, 1, 20, 'Z')
    for y in (64, 74, 84):
        c.rect(x0 + 1, y, x1 - x0 - 2, 1, 'Z' if y < 84 else 'O')
    # floor
    c.rect(x0 - 4, 98, x1 - x0 + 8, 4, 'j')
    c.rect(x0 - 3, 99, x1 - x0 + 6, 2, 'E')
    c.rect(x0 - 1, 102, x1 - x0 + 2, g - 102, 'j')
    planks(c, x0, 102, x1 - x0, g - 102, 9)
    # lintel, posts
    c.rect(x0, 41, x1 - x0, 5, 'G')
    c.rect(x0, 42, x1 - x0, 2, 'F')
    for x in (x0, x1 - 5):
        c.rect(x, 41, 5, 57, 'j')
        c.rect(x + 1, 41, 3, 57, 'F')
        c.rect(x + 1, 41, 1, 57, 'E')
    thatch(c, 3, 135, 15, 38, 20, rng)
    board(c, 69, 41, 'meeting')
    for x in (x0 + 8, x1 - 17):
        c.rect(x + 4, 43, 1, 4, 'j')
        paper_lantern(c, x, 48, 9, 12, 'r', 'q', 's')
    # the meeting: one speaks at a time, and the trace takes the speaker's colour
    voices = [(22, 'r', 31, (3, 5, 9, 5, 7, 3, 5, 9, 5, 3, 3)), (55, '3', 68, (3, 3, 5, 3, 7, 9, 7, 5, 3, 5, 3)), (88, 'M', 105, (5, 9, 5, 3, 5, 3, 7, 5, 9, 5, 3))]
    for k, (x, col, tail, bars) in enumerate(voices):
        def voice(a, f, k=k, x=x, col=col, tail=tail, bars=bars):
            shift = [bars, (1,) * 11, bars[3:] + bars[:3], bars[7:] + bars[:7], tuple(max(1, b - 4) for b in bars[5:] + bars[:5])]
            bubble(a, x, 66, 27, col, shift[f], tail)
        talk = [(2, .18), (3, .18), (0, .18), (4, .18)] * 4
        c.act(voice, [(1, 3.2 * k)] * (k > 0) + talk + [(1, 3.2 * (2 - k) + .32)])
    cat(c, 27, 85, delay=2)
    cat(c, 64, 85, BLACK, delay=5)
    cat(c, 101, 85, GINGER, flip=True, delay=8)
    for x in (45, 83):                            # tea
        c.rect(x, 93, 12, 5, 'j')
        c.rect(x + 1, 94, 10, 1, 'r')
        c.rect(x + 1, 95, 10, 3, 's')
        c.rect(x + 4, 90, 4, 3, 'v')
        c.rect(x + 4, 90, 4, 1, 'M')
    pot(c, 1, g - 8, 10, 8, rng, 'grass')
    pot(c, 126, g - 9, 11, 9, rng, 'flower')
    spill(c, x0 + 6, x1 - 6)


def bid(c, rng):
    """A scrivener's: proposals drawn up, stamped and set out to read."""
    g = GROUND
    x0, x1 = 10, 90
    tree(c, 109, g, .7, rng, .02, rise=35)
    # house
    framed(c, x0 + 2, 30, x1 - x0 - 4, g - 30, 'H')
    c.rect(x0 + 3, 31, x1 - x0 - 6, 3, 'I')
    tiles(c, x0 - 6, x1 + 6, 15, 28, 13)
    for x in (x0 + 2, x1 - 5):
        c.rect(x, 34, 3, 63, 'j')
        c.rect(x + 1, 34, 1, 63, 'F')
    board(c, 50, 34, 'bid', 'title', 9)
    for x in (x0 + 6, x1 - 15):
        c.rect(x + 4, 34, 1, 5, 'j')
        paper_lantern(c, x, 40, 9, 12, 'Y', 'Z', 'P')
    # the open front, shelves of case files behind the counter
    c.rect(x0 + 5, 61, x1 - x0 - 10, 32, 'j')
    c.rect(x0 + 6, 62, x1 - x0 - 12, 31, 'Y')
    c.rect(x0 + 6, 82, x1 - x0 - 12, 11, 'Z')
    x, k = x0 + 8, 0
    while x < x1 - 10:
        w, h, col = ((3, 9, 'r'), (2, 8, '3'), (3, 10, 'M'), (2, 9, 'Z'), (3, 8, '5'), (2, 10, 'h'), (3, 9, 'E'))[k % 7]
        if k % 8 != 5:
            c.rect(x, 81 - h, w, h, col)
            c.rect(x, 81 - h + 2, w, 1, 'w')
        x, k = x + w + (k % 4 == 3), k + 1
    c.rect(x0 + 6, 81, x1 - x0 - 12, 1, 'G')
    cloth(c, x0 + 6, 62, x1 - x0 - 12, 7, 4, '2', '1')
    for i in range(4):
        c.sprite(x0 + 13 + i * 17, 64, ['.w.', 'w.w', '.w.'])
    # counter: the clerk, the seal, the pile
    planks(c, x0 + 3, 97, x1 - x0 - 6, g - 97, 8)
    c.rect(x0, 92, x1 - x0, 5, 'j')
    c.rect(x0 + 1, 93, x1 - x0 - 2, 2, 'E')
    c.rect(x0 + 1, 95, x1 - x0 - 2, 1, 'F')
    cat(c, 19, 80, delay=6)
    c.rect(34, 90, 20, 2, 'w')
    c.rect(34, 91, 20, 1, 'V')
    c.rect(36, 90, 5, 1, 'r')
    c.rect(46, 90, 5, 1, 'r')
    grip = ['..jjj..', '.jEEOj.', '.jYEOj.', '..jEj..', '..jEj..', '.jEEOj.', '.jYEOj.', '.jYEOj.', '.jEEOj.', 'jjjjjjj', 'jrrrqqj', 'jjjjjjj']
    c.act(lambda a, f: a.sprite(45 - f * 2, 78 - f * 3, grip), [(0, 1.6), (1, .3), (2, .7), (1, .12)])
    for k in range(5):
        c.rect(61 + (k * 7) % 3, 90 - k * 2, 19, 2, 'w')
        c.rect(61 + (k * 7) % 3, 91 - k * 2, 19, 1, 'V')
    # the finished proposal on an easel
    for a, b in (((99, g - 1), (104, 62)), ((133, g - 1), (128, 62))):
        c.line([a, b], 'G', False)
        c.line([(a[0] + 1, a[1]), (b[0] + 1, b[1])], 'E', False)
    c.rect(96, 100, 41, 3, 'j')
    c.rect(97, 100, 39, 1, 'E')
    c.rect(97, 101, 39, 1, 'F')
    c.rect(98, 54, 37, 46, 'j')
    c.rect(99, 55, 35, 44, 'w')
    c.rect(99, 97, 35, 2, 'v')
    c.rect(103, 59, 20, 2, '1')
    nodes = [(106, 71), (116, 66), (116, 76), (127, 71)]
    for a, b in ((0, 1), (0, 2), (1, 3), (2, 3)):
        c.line([nodes[a], nodes[b]], 'x', False)
    for k, (x, y) in enumerate(nodes):
        c.fill(ellipse(x, y, 2.6), '3' if k % 3 else 'M')
    for y, w in ((84, 26), (87, 15), (90, 17), (93, 13)):
        c.rect(103, y, w, 1, 'g')
    c.fill(ellipse(126, 90, 6.4), 'r')
    c.sprite(123, 87, SEAL)
    pot(c, 0, g - 8, 10, 8, rng, 'flower')
    spill(c, x0 + 8, x1 - 8)
    drift(c, ((118, 26, 12, 3), (98, 34, 14, 10)))


def gable(c, x0, x1, top, eave, wall):
    """A karahafu, the curved gable of a festival cart, in green copper."""
    mid, half = (x0 + x1) / 2, (x1 - x0) / 2
    for x in range(x0, x1 + 1):
        u = abs(x - mid) / half
        y = round(eave - (eave - top) * ((1 + math.cos(math.pi * u)) / 2) ** 1.2 - 3 * max(0, (u - .8) / .2) ** 2)
        seam = round(x - mid) % 7 == 0
        for k, ch in enumerate('jLMMMjoGj'):
            c.fill({(x, y + k)}, 'i' if seam and ch == 'M' else 'w' if seam and ch == 'L' else ch)
        if u < .86:
            c.rect(x, y + 9, 1, max(0, eave + 6 - y), wall)


def wheel(c, x, y, r):
    for k, ch in ((.3, 'j'), (1.3, 'E'), (3.3, 'G')):
        c.fill(ellipse(x, y, r - k), ch)
    for dx, dy in ((1, 0), (0, 1), (.7, .7), (.7, -.7)):
        c.line([(x - dx * (r - 3), y - dy * (r - 3)), (x + dx * (r - 3), y + dy * (r - 3))], 'E', False)
    c.fill(ellipse(x, y, 2.2), 'j')
    c.fill(ellipse(x, y, 1), 'o')


BRUSH = ['..j..', '..r..', '..r..', '..r..', '.oOo.', '.111.', '.111.', '..1..']
LENS = ['.......oo', '......oo.', '..nnnoo..', '.nUUUn...', 'nUwUUUn..', 'nUwUUUn..', 'nUUUUUn..', '.nUUUn...', '..nnn....']
ROBOT = [              # its eyes and lamp (n) light up when a sheet passes
    '......n......', '......j......', '..jjjjjjjjj..', '.jgggggggvvj.', '.jg0000000hj.', 'jjg0n000n0hjj', 'jhg0n000n0hhj', 'jjg0000000hjj',
    '.jhhhhhhhhij.', '..jjjjjjjjj..', '...jhhhhij...', '..jhhnhhhij..', '..jhhhhhhij..', '..jjjjjjjjj..']


def flow_kit(c, rng):
    """A cart where a sheet passes from one to the next: written, read twice, then checked by machine."""
    g = GROUND
    x0, x1 = 13, 125
    tree(c, 112, 66, .72, rng, 0, False)
    # opening, posts
    c.rect(x0, 38, x1 - x0, 58, 'j')
    c.rect(x0 + 1, 39, x1 - x0 - 2, 56, 'Y')
    c.rect(x0 + 1, 76, x1 - x0 - 2, 18, 'Z')
    gable(c, 3, 135, 3, 28, 'F')
    c.rect(x0 - 4, 38, x1 - x0 + 8, 5, 'j')
    c.rect(x0 - 3, 39, x1 - x0 + 6, 2, 'r')
    c.rect(x0 - 3, 41, x1 - x0 + 6, 1, 'q')
    for x in (x0 - 4, x1 + 1):
        c.rect(x, 39, 3, 3, 'o')
    for x in (x0, x1 - 5):
        c.rect(x, 43, 5, g - 43, 'j')
        c.rect(x + 1, 43, 3, g - 44, 'r')
        c.rect(x + 3, 43, 1, g - 44, 'q')
    cloth(c, x0 + 5, 44, x1 - x0 - 10, 8, 6, '3', '4', slit=2)
    for i in range(6):
        c.sprite(x0 + 9 + i * 17, 47, ['..ww....', '.w..w..w', 'w....ww.'])
    c.sprite(63, 11, ['ooo.......ooo', 'oOOoo.o.ooOOo', '.ooOOoOoOOoo.', '...ooOOOoo...', '.....oOo.....', '.....oOo.....', '......o......'])
    board(c, 69, 26, 'flow-kit', 'stall', 7)
    # shelf with the staff on it
    c.rect(x0 + 5, 69, x1 - x0 - 10, 3, 'j')
    c.rect(x0 + 5, 69, x1 - x0 - 10, 1, 'E')
    at = [30, 56, 82, 108]
    for x, coat, delay in zip(at, (WHITE, BLACK, GINGER), (3, 6, 1)):
        cat(c, x - 4, 56, coat, delay=delay)
    # cart
    c.rect(x0 - 3, 93, x1 - x0 + 6, 4, 'j')
    c.rect(x0 - 2, 94, x1 - x0 + 4, 1, 'i')
    c.rect(x0 + 2, 97, x1 - x0 - 4, 11, 'j')
    c.rect(x0 + 3, 97, x1 - x0 - 6, 10, 'F')
    for i in range(5):
        for j in range(2):
            framed(c, 47 + i * 9, 97 + j * 5, 9, 5, 'E', 'G')
            c.fill({(51 + i * 9, 99 + j * 5)}, 'j')
    for x in (32, 106):
        wheel(c, x, 102, 9)

    pitch, steps = 26, (0, 1, 3, 6, 10, 14, 18, 21, 23, 25, 26, 26)

    def sheets(a, f):
        t = Art(c.w, c.h)
        for k in range(-1, 4):
            x, y, done = at[0] + pitch * k + steps[f], 83, k + 1
            framed(t, x - 4, y, 9, 10, 'w', 'M' if done == 4 else 'j')
            if done:
                t.rect(x - 2, y + 2, 5, 1, 'h')
                t.rect(x - 2, y + 4, 4, 1, 'h')
            if done in (2, 3):
                t.rect(x - 2, y + 6, 2, 2, 'r')
            if done == 3:
                t.rect(x + 1, y + 6, 2, 2, '3')
            if done == 4:
                t.sprite(x - 2, y + 5, ['....M', '...M.', 'M.M..', '.M...'])
        for x in range(steps[f] % 13, c.w, 13):
            t.rect(x, 94, 3, 1, 'g')
        for (x, y), ch in t.g.items():
            if x0 + 5 <= x < x1 - 5:
                a.fill({(x, y)}, ch)
    move = [(k, .06) for k in range(1, 10)]
    c.act(sheets, [(0, 1.5)] + move + [(10, .35), (11, .4)])

    def tools(a, f):
        y = 72 + 5 * f
        a.sprite(at[0] - 2, y, BRUSH)
        a.sprite(at[1] - 3, y, LENS, {'n': 'r'})
        a.sprite(at[2] - 3, y, LENS, {'n': '3'})
        a.rect(at[3] - 1, 72, 3, 3 + 5 * f, 'g')
        a.rect(at[3] - 4, y + 3, 9, 3, 'j')
        a.rect(at[3] - 3, y + 4, 7, 1, 'M')
        a.sprite(at[3] - 6, 55, ROBOT, {'n': 'TL'[f]})
    c.act(tools, [(0, 1.5 + .54 + .35), (1, .4)])
    pot(c, 0, g - 7, 9, 7, rng, 'shrub')
    parcel(c, 128, g - 9, 10, 9)
    spill(c, x0 + 6, x1 - 6)
    drift(c, ((128, 12, 13, 6), (116, 6, 15, 1)))


# ── the end of the lane ──────────────────────────────────────────────────────
def tuft(c, x, rng, n=5):
    for k in range(n):
        h = rng.range(2, 6)
        c.line([(x + k * 2, GROUND - 1), (x + k * 2 + rng.range(-1, 1), GROUND - h)], rng.pick('MML'), False)


def signpost(c, rng):
    """A finger post pointing on to everything else."""
    g = GROUND
    label = 'All repositories'
    w = width(label, 'stall') + 34
    x, y = 104 - w // 2 - 6, 66
    tree(c, 176, g, .62, rng, .02)
    c.rect(100, 58, 6, g - 58, 'j')
    c.rect(101, 58, 4, g - 58, 'F')
    c.rect(101, 58, 1, g - 58, 'E')
    c.rect(99, 56, 8, 3, 'j')
    c.rect(100, 56, 6, 1, 'E')
    tip = [(x, y), (x + w, y), (x + w + 13, y + 11), (x + w, y + 22), (x, y + 22), (x + 5, y + 11)]
    c.poly(tip, 'G')
    inner = poly([(x + 2, y + 1), (x + w, y + 1), (x + w + 11, y + 11), (x + w, y + 21), (x + 2, y + 21), (x + 7, y + 11)])
    c.fill(inner, 'Y')
    c.fill({(a, b) for a, b in inner if b >= y + 20}, 'Z')
    c.fill(pixels(label, 'stall', x + 14, y + 16), '1')
    ax = x + w - 11                                # arrow
    c.rect(ax, y + 10, 13, 2, 'r')
    for k in range(5):
        c.rect(ax + 8 + k, y + 6 + k, 2, 1, 'r')
        c.rect(ax + 8 + k, y + 15 - k, 2, 1, 'r')
    cat(c, 82, g - 13, delay=4)
    drift(c, ((180, 66, 9, 2), (170, 72, 11, 7)))
    for tx in (30, 108, 128):
        tuft(c, tx, rng)
    pot(c, 54, g - 9, 12, 9, rng, 'flower')


X_MARK = ['www....ww', '.www..ww.', '..www.w..', '...www...', '...www...', '..w.www..', '.ww..www.', 'ww....www']


def postbox(c, rng):
    """A pillar box, and the address to write to."""
    g = GROUND
    label = '@JahsehLiu'
    tree(c, 26, g, .62, rng, -.02)
    # board
    w = width(label, 'stall') + 33
    x, y = 82, 66
    for px in (x + 14, x + w - 18):
        c.rect(px, y + 20, 4, g - y - 20, 'j')
        c.rect(px + 1, y + 20, 2, g - y - 20, 'F')
    framed(c, x, y, w, 23, 'Y', 'G')
    c.rect(x + 1, y + 21, w - 2, 1, 'Z')
    c.rect(x + 5, y + 4, 15, 15, '1')
    c.sprite(x + 8, y + 7, X_MARK)
    c.fill(pixels(label, 'stall', x + 26, y + 16), '1')
    # pillar box
    bx = 54
    c.rect(bx - 1, g - 5, 25, 5, 'j')
    c.rect(bx, g - 4, 23, 3, 'i')
    c.rect(bx + 1, 66, 21, g - 70, 't')
    c.rect(bx + 2, 66, 19, g - 71, 'r')
    c.rect(bx + 3, 66, 3, g - 71, 'u')
    c.rect(bx + 15, 66, 6, g - 71, 'q')
    c.rect(bx + 19, 66, 2, g - 71, 's')
    c.fill({(i, j) for i, j in ellipse(bx + 11, 66, 11, 9) if j <= 66}, 't')
    dome = {(i, j) for i, j in ellipse(bx + 11, 66, 10, 8) if j <= 65}
    c.fill(dome, 'r')
    c.fill({(i, j) for i, j in dome if i < bx + 8 and j > 58}, 'u')
    c.fill({(i, j) for i, j in dome if i > bx + 15}, 'q')
    c.rect(bx + 9, 55, 5, 3, 't')
    c.rect(bx + 10, 55, 3, 2, 'r')
    c.rect(bx - 1, 66, 25, 4, 't')
    c.rect(bx, 67, 23, 2, 'r')
    c.rect(bx + 1, 67, 6, 1, 'u')
    c.rect(bx + 4, 74, 15, 5, 't')                 # slot
    c.rect(bx + 5, 75, 13, 3, '0')

    def letter(a, f):                              # and a letter going in
        if f < 3:
            a.rect(bx + 7, 71 + f * 2, 10, 6 - f * 2, 'w')
            a.rect(bx + 7, 71 + f * 2, 10, 1, 'v')
            a.fill({(bx + 7 + k, 71 + f * 2 + min(k, 9 - k)) for k in range(10) if min(k, 9 - k) < 6 - f * 2}, 'v')
            if f == 0:
                a.rect(bx + 11, 74, 2, 2, 'r')
    c.act(letter, [(0, 3.4), (1, .12), (2, .12), (3, 1.6), (2, .12), (1, .12)])
    c.rect(bx + 6, 84, 11, 11, 'w')                # collection plate
    c.rect(bx + 6, 84, 11, 1, 'v')
    c.sprite(bx + 8, 86, ['rrrrrrr', '.......', 'rrrrrrr', '...r...', '...r...', '...r...', '...r...'])
    cat(c, x + w - 34, g - 8, BLACK, loaf=True, delay=9)
    drift(c, ((20, 64, 10, 4), (10, 74, 12, 9)))
    for tx in (38, 118, 140):
        tuft(c, tx, rng)


# ── captions ─────────────────────────────────────────────────────────────────
def about_clappaw(c, y):
    line(c, 'PRIVATE · IN DEV', 'bold', c.w // 2, y, '&')
    for k, s in enumerate(wrap('Pet AI agent with 3-tier memory, deterministic tools, medical guardrails and an eval loop.', 'body', 196)):
        line(c, s, 'body', c.w // 2, y + 15 + k * 13, 'A')
    line(c, 'FastAPI · Postgres · Flutter', 'body', c.w // 2, y + 56, 'B')


def about_shopify(c, y):
    line(c, '0→1 PRODUCTS', 'bold', c.w // 2, y, '&')
    for k, (name, what, col, dark, mark) in enumerate(APPS):
        x, top = (5, 5, 114, 114)[k], y + 9 + (k % 2) * 28
        c.rect(x, top, 17, 17, col)
        c.rect(x, top + 16, 17, 1, dark)
        c.sprite(x + 3, top + 3, mark)
        c.fill(pixels(name, 'bold', x + 22, top + 7), 'A')
        c.fill(pixels(what, 'body', x + 22, top + 18), 'B')


def about(s):
    return lambda c, y: line(c, s, 'body', c.w // 2, y, 'A')


# name: width, height, rows cut from the top, picture, caption, seed
SHOPS = {
    'clappaw': (207, 196, 0, clappaw, about_clappaw, 7),
    'shopify': (207, 196, 0, shopify, about_shopify, 11),
    'meeting': (138, 142, 0, meeting, about('local diarization + RAG'), 5),
    'bid': (138, 142, 0, bid, about('LangGraph proposal agent'), 9),
    'flow-kit': (138, 142, 0, flow_kit, about('multi-agent workflow'), 3),
    'repositories': (207, 74, 46, signpost, None, 21),
    'x': (207, 74, 46, postbox, None, 23),
}


def slice_(name):
    w, h, top, draw, words, seed = SHOPS[name]
    rng = Rng(seed)
    c = Art(w, h + top)
    paving(c, rng)
    draw(c, rng)
    if words:
        words(c, GROUND + 22)
    return c.crop(0, top, w, h)
