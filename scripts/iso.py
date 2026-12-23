"""Little rooms seen from above at the pixel-art angle (two across, one down) and lit
for real: the sun comes in through the windows by day, lamps glow at night.

World units: +x runs down to the right, +y down to the left, +z up. One unit of x or y
is one pixel across and half a pixel down; one unit of z is one pixel up. Every pixel
looks up one point on one solid, the light there is worked out and cut into a few flat
steps, and edges get the light and dark lines a pixel artist would draw by hand.
"""
import math
from functools import lru_cache

TOP, LEFT, RIGHT, ROUND = 0, 1, 2, 3     # faces: up, towards +y, towards +x, curved
TALL = .8165                             # true height of one unit of z, measured in units of x


@lru_cache(None)
def linear(h):
    return tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5))


@lru_cache(None)
def lab(h):
    """Oklab, where equal steps look equal."""
    r, g, b = linear(h)
    l, m, s = ((x * r + y * g + z * b) ** (1 / 3) for x, y, z in ((.4122, .5363, .0515), (.2119, .6807, .1074), (.0883, .2817, .6300)))
    return .2105 * l + .7936 * m - .0041 * s, 1.978 * l - 2.4286 * m + .4506 * s, .0259 * l + .7828 * m - .8087 * s


def limit(px, n, keep=()):
    """Redraw a picture with n colours: the two most alike are merged until n remain."""
    count = {}
    for c in px.values():
        count[c] = count.get(c, 0) + 1
    alike = {}
    for c in sorted(count, key=lambda c: (-count[c], c)):   # shades nobody can tell apart go together at once
        alike.setdefault(c if c in keep else tuple(int(v * 55 + 99.5) for v in lab(c)), []).append(c)
    group = {}
    for m in alike.values():
        k = sum(count[c] for c in m)
        group[m[0]] = [lab(m[0]), k ** .6, k, m]

    def cost(a, b):
        (p, v, _, _), (q, w, _, _) = group[a], group[b]
        return v * w / (v + w) * sum((i - j) ** 2 for i, j in zip(p, q))

    def nearest(a):
        return min(((cost(a, b), b) for b in group if b != a and not (a in keep and b in keep)), default=(9e9, None))
    near = {c: nearest(c) for c in group}
    while len(group) > n:
        a = min(near, key=lambda c: (near[c][0], c))
        b = near[a][1]
        if b is None:
            break
        if b in keep or (group[b][2] > group[a][2] and a not in keep):
            a, b = b, a                                # the larger one keeps its name
        (p, v, i, m), (q, w, j, o) = group[a], group.pop(b)
        group[a] = [p if a in keep else tuple((x * v + y * w) / (v + w) for x, y in zip(p, q)), v + w, i + j, m + o]
        del near[b]
        for c in list(near):
            if c == a or near[c][1] in (a, b):
                near[c] = nearest(c)
            else:
                k = cost(c, a)
                if k < near[c][0]:
                    near[c] = (k, a)
    to = {}
    for name, (p, _, _, members) in group.items():
        real = name if name in keep else min(members, key=lambda c: (sum((x - y) ** 2 for x, y in zip(lab(c), p)), c))
        to.update((c, real) for c in members)
    return {p: to[c] for p, c in px.items()}


def hexa(c):
    return '#%02x%02x%02x' % tuple(min(255, int(round(255 * max(0, v) ** (1 / 2.2)))) for v in c)


class Room:
    def __init__(self, w, h, ox, oy, night, inks):
        """w by h pixels; the world origin sits at pixel (ox, oy). `inks` names the colours:
        a hex value takes the light, a (day, night) pair glows by itself."""
        self.w, self.h, self.ox, self.oy, self.night, self.inks = w, h, ox, oy, night, inks
        self.hits, self.casts, self.lamps, self.sun = {}, [], [], None
        self.n, self.look = 0, ('#ffffff', (1, .8, .66), 7)
        self.soft = set()                 # solids drawn without edge lines

    # ── solids ──
    def put(self, px, py, t, face, ink, pos, normal=None):
        """Keep the hit nearest to the eye; along one line of sight that is the highest."""
        if ink is None or not (0 <= px < self.w and 0 <= py < self.h):
            return
        old = self.hits.get((px, py))
        if old is None or t > old[0] + 1e-6:
            self.hits[px, py] = (t, face, ink, self.n, pos, normal)

    def box(self, x, y, z, w, d, h, ink, top=None, left=None, right=None, cast=True, hidden=False, soft=False):
        self.n += 1
        x1, y1, z1 = x + w, y + d, z + h
        if cast:
            self.casts.append((x, y, z, x1, y1, z1))
        if hidden:
            return self.n
        if soft:
            self.soft.add(self.n)
        inks = [top if top is not None else ink, left if left is not None else ink, right if right is not None else ink]
        ox, oy = self.ox, self.oy
        for px in range(math.floor(ox + x - y1), math.ceil(ox + x1 - y) + 1):
            u = (px + .5 - ox) / 2
            for py in range(math.floor(oy + (x + y) / 2 - z1) - 1, math.ceil(oy + (x1 + y1) / 2 - z) + 2):
                v = py + .5 - oy
                a, b = v + u, v - u
                t, face = z1, TOP
                if x1 - a < t:
                    t, face = x1 - a, RIGHT
                if y1 - b < t:
                    t, face = y1 - b, LEFT
                if t <= z or t <= x - a or t <= y - b:
                    continue
                k, pos = inks[face], (a + t, b + t, t)
                if callable(k):
                    k = k(*pos)
                self.put(px, py, t, face, k, pos)
        return self.n

    def cyl(self, cx, cy, z, r, h, ink, top=None, r2=None, cast=True, soft=False):
        """Upright drum; r2 is the radius at the top if it tapers."""
        self.n += 1
        r2 = r if r2 is None else r2
        z1, big = z + h, max(r, r2)
        if cast:
            k = big * .8
            self.casts.append((cx - k, cy - k, z, cx + k, cy + k, z1))
        if soft:
            self.soft.add(self.n)
        ox, oy = self.ox, self.oy
        reach = big * 1.4143
        for px in range(math.floor(ox + cx - cy - reach), math.ceil(ox + cx - cy + reach) + 1):
            u = (px + .5 - ox) / 2
            for py in range(math.floor(oy + (cx + cy - reach) / 2 - z1) - 1, math.ceil(oy + (cx + cy + reach) / 2 - z) + 2):
                v = py + .5 - oy
                a, b = v + u - cx, v - u - cy           # at height t: (a + t, b + t) from the axis
                if (a + z1) ** 2 + (b + z1) ** 2 <= r2 * r2:
                    t, face, normal = z1, TOP, None
                else:
                    m = (r2 - r) / h                    # |p| = r + m (t - z)
                    c0 = r - m * z
                    A, B, C = 2 - m * m, 2 * (a + b) - 2 * m * c0, a * a + b * b - c0 * c0
                    D = B * B - 4 * A * C
                    if D < 0:
                        continue
                    t = (-B + math.sqrt(D)) / (2 * A)
                    if not z < t < z1:
                        continue
                    q = r + m * (t - z) or 1e-6
                    face, normal = ROUND, ((a + t) / q, (b + t) / q, -m)
                pos = (a + t + cx, b + t + cy, t)
                k = top if face == TOP and top is not None else ink
                if callable(k):
                    k = k(*pos)
                self.put(px, py, t, face, k, pos, normal)
        return self.n

    def ball(self, cx, cy, cz, r, ink, tall=1.0, cast=True, soft=True):
        """r is the radius in pixels as seen on the page."""
        self.n += 1
        rx, rz = r / 1.4142, r / 1.1547 * tall
        if cast:
            k = rx * .75
            self.casts.append((cx - k, cy - k, cz - rz * .75, cx + k, cy + k, cz + rz * .75))
        if soft:
            self.soft.add(self.n)
        ox, oy, g = self.ox, self.oy, (rx / rz) ** 2
        for px in range(math.floor(ox + cx - cy - r), math.ceil(ox + cx - cy + r) + 1):
            u = (px + .5 - ox) / 2
            for py in range(math.floor(oy + (cx + cy) / 2 - cz - r * max(1, tall)) - 1, math.ceil(oy + (cx + cy) / 2 - cz + r * max(1, tall)) + 2):
                v = py + .5 - oy
                a, b = v + u - cx, v - u - cy
                A, B, C = 2 + g, 2 * (a + b) - 2 * g * cz, a * a + b * b + g * cz * cz - rx * rx
                D = B * B - 4 * A * C
                if D < 0:
                    continue
                t = (-B + math.sqrt(D)) / (2 * A)
                x, y, z = a + t, b + t, t - cz
                q = math.sqrt(x * x + y * y + (z * g / TALL) ** 2) or 1e-6
                normal = (x / q, y / q, z * g / TALL / q)
                pos = (x + cx, y + cy, t)
                k = ink(*pos) if callable(ink) else ink
                self.put(px, py, t, ROUND, k, pos, normal)
        return self.n

    def hull(self, corners, planes, ink, cast=True, soft=False):
        """Any convex solid. `planes` are (nx, ny, nz, d) with n.p <= d inside; `corners` only bound it."""
        self.n += 1
        if soft:
            self.soft.add(self.n)
        xs, ys, zs = zip(*corners)
        if cast:
            self.casts.append((min(xs), min(ys), min(zs), max(xs), max(ys), max(zs), planes))
        ox, oy = self.ox, self.oy
        sx = [ox + x - y for x, y, _ in corners]
        sy = [oy + (x + y) / 2 - z for x, y, z in corners]
        for px in range(math.floor(min(sx)), math.ceil(max(sx)) + 1):
            u = (px + .5 - ox) / 2
            for py in range(math.floor(min(sy)) - 1, math.ceil(max(sy)) + 2):
                v = py + .5 - oy
                a, b = v + u, v - u
                lo, hi, n = -1e9, 1e9, None
                for nx, ny, nz, d in planes:
                    k, c = nx + ny + nz, d - nx * a - ny * b
                    if abs(k) < 1e-9:
                        if c < 0:
                            hi = -1e9
                    elif k > 0:
                        if c / k < hi:
                            hi, n = c / k, (nx, ny, nz)
                    else:
                        lo = max(lo, c / k)
                if hi <= lo or n is None:
                    continue
                q = math.sqrt(n[0] ** 2 + n[1] ** 2 + (n[2] / TALL) ** 2)
                normal = (n[0] / q, n[1] / q, n[2] / TALL / q)
                pos = (a + hi, b + hi, hi)
                k = ink(*pos, normal) if callable(ink) else ink
                self.put(px, py, hi, ROUND, k, pos, normal)
        return self.n

    def sprite(self, x, y, z, rows, swap=None, flip=False, dx=0, dy=0, shade=None, glow=False):
        """A flat drawing standing at (x, y, z), facing us. Its middle foot is on that point."""
        self.n += 1
        self.soft.add(self.n)
        wide = max(map(len, rows))
        fx, fy = round(self.ox + x - y) - wide // 2 + dx, round(self.oy + (x + y) / 2 - z) + dy
        if shade:
            self.casts.append((x - shade, y - shade, z, x + shade, y + shade, z + len(rows) * .7))
        for j, row in enumerate(rows):
            for i, ch in enumerate(reversed(row.ljust(wide, '.')) if flip else row):
                if ch in '. ':
                    continue
                ch = (swap or {}).get(ch, ch)
                up = len(rows) - 1 - j + .5
                self.put(fx + i, fy - len(rows) + j, z + up + .01, ROUND, ('*' if glow else '') + ch, (x, y, z + min(up, 9)), (0, 0, 1))
        return self.n

    # ── light ──
    def lamp(self, x, y, z, reach, colour, power=1.0, size=2.5):
        """A round lamp; `size` softens its shadows, 0 casts none, None lights only the figures."""
        self.lamps.append((x, y, z, reach, linear(colour), power, size))

    def blocked(self, p, d, far, skip=.35):
        """Does anything stand between p and p + d * far? d is in world units."""
        px, py, pz = p
        px, py, pz = px + d[0] * skip, py + d[1] * skip, pz + d[2] * skip
        far -= skip
        dx, dy, dz = (v if abs(v) > 1e-9 else 1e-9 for v in d)
        ix, iy, iz = 1 / dx, 1 / dy, 1 / dz
        for c in self.casts:
            t0, t1 = (c[0] - px) * ix, (c[3] - px) * ix
            if t0 > t1:
                t0, t1 = t1, t0
            if t1 < 0 or t0 > far:
                continue
            a, b = (c[1] - py) * iy, (c[4] - py) * iy
            if a > b:
                a, b = b, a
            if a > t0:
                t0 = a
            if b < t1:
                t1 = b
            if t0 > t1 or t1 < 0 or t0 > far:
                continue
            a, b = (c[2] - pz) * iz, (c[5] - pz) * iz
            if a > b:
                a, b = b, a
            if a > t0:
                t0 = a
            if b < t1:
                t1 = b
            if t1 < 0 or t0 < 0 or t0 > t1 or t0 > far:
                continue
            if len(c) > 6:                          # a hull: clip against its planes as well
                lo, hi = t0, t1
                for nx, ny, nz, dd in c[6]:
                    k, m = nx * dx + ny * dy + nz * dz, dd - nx * px - ny * py - nz * pz
                    if abs(k) < 1e-9:
                        if m < 0:
                            hi = -1
                    elif k > 0:
                        hi = min(hi, m / k)
                    else:
                        lo = max(lo, m / k)
                if hi < lo:
                    continue
            return True
        return False

    def light(self, pos, face, normal, ambient, sides, sun, steps):
        n = normal or ((0, 0, 1), (0, 1, 0), (1, 0, 0))[face]
        if normal and face == ROUND:
            up = max(0, n[2])
            f = sides[0] * up * up + sides[1] * n[1] * abs(n[1]) + sides[2] * n[0] * abs(n[0])
            f = max(sides[2] * .8, f)
            f = math.floor(f * 12 + .5) / 12
        else:
            f = sides[face]
        c = [v * f for v in ambient]
        if self.sun:
            (dx, dy, dz), colour = self.sun[:2]
            k = n[0] * dx + n[1] * dy + n[2] * dz * TALL
            if k > .02 and not self.blocked(pos, (dx, dy, dz), 400):
                k = math.floor(min(1, k * 1.25) * 4 + .75) / 4
                c = [v + s * k for v, s in zip(c, colour)]
        for x, y, z, reach, colour, power, size in self.lamps:
            dx, dy, dz = x - pos[0], y - pos[1], z - pos[2]
            far = math.sqrt(dx * dx + dy * dy + (dz * TALL) ** 2) or 1e-6
            if far > reach or size is None and face != ROUND:
                continue
            k = (n[0] * dx + n[1] * dy + n[2] * dz * TALL) / far
            if face == ROUND:
                k = .45 + .55 * k                    # light wraps round small things
            if k <= 0:
                continue
            k = power * min(1, k * 1.15 + .12) * (1 - far / reach) ** 1.25
            if k * steps < .5:
                continue
            if size:
                seen = 0
                for a, b, e in ((-1, 1, 0), (1, -1, 0), (.7, .7, 1), (-.7, -.7, -1)):
                    ex, ey, ez = dx + a * size, dy + b * size, dz + e * size
                    m = math.sqrt(ex * ex + ey * ey + ez * ez)
                    seen += not self.blocked(pos, (ex / m, ey / m, ez / m), m - 1.2)
                k *= seen / 4
            k = math.floor(k * steps + .5) / steps
            c = [v + s * k for v, s in zip(c, colour)]
        return c

    # ── picture ──
    def paint(self, only=None, lit=1.28, dark=.52):
        """Pixels as {(x, y): '#rrggbb'}; `only` limits the work to some of them.
        self.look is (ambient colour, how much of it each face gets, steps of lamplight)."""
        hits, sun, out = self.hits, self.sun, {}
        ambient, sides, steps = self.look
        ambient = linear(ambient)
        flat = {k: linear(v) for k, v in self.inks.items() if isinstance(v, str)}
        eye = {p: h[4][0] + h[4][1] + .67 * h[4][2] for p, h in hits.items()}
        for x, y in hits if only is None else only:
            t, face, ink, n, pos, normal = hits[x, y]
            glow = ink[0] == '*' and len(ink) > 1
            ink = ink[1:] if glow else ink
            colour = self.inks[ink]
            if not isinstance(colour, str):
                out[x, y] = colour[1 if self.night else 0]
                continue
            if glow:
                out[x, y] = colour
                continue
            below, above, left, right = (hits.get(q) for q in ((x, y + 1), (x, y - 1), (x - 1, y), (x + 1, y)))
            if face == TOP and above and above[1] == TOP and above[3] == n and (below is None or below[1] != TOP or below[3] != n):
                pos = above[4]                               # an edge is lit like the surface it belongs to
            c = self.light(pos, face, normal, ambient, sides, sun, steps)
            k = 1.0
            if n not in self.soft:
                me = eye[x, y]
                behind = lambda q, p: q is None or (q[3] != n and eye[p] < me - 3.2)
                if face == TOP and (below is None or (below[3] == n and below[1] != TOP) or behind(below, (x, y + 1))):
                    k = lit
                elif face != TOP and below is not None and below[3] != n and eye[x, y + 1] > me - 1 and below[1] == TOP:
                    k = .8                                   # sits on something
                elif face != TOP and (behind(below, (x, y + 1)) or behind(left, (x - 1, y)) or behind(right, (x + 1, y))):
                    k = dark if face != ROUND else .7
            out[x, y] = hexa([a * b * k for a, b in zip(flat[ink], c)])
        return out

    def changed(self, other):
        """Where another take of the same room shows something else."""
        return [p for p, h in other.hits.items() if self.hits.get(p, (0, 0, 0, 0))[2:4] != h[2:4]]
