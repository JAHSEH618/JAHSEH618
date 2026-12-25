"""Whole pixels: the palette, shapes cut into pixels, and the outline of a set of pixels
as an SVG path. Standard library only.
"""
import math
from functools import lru_cache

# char: (day, night). The heroine and the blossom are typed with these.
PALETTE = {
    # hair and ink
    '0': ('#0c0b28', '#0b0a24'), '1': ('#1e1e49', '#1f1e4b'), '2': ('#30316f', '#343478'),
    '3': ('#4a43b4', '#5a50c8'), '4': ('#28329b', '#2b359f'), '5': ('#6c3caa', '#6f40b0'),
    '6': ('#3b2475', '#3b2475'), '7': ('#9c66d3', '#9c66d3'), '8': ('#e2c9f6', '#e2c9f6'),
    # skin
    'a': ('#fff4ee', '#fdeeee'), 'b': ('#fee1d7', '#f9dad5'), 'c': ('#fbc3b3', '#f1b9b2'),
    'd': ('#f29b97', '#e59298'), 'e': ('#d5637a', '#c85d7c'), 'f': ('#8c2d58', '#7f2a5c'),
    '9': ('#fdcac8', '#f7c2c6'),
    # cardigan red
    'u': ('#f8566f', '#ee4f72'), 'r': ('#e0254b', '#cc2350'), 'q': ('#bd1a42', '#a81a49'),
    's': ('#8b1239', '#7a1342'), 't': ('#4b0b34', '#430d3a'),
    # slate and gold
    'g': ('#aba6c6', '#9b96c0'), 'h': ('#8b83a8', '#7b74a3'), 'i': ('#5d5484', '#514a80'),
    'j': ('#332c5f', '#2e285c'), 'o': ('#d98c51', '#d08a5a'), 'O': ('#a4603f', '#96583f'),
    # white and lavender
    'w': ('#ffffff', '#f7f3ff'), 'W': ('#f3edf9', '#e4dcf5'), 'v': ('#d9cde8', '#c6b9e2'),
    'V': ('#b5a6d3', '#9f91ca'), 'x': ('#8576b5', '#7567ad'),
    # blossom
    'p': ('#ffe4ec', '#ffdce8'), 'P': ('#ffb3c6', '#ffabc4'), 'k': ('#fa8bad', '#f283aa'),
    'K': ('#ea5287', '#df4d87'), 'l': ('#a5376f', '#9c3a78'),
    # bark
    'n': ('#5f2b5b', '#6a3a74'), 'N': ('#3b1542', '#472457'), 'm': ('#8d5a6c', '#92668a'),
}


def colour(ch, night):
    return PALETTE[ch][1 if night else 0]


# ── colour ───────────────────────────────────────────────────────────────────
@lru_cache(None)
def linear(h):
    return tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5))


@lru_cache(None)
def lab(h):
    """Oklab, where equal steps look equal."""
    r, g, b = linear(h)
    l, m, s = ((x * r + y * g + z * b) ** (1 / 3) for x, y, z in ((.4122, .5363, .0515), (.2119, .6807, .1074), (.0883, .2817, .6300)))
    return .2105 * l + .7936 * m - .0041 * s, 1.978 * l - 2.4286 * m + .4506 * s, .0259 * l + .7828 * m - .8087 * s


def limit(px, n):
    """Redraw a picture with n colours: the two most alike are merged until n remain."""
    count = {}
    for c in px.values():
        count[c] = count.get(c, 0) + 1
    alike = {}
    for c in sorted(count, key=lambda c: (-count[c], c)):   # shades nobody can tell apart go together at once
        alike.setdefault(tuple(int(v * 55 + 99.5) for v in lab(c)), []).append(c)
    group = {}
    for m in alike.values():
        k = sum(count[c] for c in m)
        group[m[0]] = [lab(m[0]), k ** .6, k, m]

    def cost(a, b):
        (p, v, _, _), (q, w, _, _) = group[a], group[b]
        return v * w / (v + w) * sum((i - j) ** 2 for i, j in zip(p, q))

    def nearest(a):
        return min((cost(a, b), b) for b in group if b != a)
    near = {c: nearest(c) for c in group}
    while len(group) > n:
        a = min(near, key=lambda c: (near[c][0], c))
        b = near[a][1]
        if group[b][2] > group[a][2]:
            a, b = b, a                                # the larger one keeps its name
        (p, v, i, m), (q, w, j, o) = group[a], group.pop(b)
        group[a] = [tuple((x * v + y * w) / (v + w) for x, y in zip(p, q)), v + w, i + j, m + o]
        del near[b]
        for c in list(near):
            if c == a or near[c][1] in (a, b):
                near[c] = nearest(c)
            else:
                k = cost(c, a)
                if k < near[c][0]:
                    near[c] = (k, a)
    to = {}
    for p, _, _, members in group.values():
        real = min(members, key=lambda c: (sum((x - y) ** 2 for x, y in zip(lab(c), p)), c))
        to.update((c, real) for c in members)
    return {p: to[c] for p, c in px.items()}


# ── geometry ─────────────────────────────────────────────────────────────────
def spline(pts, n):
    """Catmull-Rom through pts, n steps from each to the next."""
    out = []
    for i, (p1, p2) in enumerate(zip(pts, pts[1:])):
        p0 = pts[i - 1] if i else (2 * p1[0] - p2[0], 2 * p1[1] - p2[1])
        p3 = pts[i + 2] if i + 2 < len(pts) else (2 * p2[0] - p1[0], 2 * p2[1] - p1[1])
        for s in range(n):
            t = s / n
            out.append(tuple(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t
                                    + (3 * b - a - 3 * c + d) * t ** 3)
                             for a, b, c, d in zip(p0, p1, p2, p3)))
    out.append(tuple(pts[-1]))
    return out


def poly(pts):
    """Set of pixels whose centres fall inside the polygon."""
    m = set()
    ys = [p[1] for p in pts]
    for y in range(math.floor(min(ys)), math.ceil(max(ys)) + 1):
        hits = []
        for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
            if (ay <= y) != (by <= y):
                hits.append(ax + (y - ay) * (bx - ax) / (by - ay))
        hits.sort()
        for a, b in zip(hits[::2], hits[1::2]):
            m.update((x, y) for x in range(math.ceil(a - 1e-6), math.floor(b + 1e-6) + 1))
    return m


def circle(cx, cy, r):
    return {(x, y) for y in range(math.floor(cy - r), math.ceil(cy + r) + 1)
            for x in range(math.floor(cx - r), math.ceil(cx + r) + 1)
            if ((x - cx) / r) ** 2 + ((y - cy) / r) ** 2 <= 1}


def stroke(pts, smooth=True):
    """One-pixel line without doubled corners."""
    if smooth and len(pts) > 2:
        pts = spline(pts, 16)
    cells = []
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        n = int(max(abs(bx - ax), abs(by - ay)) * 3) + 1
        for i in range(n + 1):
            c = (int(math.floor(ax + (bx - ax) * i / n + 0.5)), int(math.floor(ay + (by - ay) * i / n + 0.5)))
            if not cells or cells[-1] != c:
                cells.append(c)
    i = 1
    while i < len(cells) - 1:
        (a, b), (c, d), (e, f) = cells[i - 1:i + 2]
        if (a == c or b == d) and (c == e or d == f) and a != e and b != f:
            del cells[i]
        else:
            i += 1
    return cells


def grow(m, n=1):
    for _ in range(n):
        m = m | {(x + dx, y + dy) for x, y in m for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))}
    return m


def edge(m, steps=((1, 0), (-1, 0), (0, 1), (0, -1))):
    """Pixels of m that touch the outside."""
    return {(x, y) for x, y in m if any((x + dx, y + dy) not in m for dx, dy in steps)}


BAYER = [[0, 32, 8, 40, 2, 34, 10, 42], [48, 16, 56, 24, 50, 18, 58, 26], [12, 44, 4, 36, 14, 46, 6, 38],
         [60, 28, 52, 20, 62, 30, 54, 22], [3, 35, 11, 43, 1, 33, 9, 41], [51, 19, 59, 27, 49, 17, 57, 25],
         [15, 47, 7, 39, 13, 45, 5, 37], [63, 31, 55, 23, 61, 29, 53, 21]]


def dither(x, y):
    """Ordered threshold in 0..1; compare a coverage value against it."""
    return (BAYER[y % 8][x % 8] + 0.5) / 64


class Rng:
    """Tiny LCG, so every build draws the same picture."""

    def __init__(self, seed):
        self.s = seed

    def next(self):
        self.s = (self.s * 1103515245 + 12345) & 0x7fffffff
        return self.s >> 8

    def range(self, a, b):
        return a + self.next() % (b - a + 1)

    def uniform(self, a=0.0, b=1.0):
        return a + (b - a) * (self.next() % 10007) / 10006

    def chance(self, p):
        return self.uniform() < p

    def pick(self, seq):
        return seq[self.next() % len(seq)]


class Art:
    """A sparse grid of palette characters."""

    def __init__(self, w, h):
        self.w, self.h, self.g = w, h, {}

    def fill(self, m, ch, within=None):
        """Paint a set of pixels. `within` limits it to another set."""
        for p in m:
            if (within is None or p in within) and 0 <= p[0] < self.w and 0 <= p[1] < self.h:
                self.g[p] = ch

    def line(self, pts, ch):
        self.fill(stroke(pts), ch)

    def sprite(self, x, y, rows):
        """Rows of characters; '.' is transparent."""
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch != '.':
                    self.fill({(x + i, y + j)}, ch)


def outline(m):
    """Trace a pixel set into closed h/v loops (non-zero winding keeps holes)."""
    nxt = {}
    for x, y in m:                       # clockwise boundary edges
        if (x, y - 1) not in m:
            nxt.setdefault((x, y), []).append((x + 1, y))
        if (x + 1, y) not in m:
            nxt.setdefault((x + 1, y), []).append((x + 1, y + 1))
        if (x, y + 1) not in m:
            nxt.setdefault((x + 1, y + 1), []).append((x, y + 1))
        if (x - 1, y) not in m:
            nxt.setdefault((x, y + 1), []).append((x, y))
    out, px, py = [], 0, 0
    for start in sorted(nxt, key=lambda p: (p[1], p[0])):
        while nxt.get(start):
            loop, cur, d = [start], start, None
            while True:
                opts = nxt[cur]
                # at a pinch point turn right, so touching pixels stay separate loops
                pick = 0
                if len(opts) > 1 and d is not None:
                    right = (cur[0] - d[1], cur[1] + d[0])
                    pick = opts.index(right) if right in opts else 0
                to = opts.pop(pick)
                if not opts:
                    del nxt[cur]
                nd = (to[0] - cur[0], to[1] - cur[1])
                if nd == d:
                    loop[-1] = to
                else:
                    loop.append(to)
                d, cur = nd, to
                if cur == start:
                    break
            x0, y0 = loop[0]
            seg = 'm%d %d' % (x0 - px, y0 - py) if out else 'M%d %d' % (x0, y0)
            for (ax, ay), (bx, by) in zip(loop, loop[1:-1] if len(loop) > 2 else loop[1:]):
                seg += 'h%d' % (bx - ax) if ay == by else 'v%d' % (by - ay)
            out.append(seg + 'z')
            px, py = x0, y0
    return ''.join(out)
