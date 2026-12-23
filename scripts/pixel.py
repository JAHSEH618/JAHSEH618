"""A one-bit painter: shapes are rasterised to whole pixels, colours are single
characters looked up in a day or night palette, and the result is written out
as SVG outlines. Standard library only.
"""
import math

# One art pixel is two CSS pixels at the README's native width.
PX = 2

# char: (day, night). Every drawing on the page uses these and nothing else.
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
    # page lettering, sun and moon
    'A': ('#1e1e49', '#f3edff'), 'B': ('#5d5484', '#b9aee0'), '&': ('#c02a62', '#ff9dbb'),
    'D': ('#ffd9e3', '#5b55ad'), 'C': ('#ffe6ec', '#6f69c4'),
    # wood, plaster, roof tiles
    'E': ('#dba884', '#86607a'), 'F': ('#b87d62', '#65466a'), 'G': ('#7d4a4e', '#46345a'),
    'H': ('#fff7f0', '#6d659c'), 'I': ('#f1e2e4', '#575087'), 'J': ('#d9c6d6', '#443e71'),
    'Q': ('#8781b8', '#55508c'), 'R': ('#625d96', '#3e3a6c'), 'S': ('#433e72', '#2a274f'),
    # glass is sky by day and lamplight by night; so are the painted signs
    'T': ('#eef2ff', '#ffedbb'), 'U': ('#ced8f7', '#ffd384'), 'X': ('#9aa6dc', '#f0a162'),
    'Y': ('#fff9ec', '#fff1d2'), 'Z': ('#f2dfc2', '#ffd896'),
    # greenery, paving
    'L': ('#93c79c', '#5a957f'), 'M': ('#4f8b79', '#356a69'),
    '(': ('#efeaf7', '#2b2952'), ')': ('#d6cde7', '#3b386b'), '[': ('#b3a8d0', '#211f43'),
    # flower bed: grass, blades, taller blades
    '{': ('#e2f2dc', '#152530'), '}': ('#d6ebd1', '#192c36'), '|': ('#b4d9b3', '#26474a'),
    # lamplight on the ground and in the air; None is left out of that theme
    '=': ('#e6dff2', '#75585c'), '*': (None, '#2c2136'), '+': (None, '#46314a'),
    # bark
    'n': ('#5f2b5b', '#6a3a74'), 'N': ('#3b1542', '#472457'), 'm': ('#8d5a6c', '#92668a'),
}


def colour(ch, night):
    return PALETTE[ch][1 if night else 0]


# ── geometry ─────────────────────────────────────────────────────────────────
def spline(pts, closed=False, n=10):
    """Catmull-Rom through pts."""
    N, out = len(pts), []
    for i in range(N if closed else N - 1):
        p1, p2 = pts[i], pts[(i + 1) % N]
        p0 = pts[(i - 1) % N] if closed or i else (2 * p1[0] - p2[0], 2 * p1[1] - p2[1])
        p3 = pts[(i + 2) % N] if closed or i + 2 < N else (2 * p2[0] - p1[0], 2 * p2[1] - p1[1])
        for s in range(n):
            t = s / n
            out.append(tuple(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t
                                    + (3 * b - a - 3 * c + d) * t ** 3)
                             for a, b, c, d in zip(p0, p1, p2, p3)))
    if not closed:
        out.append(tuple(pts[-1]))
    return out


def poly(pts, smooth=False):
    """Set of pixels whose centres fall inside the polygon."""
    if smooth:
        pts = spline(pts, True)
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


def rect(x, y, w, h):
    return {(i, j) for j in range(y, y + h) for i in range(x, x + w)}


def ellipse(cx, cy, rx, ry=None):
    ry = rx if ry is None else ry
    return {(x, y) for y in range(math.floor(cy - ry), math.ceil(cy + ry) + 1)
            for x in range(math.floor(cx - rx), math.ceil(cx + rx) + 1)
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1}


def stroke(pts, smooth=True):
    """One-pixel line without doubled corners."""
    if smooth and len(pts) > 2:
        pts = spline(pts, False, 16)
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


def grow(m, n=1, diag=False):
    steps = [(1, 0), (-1, 0), (0, 1), (0, -1)] + ([(1, 1), (-1, 1), (1, -1), (-1, -1)] if diag else [])
    for _ in range(n):
        m = m | {(x + dx, y + dy) for x, y in m for dx, dy in steps}
    return m


def edge(m, steps=((1, 0), (-1, 0), (0, 1), (0, -1))):
    """Pixels of m that touch the outside."""
    return {(x, y) for x, y in m if any((x + dx, y + dy) not in m for dx, dy in steps)}


def move(m, dx, dy):
    return {(x + dx, y + dy) for x, y in m}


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


# ── canvas ───────────────────────────────────────────────────────────────────
class Art:
    """A sparse grid of palette characters."""

    def __init__(self, w, h):
        self.w, self.h, self.g = w, h, {}
        self.actors, self.petals = [], []         # see svg.py

    def __contains__(self, p):
        return p in self.g

    def fill(self, m, ch, within=None):
        """Paint a mask. `within` limits it to another mask; ch None erases."""
        for p in m:
            if within is None or p in within:
                if ch is None:
                    self.g.pop(p, None)
                elif 0 <= p[0] < self.w and 0 <= p[1] < self.h:
                    self.g[p] = ch
        return m

    def rect(self, x, y, w, h, ch, within=None):
        return self.fill(rect(x, y, w, h), ch, within)

    def poly(self, pts, ch, smooth=False, within=None):
        return self.fill(poly(pts, smooth), ch, within)

    def line(self, pts, ch, smooth=True, within=None):
        return self.fill(stroke(pts, smooth), ch, within)

    def sprite(self, x, y, rows, swap=None, flip=False):
        """Rows of characters; '.' and ' ' are transparent, '~' erases."""
        for j, row in enumerate(rows):
            for i, ch in enumerate(reversed(row) if flip else row):
                if ch in '. ':
                    continue
                ch = (swap or {}).get(ch, ch)
                self.fill({(x + i, y + j)}, None if ch == '~' else ch)

    def paste(self, other, dx=0, dy=0, swap=None):
        for (x, y), ch in other.g.items():
            self.fill({(x + dx, y + dy)}, (swap or {}).get(ch, ch))

    def mask(self, chars=None):
        return {p for p, ch in self.g.items() if chars is None or ch in chars}

    def act(self, draw, cues, delay=0):
        """Add an animated part. `draw(art, frame)` paints one frame and `cues`
        lists (frame, seconds). Frame 0 is what shows when nothing may move."""
        frames = []
        for f in range(max(f for f, _ in cues) + 1):
            art = Art(self.w, self.h)
            draw(art, f)
            frames.append(art)
        self.actors.append((frames, cues, delay))

    def petal(self, rows, x, y, seconds, delay):
        """Let a petal fall from (x, y)."""
        art = Art(12, 12)
        art.sprite(0, 0, rows)
        self.petals.append((art, x, y, seconds, delay))

    def crop(self, x, y, w, h):
        c = Art(w, h)
        c.paste(self, -x, -y)
        c.actors = [([f.crop(x, y, w, h) for f in frames], cues, delay) for frames, cues, delay in self.actors]
        c.petals = [(art, px - x, py - y, s, d) for art, px, py, s, d in self.petals]
        return c

    def still(self, frame=0):
        """The picture with every actor in one of its frames."""
        c = Art(self.w, self.h)
        c.paste(self)
        for frames, _, _ in self.actors:
            c.paste(frames[min(frame, len(frames) - 1)])
        return c

    # ── output ──
    def paths(self, night):
        """One outline <path> per colour."""
        by = {}
        for p, ch in self.g.items():
            c = colour(ch, night)
            if c:
                by.setdefault(c, set()).add(p)
        return ''.join('<path fill="%s" d="%s"/>' % (c, outline(m)) for c, m in sorted(by.items()))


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
