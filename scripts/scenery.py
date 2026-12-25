"""The view from the hill: sky, clouds, hills, sea and the town with its cherry trees."""
import math

from pixel import BAYER, Rng, circle, poly


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def blend(a, b, t):
    return '#%02x%02x%02x' % tuple(int(round(p + (q - p) * t)) for p, q in zip(rgb(a), rgb(b)))


def noise(x, y=0.0, seed=0):
    """Smooth value noise, 0..1."""
    def at(i, j):
        n = (i * 374761393 + j * 668265263 + seed * 2147483647) & 0xffffffff
        n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
        return ((n ^ (n >> 16)) & 0xffff) / 65535
    i, j = math.floor(x), math.floor(y)
    f, g = x - i, y - j
    f, g = f * f * (3 - 2 * f), g * g * (3 - 2 * g)
    return (at(i, j) * (1 - f) + at(i + 1, j) * f) * (1 - g) + (at(i, j + 1) * (1 - f) + at(i + 1, j + 1) * f) * g


def dots(x, y, share):
    """Is this pixel one of the `share` that a four by four ordered dither fills?"""
    return (BAYER[y % 4 * 2][x % 4 * 2] + .5) / 16 < share


def shade(ramp, k, x, y):
    """The colour a share `k` of the way along a ramp of flat tones. Neighbours dither into each other;
    half of every step stays flat."""
    k = max(0, min(.9999, k)) * (len(ramp) - 1)
    i = int(k)
    return ramp[i + dots(x, y, (k - i - .5) * 2 + .5)]


def sky(y0, y1, ramp):
    """Flat bands with an ordered dither where they meet, as rows for svg.bands: (y, ground, dots,
    which of every four columns are dots). `ramp` is [(share of the way down, colour)]."""
    rows = []
    for y in range(y0, y1):
        t = (y - y0 + .5) / (y1 - y0)
        k = max(i for i in range(len(ramp)) if ramp[i][0] <= t)
        (a, ca), (b, cb) = ramp[k], ramp[min(k + 1, len(ramp) - 1)]
        f = (t - a) / (b - a) if b > a else 0
        f = f * 1.5 - .25                                  # leaves a clean band between two dithers
        cols = tuple(x for x in range(4) if (BAYER[y % 4 * 2][x * 2] // 4 + .5) / 16 < f)
        rows.append((y, cb, cb, ()) if len(cols) == 4 else (y, ca, cb, cols))
    return rows


def wash(c, w, y0, y1, ramp):
    """The same bands painted straight into a picture."""
    for y, ground, over, cols in sky(y0, y1, ramp):
        for x in range(w):
            c[x, y] = over if x % 4 in cols else ground


def cloud(c, w, h, puffs, tones, seed, light=(-.52, -.68, .52), whole=None):
    """Cumulus. `puffs` are (x, y, r) from back to front, each lit as a lump of its own.
    `tones` run from shadow to light. A great cloud is lit a second time as one body:
    `whole` is its (x, y, half width, half height, how much that counts). Returns its pixels."""
    q = math.sqrt(sum(v * v for v in light))
    lx, ly, lz = (v / q for v in light)
    done = set()
    for n, (cx, cy, r) in reversed(list(enumerate(puffs))):     # nearest first, so every pixel is worked out once
        side = 0
        if whole:
            mx, my, rx, ry, much = whole
            side = much * (max(-1, min(1, (cx - mx) / rx)) * lx + max(-1, min(1, (cy - my) / ry)) * ly)
        for y in range(max(0, math.floor(cy - r * 1.3)), min(h, math.ceil(cy + r * 1.3) + 1)):
            for x in range(max(0, math.floor(cx - r * 1.3)), min(w, math.ceil(cx + r * 1.3) + 1)):
                dx, dy = (x + .5 - cx) / r, (y + .5 - cy) / r
                if (x, y) in done or dx * dx + dy * dy > 1.4:
                    continue
                a = math.atan2(dy, dx)
                d = math.hypot(dx, dy) * (1 + .17 * (noise(a * 1.9 + n * 7.3, r * .3, seed) + .5 * noise(a * 4.7 + n * 3.1, 2.2, seed) - .75))
                if d > 1:
                    continue
                nz = math.sqrt(max(0, 1 - d * d))
                k = dx * lx + dy * ly + nz * lz
                k = .5 + .5 * k + .10 * (noise(x * .21, y * .21, seed + 5) - .5) + side
                c[x, y] = tones[max(0, min(len(tones) - 1, int(k * len(tones) * .999)))]
                done.add((x, y))
    return done


def heap(cx, base, wide, tall, rng, n=70, small=3.2, lobes=None):
    """Puffs for one towering cloud: big lumps inside, small ones along the crown. `lobes` are the
    swellings of its outline as (place from -1 to 1, height, spread) and carry lumps to match their
    own height; by default they fall at random."""
    shaped = lobes is not None
    lobes = lobes or [(rng.uniform(-.8, .8), rng.uniform(.35, .9), rng.uniform(.16, .34)) for _ in range(5)] + [(0, 1, .36)]

    def crown(u):
        return max(p * math.exp(-((u - m) / s) ** 2) for m, p, s in lobes) * (1 - abs(u) ** 3)
    out = []
    for i in range(n):
        u = rng.uniform(-1, 1)
        top = crown(u) * tall
        v = rng.uniform() ** .6
        r = small + (1 - v) * (top if shaped else tall) * .17 + top * .07
        out.append((cx + u * wide / 2, base - top * v, r))
    return sorted(out, key=lambda p: p[1] - p[2] * .2)


def swell(c, w, y0, y1, ramp, seed, stops=(0, 2, 5, 11, 20, 32)):
    """Open water. Each tone of `ramp` begins `stops` rows under the horizon y0, and short level strokes
    of its neighbours lie on it, longer the nearer they are."""
    for y in range(y0, y1):
        d = y - y0
        tone = max(i for i, s in enumerate(stops) if s <= d)
        row = d if d < 12 else d // 2 + 90                    # near waves are two rows thick
        for x in range(w):
            n = noise(x / (2.6 + d * .4), row * 5.3, seed)
            c[x, y] = ramp[max(0, tone - 1) if n > .80 else min(len(ramp) - 1, tone + 1) if n < .17 else tone]


def glitter(c, y0, y1, cx, inks, seed, wide=6, grow=.9):
    """The path a low sun or moon at column `cx` lays on the water, as pixels of two inks, bright and dim."""
    out = {}
    for y in range(y0, y1):
        d = y - y0
        for x in range(math.floor(cx - wide - d * grow), math.ceil(cx + wide + d * grow) + 1):
            near = 1 - abs(x - cx) / (wide + d * grow)
            if (x, y) in c and near > 0 and noise(x * .22, y * 1.7, seed) < near * .8:
                out[x, y] = inks[near < .45]
    return out


def stars(c, w, y1, n, rng, inks):
    """Stars, fewer the lower down and none below y1. One that would touch another is left out, and one that would nick
    the edge of the panel: its first two rows and its rounded corners stay clear."""
    taken = set()
    for _ in range(n):
        ink, x, y = rng.pick(inks), rng.range(1, w - 2), int(rng.uniform() ** 1.4 * y1)
        if y > 1 and y + min(x, w - 1 - x) > 7 and (x, y) not in taken:
            c[x, y] = ink
            taken |= {(x + i, y + j) for i in (-1, 0, 1) for j in (-1, 0, 1)}


def disc(c, cx, cy, r, inks, halo, much, reach=9):
    """The sun or the full moon: `inks` are its face and the marks on it, those of the moon on the cover. The
    light around it is `much` of the tone `halo` in the sky it falls on, so that it is paler than any band."""
    for x, y in circle(cx, cy, r + reach):
        k = math.hypot(x - cx, y - cy)
        if k <= r:
            u, v = (x - cx) / r, (y - cy) / r
            c[x, y] = inks[noise(37.74 + u * 2.55, 22.61 + v * 2.55, 4) >= .62 and k < r - 1.2]
        elif dots(x, y, .5 * (1 - (k - r) / reach)):
            c[x, y] = blend(c[x, y], halo, much)


def ridge(c, w, base, height, scale, seed, colour):
    """A line of hills."""
    for x in range(w):
        top = height * (.55 * noise(x * scale, 0, seed) + .3 * noise(x * scale * 2.3, 3, seed) + .15 * noise(x * scale * 5.1, 7, seed))
        for y in range(int(round(base - top)), base):
            c[x, y] = colour


def crown(c, w, h, cx, cy, r, lumps, tones, seed, light=(-.40, -.58), lift=.42, grain=.5, flat=1.0, hang=1.0):
    """The head of a tree: `lumps` (x, y, r as shares of the whole) with broken edges, each lit from one
    side and again, by `hang`, for its place in the tree. `tones` run from shadow to light; `flat` < 1
    presses the whole down."""
    lx, ly = light
    for dx, dy, s in sorted(lumps, key=lambda m: m[1]):
        q = r * s
        for y in range(int(cy + dy * r * flat - q) - 1, int(cy + dy * r * flat + q) + 2):
            for x in range(int(cx + dx * r - q) - 1, int(cx + dx * r + q) + 2):
                if not (0 <= x < w and 0 <= y < h):
                    continue
                u, v = (x + .5 - cx - dx * r) / q, (y + .5 - cy - dy * r * flat) / q / flat
                d = u * u + v * v
                if d > 1 - .35 * noise(x * .9, y * .9, seed):
                    continue
                k = lift + lx * u + ly * v + lx * 1.05 * dx * hang + (ly - .04) * dy * hang + grain * (noise(x * .55, y * .55, seed + 1) - .5)
                c[x, y] = tones[max(0, min(len(tones) - 1, int(k * len(tones))))]


class Town:
    """Houses stepping down a slope to the bay, seen from the top of it in true perspective."""

    def __init__(self, c, w, h, horizon, inks, night, cx=180, focal=330, eye=62, turn=.46, far=430):
        self.c, self.w, self.h, self.hz, self.inks, self.night = c, w, h, horizon, inks, night
        self.cx, self.f, self.eye, self.far = cx, focal, eye, far
        self.cos, self.sin = math.cos(turn), math.sin(turn)
        self.items = []

    def ground(self, y):
        return 2 + 25 * max(0, (345 - y) / 255) ** 1.25

    def at(self, x, y, z):
        return self.cx + self.f * x / y, self.hz + self.f * (self.eye - z) / y

    def haze(self, ink, y, tone=0):
        """One of the three tones of an ink, paler with distance in a few steps."""
        col = self.inks[ink][tone]
        k = min(6, max(0, int((y - 105) / 52))) / 6
        return blend(col, self.inks['haze'], k * .62)

    def face(self, pts, col):
        m = poly([self.at(*p) for p in pts]) if all(p[1] > 5 for p in pts) else ()
        for q in m:
            if 0 <= q[0] < self.w and 0 <= q[1] < self.h:
                self.c[q] = col

    def house(self, X, Y, wide, deep, high, roof, wall, rng, ridge, flat=False):
        self.items.append((Y, lambda: self._house(X, Y, wide, deep, high, roof, wall, rng, ridge, flat)))

    def _house(self, X, Y, wide, deep, high, roof, wall, rng, ridge, flat):
        cos, sin = self.cos, self.sin
        z0 = self.ground(Y) - 1
        z1 = z0 + 1 + high

        def world(p, q, z):
            return X + p * cos - q * sin, Y + p * sin + q * cos, z
        a, b = wide / 2, deep / 2
        up = 0 if flat else (a if ridge else b) * .72
        # walls that face us: normals in the house frame are (+-1, 0) and (0, +-1)
        for (np, nq), (p0, q0), (p1, q1) in (((-1, 0), (-a, b), (-a, -b)), ((1, 0), (a, -b), (a, b)), ((0, -1), (-a, -b), (a, -b)), ((0, 1), (a, b), (-a, b))):
            nx, ny = np * cos - nq * sin, np * sin + nq * cos
            mx, my, _ = world((p0 + p1) / 2, (q0 + q1) / 2, 0)
            if nx * mx + ny * my >= 0:                       # turned away from the eye at (0, 0)
                continue
            lit = -nx * .8 - ny * .35
            tone = 0 if lit > .55 else 1 if lit > .1 else 2
            col = self.haze(wall, Y, tone)
            gable = up and ((np == 0) == bool(ridge))
            pts = [world(p0, q0, z0), world(p1, q1, z0), world(p1, q1, z1)]
            if gable:
                pts.append(world((p0 + p1) / 2, (q0 + q1) / 2, z1 + up))
            pts.append(world(p0, q0, z1))
            self.face(pts, col)
            # windows
            px = self.f / Y
            span = math.hypot(p1 - p0, q1 - q0)
            floors = max(1, round(high / 5.2))
            n = max(1, round(span / (3.4 if flat else 4.2)))
            for i in range(n):
                for k in range(floors):
                    on = rng.chance(.62 if self.night else .0)
                    u0, u1 = (i + .24) / n, (i + .76) / n
                    za = z0 + 1 + (k + .38) * high / floors
                    zb = za + 2.0
                    colour = self.inks['lamp'][rng.range(0, 2)] if on else self.haze('glass', Y, min(tone, 1))
                    if px * 2 < 1.1 and not on:
                        continue
                    A = world(p0 + (p1 - p0) * u0, q0 + (q1 - q0) * u0, za)
                    B = world(p0 + (p1 - p0) * u1, q0 + (q1 - q0) * u1, zb)
                    sx, sy = self.at(*A)
                    tx, ty = self.at(*B)
                    if abs(tx - sx) < 1.5 or abs(ty - sy) < 1.5:
                        q = int((sx + tx) / 2), int((sy + ty) / 2)
                        if 0 <= q[0] < self.w and 0 <= q[1] < self.h:
                            self.c[q] = colour
                    else:
                        C, D = (B[0], B[1], za), (A[0], A[1], zb)
                        self.face([A, C, B, D], colour)
        # roof
        e = .9
        if flat:
            self.face([world(-a, -b, z1), world(a, -b, z1), world(a, b, z1), world(-a, b, z1)], self.haze('flat', Y, 0))
            self.face([world(-a * .3, -b * .2, z1 + 2.5), world(a * .4, -b * .2, z1 + 2.5), world(a * .4, -b * .2, z1), world(-a * .3, -b * .2, z1)], self.haze('flat', Y, 1))
            return
        A, B = a + e, b + e
        lo = z1 - .5
        if ridge:
            slopes = [((-1, 0), [(-A, -B, lo), (0, -B, z1 + up), (0, B, z1 + up), (-A, B, lo)]), ((1, 0), [(A, -B, lo), (0, -B, z1 + up), (0, B, z1 + up), (A, B, lo)])]
        else:
            slopes = [((0, 1), [(-A, B, lo), (-A, 0, z1 + up), (A, 0, z1 + up), (A, B, lo)]), ((0, -1), [(-A, -B, lo), (-A, 0, z1 + up), (A, 0, z1 + up), (A, -B, lo)])]
        order = []
        for (np, nq), pts in slopes:
            nx, ny = np * cos - nq * sin, np * sin + nq * cos
            mx, my, mz = world(sum(p[0] for p in pts) / 4, sum(p[1] for p in pts) / 4, sum(p[2] for p in pts) / 4)
            see = nx * .58 * mx + ny * .58 * my + .81 * (mz - self.eye)
            if see < 0:
                order.append((-my, nx, ny, pts))
        for _, nx, ny, pts in sorted(order):
            lit = -nx * .8 - ny * .35
            tone = 0 if lit > .3 else 1 if lit > -.25 else 2
            quad = [world(*p) for p in pts]
            self.face(quad, self.haze(roof, Y, tone))
            if self.f / Y > 1.35:                            # courses of tiles, and a pale ridge
                n = 4 if self.f / Y > 2 else 2
                for k in range(1, n):
                    t = k / n
                    L = [quad[0][i] + (quad[1][i] - quad[0][i]) * t for i in range(3)]
                    R = [quad[3][i] + (quad[2][i] - quad[3][i]) * t for i in range(3)]
                    self.rule(L, R, self.haze(roof, Y, min(2, tone + 1)))
            self.rule(quad[1], quad[2], self.haze(roof, Y, 0))
            self.rule(quad[0], quad[3], self.haze(roof, Y, 2))

    def rule(self, a, b, col):
        (ax, ay), (bx, by) = self.at(*a), self.at(*b)
        n = int(max(abs(bx - ax), abs(by - ay))) + 1
        for i in range(n + 1):
            q = int(ax + (bx - ax) * i / n), int(ay + (by - ay) * i / n)
            if 0 <= q[0] < self.w and 0 <= q[1] < self.h:
                self.c[q] = col

    def tree(self, X, Y, r, rng, ink='sakura'):
        seed = rng.range(0, 999)
        self.items.append((Y - .5, lambda: self._tree(X, Y, r, seed, ink)))

    def _tree(self, X, Y, r, seed, ink):
        z = self.ground(Y)
        px = self.f / Y
        (sx, sy), R = self.at(X, Y, z + r * 1.5), r * px
        bx, by = self.at(X, Y, z)
        for k in range(int(sy), int(by) + 1):
            for w in range(max(1, int(R * .16))):
                if 0 <= bx + w < self.w and 0 <= k < self.h:
                    self.c[int(bx) + w, k] = self.haze('bark', Y, 0)
        rng = Rng(seed)
        lumps = [(0, 0, 1)] if R < 2.2 else [(rng.uniform(-.62, .62), rng.uniform(-.35, .42), rng.uniform(.45, .66)) for _ in range(9 if R > 7 else 5)]
        crown(self.c, self.w, self.h, sx, sy, R, lumps, [self.haze(ink, Y, k) for k in (3, 2, 1, 0)], seed)

    def paint(self):
        for _, draw in sorted(self.items, key=lambda i: -i[0]):
            draw()
