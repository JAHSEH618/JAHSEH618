"""The view from the hill: sky, clouds, hills, sea and the town with its cherry trees."""
import math

from pixel import BAYER, Rng, poly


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


def cloud(c, w, h, puffs, tones, seed, light=(-.52, -.68, .52), rough=.17):
    """Cumulus. `puffs` are (x, y, r), painted back to front, each lit as a lump of its own.
    `tones` run from shadow to light."""
    q = math.sqrt(sum(v * v for v in light))
    lx, ly, lz = (v / q for v in light)
    for n, (cx, cy, r) in enumerate(puffs):
        for y in range(math.floor(cy - r * 1.3), math.ceil(cy + r * 1.3) + 1):
            for x in range(math.floor(cx - r * 1.3), math.ceil(cx + r * 1.3) + 1):
                if not (0 <= x < w and 0 <= y < h):
                    continue
                dx, dy = (x + .5 - cx) / r, (y + .5 - cy) / r
                a = math.atan2(dy, dx)
                d = math.hypot(dx, dy) * (1 + rough * (noise(a * 1.9 + n * 7.3, r * .3, seed) + .5 * noise(a * 4.7 + n * 3.1, 2.2, seed) - .75))
                if d > 1:
                    continue
                nz = math.sqrt(max(0, 1 - d * d))
                k = dx * lx + dy * ly + nz * lz
                k = .5 + .5 * k + .10 * (noise(x * .21, y * .21, seed + 5) - .5)
                c[x, y] = tones[max(0, min(len(tones) - 1, int(k * len(tones) * .999)))]


def heap(cx, base, wide, tall, rng, n=70, small=3.2):
    """Puffs for one towering cloud: big lumps inside, small ones along the crown."""
    lobes = [(rng.uniform(-.8, .8), rng.uniform(.35, .9), rng.uniform(.16, .34)) for _ in range(5)] + [(0, 1, .36)]

    def crown(u):
        return max(p * math.exp(-((u - m) / s) ** 2) for m, p, s in lobes) * (1 - abs(u) ** 3)
    out = []
    for i in range(n):
        u = rng.uniform(-1, 1)
        top = crown(u) * tall
        v = rng.uniform() ** .6
        r = small + (1 - v) * tall * .17 + top * .07
        out.append((cx + u * wide / 2, base - top * v, r))
    return sorted(out, key=lambda p: p[1] - p[2] * .2)


def ridge(c, w, base, height, scale, seed, colour):
    """A line of hills."""
    for x in range(w):
        top = height * (.55 * noise(x * scale, 0, seed) + .3 * noise(x * scale * 2.3, 3, seed) + .15 * noise(x * scale * 5.1, 7, seed))
        for y in range(int(round(base - top)), base):
            c[x, y] = colour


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
        lumps.sort(key=lambda m: m[1])
        tones = [self.haze(ink, Y, k) for k in (3, 2, 1, 0)]
        for dx, dy, s in lumps:
            q = R * s
            for y in range(int(sy + dy * R - q) - 1, int(sy + dy * R + q) + 2):
                for x in range(int(sx + dx * R - q) - 1, int(sx + dx * R + q) + 2):
                    if not (0 <= x < self.w and 0 <= y < self.h):
                        continue
                    u, v = (x + .5 - sx - dx * R) / q, (y + .5 - sy - dy * R) / q
                    d = u * u + v * v
                    if d > 1 - .35 * noise(x * .9, y * .9, seed):
                        continue
                    k = .42 - .40 * u - .58 * v - .42 * dx - .62 * dy + .5 * (noise(x * .55, y * .55, seed + 1) - .5)
                    self.c[x, y] = tones[max(0, min(3, int(k * 4)))]

    def paint(self):
        for _, draw in sorted(self.items, key=lambda i: -i[0]):
            draw()
