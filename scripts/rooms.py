"""The projects, each a small room with its front walls taken away."""
import math

import people as folk
from iso import Room, linear
from pixel import PALETTE, Rng
from scenery import noise

INK = {
    # walls, floors, slab
    'cream': '#fff4e2', 'cream2': '#f3e3cb', 'lilac': '#e9e4fb', 'lilac2': '#d9d2f2', 'sage': '#dcebe0', 'sage2': '#c8dccf', 'sky': '#e0eafc', 'sky2': '#cbdaf6',
    'night': '#4c5494', 'night2': '#434a86', 'cap': '#cfc6ec', 'skirt': '#fffaf4', 'slab': '#d3caee', 'slab2': '#a89ed0',
    'oakf': '#e0b184', 'oakf2': '#d6a473', 'oakf3': '#e8be95', 'seam': '#b98658', 'tile': '#fbf7ff', 'tile2': '#dcd4f1', 'mint': '#d7ece3', 'mint2': '#b8dacb',
    # furniture
    'oak': '#c18a5a', 'oak2': '#9a6541', 'walnut': '#7d4d42', 'walnut2': '#5b3638', 'white': '#fdfcff', 'white2': '#dcdaec', 'steel': '#bcc4e0', 'steel2': '#8f98bf',
    'dark': '#3a3560', 'ink': '#26244f', 'crimson': '#e0344f', 'crimson2': '#b31f42', 'blue': '#3f74dd', 'blue2': '#2c57b4', 'green': '#3fa277', 'green2': '#2c7f5e',
    'purple': '#8a5bd0', 'purple2': '#6a41ab', 'gold': '#f0b95a', 'gold2': '#c98a3a', 'pink': '#ffb9cc', 'pink2': '#f58fb0', 'rope': '#e6cfae', 'rope2': '#c4a57e',
    'plush': '#9d9ad0', 'plush2': '#7f7cb8', 'leaf': '#5fae80', 'leaf2': '#3f8a68', 'leaf3': '#8fcf9d', 'pot': '#f4efff', 'clay': '#d58a6b', 'card': '#dcae80', 'card2': '#c29064', 'tape': '#f3dcb8',
    'paperw': '#fffdf6', 'paperl': '#cfd3ea', 'bark': '#7a4b58',
    # what shows through a window, and things that shine
    'air': ('#bfe0ff', '#171b48'), 'air2': ('#dcefff', '#222863'), 'air3': ('#f3faff', '#2f3474'), 'bloom': ('#ffc6d8', '#7a5795'), 'bloom2': ('#ffe6ee', '#a37dba'),
    'star': ('#dcefff', '#e9e2ff'), 'paper': ('#fff8ea', '#ffe6ae'), 'paper2': ('#f3e6cd', '#ffc872'), 'bulb': ('#fffdf3', '#fff2cc'),
    'scr': ('#27315f', '#1c2650'), 'scr2': ('#35427a', '#2b3a78'), 'on': ('#ffffff', '#ffffff'), 'onr': ('#ff6b80', '#ff7f92'), 'onb': ('#6fb0ff', '#7fbcff'),
    'ong': ('#6fdca6', '#7ff0b8'), 'onp': ('#c29bff', '#cfaeff'), 'ony': ('#ffd27a', '#ffdf96'),
}
for _k, _v in PALETTE.items():
    if _v[0] and _v[1]:
        INK[_k] = _v[0]                       # so that sprites take the light too


# ── surfaces ─────────────────────────────────────────────────────────────────
def planks(x, y, z):
    j = int(y // 7)
    if y % 7 < 1:
        return 'seam'
    k = x + j * 23
    return 'seam' if k % 41 < 1 else ('oakf', 'oakf2', 'oakf3', 'oakf')[(j * 7 + int(k // 41) * 3) % 4]


def checks(a, b, n=7):
    return lambda x, y, z: (a, b)[(int(x // n) + int(y // n)) % 2]


def window(night, seed=0):
    """Sky with a flowering tree in it; u runs along the wall, v up."""
    def ink(u, v):
        k = math.sin(u * .9 + seed) + math.sin(v * 1.3 + u * .5) + math.sin((u + v) * .37 + seed)
        if v > .62 * 26 and k > .1 or v > 10 and k > 1.2:
            return 'bloom' if k < 1.3 else 'bloom2'
        if night and int(u * 7 + v * 13) % 47 == 0:
            return 'star'
        return 'air3' if v < 5 else 'air2' if v < 12 else 'air'
    return ink


def books(seed, inks=('crimson', 'blue', 'white', 'gold', 'green', 'purple', 'pink', 'ink'), shelf='oak2', gap='walnut2', pitch=12, wide=(2, 4)):
    """The front of a bookcase as an ink function of (along, up)."""
    cache = {}

    def row(k):
        if k not in cache:
            rng, at, cells = Rng(seed * 97 + k * 31 + 5), 0, []
            while at < 140:
                w = rng.range(*wide)
                cells += [(rng.pick(inks), pitch - 3 - rng.range(0, 2) if not rng.chance(.12) else 0, i == 0) for i in range(w)]
                at += w
            cache[k] = cells
        return cache[k]

    def ink(u, v):
        k, h = int(v // pitch), v % pitch
        if h < 1.5:
            return shelf
        name, tall, first = row(k)[int(u)]
        if h - 1.5 > tall:
            return gap
        return name + '2' if first and name + '2' in INK else name
    return ink


def carve(pattern, u0, v0, inks, ground):
    """Rows of characters drawn on a wall: `inks` maps them to colours, '.' is the ground."""
    def ink(u, v):
        i, j = int(math.floor(u - u0)), len(pattern) - 1 - int(math.floor(v - v0))
        if 0 <= j < len(pattern) and 0 <= i < len(pattern[j]) and pattern[j][i] in inks:
            return inks[pattern[j][i]]
        return ground(u, v) if callable(ground) else ground
    return ink


# ── parts of a room ──────────────────────────────────────────────────────────
def shell(s, w, d, h, floor, wall, wall2, left=None, right=None, skirt=4):
    """Floor and the two far walls. `left` and `right` are windows as (from, to, sill, top)."""
    edge = lambda x, y, z: 'slab2' if z < -5 else 'slab'
    s.box(-4, -4, -7, w + 4, d + 4, 7, 'slab', top=floor, left=edge, right=edge)

    def face(x, y, z):
        return 'skirt' if z < skirt else wall2 if z < skirt + 1 or z >= h - 2 else wall
    for (a, b, lo, hi), size, side in ((left or (0, 0, 0, 0), d, 0), (right or (0, 0, 0, 0), w, 1)):
        for p, q, z0, z1 in ((-4 if not side else 0, a, 0, h), (b, size, 0, h), (a, b, 0, lo), (a, b, hi, h)) if b > a else ((-4 if not side else 0, size, 0, h),):
            if side:
                s.box(p, -4, z0, q - p, 4, z1 - z0, face, top='cap')
            else:
                s.box(-4, p, z0, 4, q - p, z1 - z0, face, top='cap')
        if b > a:
            pane, n = window(s.night, 3 * side), hi - lo
            mid = (a + b) / 2
            if side:
                s.box(a, -4, lo, b - a, 1, n, 'air', left=lambda x, y, z: pane(x - a, z - lo), cast=False, soft=True)
                for x0, z0, ww, hh in ((a, lo, 1, n), (b - 1, lo, 1, n), (a, hi - 1, b - a, 1), (mid - .5, lo, 1.4, n), (a, lo + n * .5, b - a, 1.3)):
                    s.box(x0, -2, z0, ww, 1.5, hh, 'white')
                s.box(a - 2, -1, lo - 2, b - a + 4, 4, 2, 'white')
            else:
                s.box(-4, a, lo, 1, b - a, n, 'air', right=lambda x, y, z: pane(b - y, z - lo), cast=False, soft=True)
                for y0, z0, dd, hh in ((a, lo, 1, n), (b - 1, lo, 1, n), (a, hi - 1, b - a, 1), (mid - .5, lo, 1.4, n), (a, lo + n * .5, b - a, 1.3)):
                    s.box(-2, y0, z0, 1.5, dd, hh, 'white')
                s.box(-1, a - 2, lo - 2, 4, b - a + 4, 2, 'white')
    s.box(0, 0, h, w, d, 1, 'cap', hidden=True)              # the ceiling keeps the sun out


def drapes(s, a, b, lo, hi, ink):
    fold = lambda x, y, z: ink + '2' if int(y) % 3 == 0 else ink
    s.box(0, a - 8, lo, 2, 8, hi - lo, fold)
    s.box(0, b, lo, 2, 8, hi - lo, fold)
    s.box(0, a - 10, hi, 2, b - a + 20, 1.5, 'walnut2')


def rug(s, cx, cy, r, ink, ring, z=0):
    def top(x, y, _):
        q = math.hypot(x - cx, y - cy)
        return ink if q > r - 2 else ring if q > r - 3.6 else ink + '2' if q > r - 5 else ink
    s.cyl(cx, cy, z, r, .7, ink + '2', top=top, cast=False)


def plant(s, x, y, z=0, size=1.0, pot='pot'):
    s.cyl(x, y, z, 4 * size, 8 * size, pot, r2=5 * size)
    green = lambda a, b, c: 'leaf3' if math.sin(a * 2.3) + math.sin(b * 1.9 + c * 1.3) > 1.1 else 'leaf' if math.sin(a * 2.1) + math.sin(b * 1.7 + c * 1.9) > -.3 else 'leaf2'
    for dx, dy, dz, r in ((0, 0, 14, 7), (-3, 2, 19, 5), (3, -2, 20, 5), (1, 2, 24, 4)):
        s.ball(x + dx * size, y + dy * size, z + dz * size, r * size, green)


def pendant(s, x, y, z, r, top):
    s.box(x - .5, y - .5, z + r, 1, 1, top - z - r, 'dark', cast=False)
    s.ball(x, y, z, r, lambda a, b, c: 'paper2' if int(c) % 4 == 0 else 'paper', cast=False)


def laptop(s, x, y, z, face, w=9, side=0):
    """Open towards +x (side 0) or +y (side 1); `face(u, v)` draws the screen."""
    if side:
        s.box(x, y, z, w, 6, .8, 'steel', top='steel2')
        s.box(x, y - 1, z + .8, w, 1, 6.5, 'steel2', left=lambda a, b, c: face(a - x, c - z - .8), cast=False)
    else:
        s.box(x, y, z, 6, w, .8, 'steel', top='steel2')
        s.box(x - 1, y, z + .8, 1, w, 6.5, 'steel2', right=lambda a, b, c: face(y + w - b, c - z - .8), cast=False)


def robot(s, x, y, z=0, ink='K', flip=False):
    """A small helper with a light on its head and one in its chest."""
    s.sprite(x, y, z, folk.ROBOT, swap={'K': ink, 'U': 'ong'}, flip=flip, shade=2.5)


class Wall:
    """Furniture against a wall, placed by how far along it and how far out from it.

    `front(u, v)` draws the side that faces the room, u running left to right as we read."""

    def __init__(self, s, right):
        self.s, self.right = s, right

    def at(self, a, out):
        return (a, out) if self.right else (out, a)

    def box(self, a, out, z, w, d, h, ink, top=None, front=None, end=None, **k):
        if self.right:
            left = (lambda x, y, c: front(x - a, c - z)) if callable(front) else front
            return self.s.box(a, out, z, w, d, h, ink, top=top, left=left, right=end, **k)
        right = (lambda x, y, c: front(a + w - y, c - z)) if callable(front) else front
        return self.s.box(out, a, z, d, w, h, ink, top=top, left=end, right=right, **k)

    def awning(self, a, out, z, w, deep, drop, ink, stripe=5):
        """Striped cloth sloping down from the wall at height z."""
        p = lambda u, o, c: (*self.at(u, o), c)
        n = lambda along, o, c, d: (*self.at(along, o), c, d)
        band = lambda x, y, c, q: ink if int(((x if self.right else y) - a) // stripe) % 2 == 0 else 'white'
        lo = z - drop
        self.s.hull([p(u, o, c) for u in (a, a + w) for o, c in ((out, z), (out, z - 1.5), (out + deep, lo), (out + deep, lo - 1.5))],
                    [n(1, 0, 0, a + w), n(-1, 0, 0, -a), n(0, -1, 0, -out), n(0, 1, 0, out + deep), n(0, drop / deep, 1, z + out * drop / deep), n(0, -drop / deep, -1, -(z - 1.5 + out * drop / deep))], band)
        for i in range(int(w // stripe)):
            self.box(a + i * stripe, out + deep - .5, lo - 4.5 + (i % 2) * .5, stripe, 1, 4, ink if i % 2 == 0 else 'white', cast=False)


def crate(s, x, y, z, w, d, h):
    """A cardboard parcel with tape across."""
    tape = lambda a, lo, n: lo + n / 2 - 1 <= a < lo + n / 2 + 1
    s.box(x, y, z, w, d, h, 'card', top=lambda a, b, c: 'tape' if tape(a, x, w) else 'card', left=lambda a, b, c: 'tape' if tape(a, x, w) and c > z + h * .55 else 'card', right='card2')


def lights(s, night, lamps, ambient=('#f1eeff', '#3d4189'), sun=.8, slope=(-.72, -.2, .52)):
    if night:
        for lamp in lamps:
            s.lamp(*lamp)
        s.look = ambient[1], (1, .8, .62), 7
        return s
    q = math.sqrt(sum(v * v for v in slope))
    s.sun = (tuple(v / q for v in slope), [v * sun for v in linear('#ffd9a0')])
    s.look = ambient[0], (1, .93, .83), 7
    return s


# ── ClapPaw ──────────────────────────────────────────────────────────────────
PULSE = ['....#......', '....#......', '...#.#.....', '###..#..###', '......##...']


def clappaw(night, pose=0):
    """The pet agent's clinic, which is mostly a living room. The tree has three tiers, like its memory."""
    s = Room(207, 172, 103, 66, night, INK)
    shell(s, 90, 90, 60, planks, 'cream', 'cream2', left=(28, 64, 20, 48))
    drapes(s, 28, 64, 13, 51, 'crimson')
    # the cat tree
    rope = lambda x, y, z: 'rope2' if int(z) % 3 == 0 else 'rope'
    s.box(50, 3, 0, 35, 25, 2.5, 'plush')
    s.cyl(59, 11, 2.5, 2.4, 35, rope)
    s.cyl(76, 12, 2.5, 2.4, 21, rope)
    s.cyl(61, 21, 2.5, 2.4, 8, rope)
    s.cyl(59, 11, 37.5, 8.5, 2.5, 'plush', top='plush2')
    s.box(67, 4, 23.5, 18, 16, 2.5, 'plush')
    s.box(52, 14, 10.5, 19, 14, 2.5, 'plush')
    # counter with its instruments
    door = lambda x, y, z: 'oak2' if (y - 21) % 16.7 < 1 or z > 13.6 else 'gold' if 7.5 <= (y - 21) % 16.7 < 9.5 and 9 < z < 10.5 else 'oak'
    s.box(1, 21, 0, 16, 51, 15, 'oak', top='white', right=door)
    laptop(s, 7, 44, 15, carve(PULSE, 0, 1, {'#': 'onr'}, 'scr'), 11)
    s.cyl(9, 30, 15, 2.6, 5, 'white', top='gold')
    s.cyl(9, 30, 20, 2.8, 1, 'crimson')
    s.cyl(10, 37, 15, 2.2, 4, 'leaf', top='leaf2')
    s.box(5, 62, 15, 7, 5, 1.6, 'crimson')
    s.box(5.5, 62, 16.6, 6, 5, 1.4, 'paperw')
    s.box(5, 62, 18, 7, 5, .8, 'crimson2')
    # medicine cabinet
    s.box(10, 0, 0, 26, 12, 32, 'white', left=lambda x, y, z: 'white2' if z % 10.6 < 1 or abs(x - 23) < .6 else 'steel2' if 4 <= z % 10.6 < 5.5 and (19 <= x < 21.5 or 24.5 <= x < 27) else 'white')
    s.box(15, 3, 32, 15, 7, 10, 'crimson', left=lambda x, y, z: 'white' if (abs(x - 22.5) < 1.1 and 34 < z < 40) or (abs(z - 37) < 1.1 and 19.5 < x < 25.5) else 'crimson')
    rug(s, 53, 56, 22, 'crimson', 'cream')
    plant(s, 12, 82)
    s.cyl(80, 35, 0, 4, 2.5, 'crimson', top='card2')
    s.cyl(80, 46, 0, 4, 2.5, 'blue', top='steel')
    s.sprite(60, 13, 40, folk.CAT_LOAF if pose != 2 else folk.CAT_LOAF_TAIL, swap=folk.BLACK, shade=3)
    s.sprite(77, 13, 26, folk.CAT_SIT if pose != 2 else folk.CAT_TAIL, shade=3)
    s.cyl(61, 21, 13, 5.5, 1.8, 'crimson', top=lambda x, y, z: 'crimson' if math.hypot(x - 61, y - 21) > 4 else 'pink')
    s.sprite(50, 62, .7, folk.GIRL_CAT if pose != 1 else folk.patch(folk.GIRL_CAT, folk.SHUT), shade=2.5)
    robot(s, 66, 54, .7, 'crimson')
    pendant(s, 38, 48, 55, 7, 66)
    return lights(s, night, [(42, 52, 49, 104, '#ffb765', 2.5), (8, 46, 30, 44, '#7f9cff', .5, 0), (15, 49, 20, 26, '#ff8f9c', .7, 0), (89, 89, 40, 130, '#ff9a80', .42, 0)])


# ── Shopify Apps ─────────────────────────────────────────────────────────────
BADGES = {
    'compass': ['.....#.....', '.....#.....', '....###....', '....#.#....', '..###.###..', '###..#..###', '..###.###..', '....#.#....', '....###....', '.....#.....', '.....#.....'],
    'play': ['...........', '..##.......', '..####.....', '..######...', '..########.', '..#########', '..########.', '..######...', '..####.....', '..##.......', '...........'],
    'parcel': ['...........', '.####.####.', '.####.####.', '.####.####.', '...........', '.#########.', '.#########.', '.#########.', '.#########.', '.#########.', '...........'],
    'wheel': ['.....#.....', '.#..###..#.', '..##...##..', '..#..#..#..', '.#...#...#.', '##.##.##.##', '.#...#...#.', '..#..#..#..', '..##...##..', '.#..###..#.', '.....#.....'],
}
APPS = [('Discoverly', 'GEO', 'crimson', 'compass'), ('MaxProof', 'Shoppable video', 'blue', 'play'), ('ShipLedger', '3PL', 'green', 'parcel'), ('StockSteer', 'Inventory', 'purple', 'wheel')]


def sign(ink, icon):
    """A round shop sign, 15 across."""
    rows = []
    for y in range(15):
        row = ''
        for x in range(15):
            q = math.hypot(x - 7, y - 7)
            mark = 2 <= x < 13 and 2 <= y < 13 and BADGES[icon][y - 2][x - 2] == '#'
            row += '.' if q > 7.5 else '#' if q > 6.4 else '+' if mark else '-'
        rows.append(row)
    return rows, {'#': 'white', '+': 'white', '-': ink}


def stall(s, wall, a, app):
    """One shop: counter, awning, a sign on top."""
    _, _, ink, icon = app
    w = 30
    wall.box(a, 0, 0, w, 1, 44, 'white', front=lambda u, v: ink + '2' if v < 14 else 'white2' if int(u) % 6 == 0 else 'white', cast=False)
    wall.box(a + 1, 9, 0, w - 2, 8, 12, ink, top='white', front=lambda u, v: 'white' if v > 10.5 else ink + '2' if v < 1.5 or u < 1 or u > w - 3 else ink)
    for k in (a + .5, a + w - 1.5):
        wall.box(k, 18, 0, 1, 1, 38, 'white', cast=False)
    wall.awning(a, 0, 45, w, 20, 8, ink)
    rows, swap = sign(ink, icon)
    x, y = wall.at(a + w / 2, 7)
    s.sprite(x, y, 43, rows, swap=swap, glow=s.night)


def globe(s, x, y, z):
    s.cyl(x, y, z, 2.6, 1, 'gold2')
    s.cyl(x, y, z + 1, .8, 2.5, 'gold')
    s.ball(x, y, z + 8, 5.4, lambda a, b, c: 'leaf3' if math.sin(a * .9 + 1) + math.sin(b * .8 + c * .7) + math.sin(c * 1.1) > .35 else 'blue')


def shopify(night, pose=0):
    """Four apps, four stalls under one roof."""
    s = Room(207, 172, 103, 66, night, INK)
    shell(s, 90, 90, 60, checks('tile', 'tile2'), 'lilac', 'lilac2')
    west, north = Wall(s, False), Wall(s, True)
    for wall, a, app in ((west, 55, APPS[0]), (west, 21, APPS[1]), (north, 21, APPS[2]), (north, 55, APPS[3])):
        stall(s, wall, a, app)
    # Discoverly: a globe and a map
    west.box(60, 1, 17, 20, .5, 14, 'sky', front=lambda u, v: 'leaf3' if math.sin(u * .7) + math.sin(v * .9 + 2) > .7 else 'sky2', cast=False, soft=True)
    globe(s, 13, 76, 12)
    s.box(11, 62, 12, 3, 5, 5, 'gold', right=lambda x, y, z: 'gold2' if z > 15.8 else 'gold')
    # MaxProof: a screen that plays, a lamp on a stand
    west.box(26, 1, 15, 20, 1, 15, 'ink', front=carve(['#....', '##...', '###..', '####.', '###..', '##...', '#....'], 8, 4, {'#': 'on'}, lambda u, v: 'dark' if u < 1 or u > 19 or v < 1 or v > 14 else 'onb' if v < 2.4 and u < 12 else 'scr2'), cast=False, soft=True)
    s.box(12, 40, 12, 4, 6, 3, 'crimson', top='crimson2')
    s.box(12, 28, 12, 3, 3, 6, 'pink', top='white')
    s.box(12, 33, 12, 3, 3, 4, 'gold', top='white')
    s.cyl(28, 25, 0, 3, 1, 'dark')
    s.cyl(28, 25, 1, .8, 19, 'dark', cast=False)
    s.sprite(28, 25, 19, ['..###..', '.#+++#.', '#+...+#', '#+...+#', '#+...+#', '.#+++#.', '..###..'], swap={'#': 'dark', '+': 'bulb'})
    # ShipLedger: parcels
    crate(s, 24, 10, 12, 9, 6, 7)
    crate(s, 35, 10, 12, 7, 6, 5)
    crate(s, 25, 10.5, 19, 6, 5, 5)
    # StockSteer: shelves
    north.box(58, 1, 13, 24, 4, 19, 'white', front=lambda u, v: 'white2' if v % 6.3 < 1.2 else ('white', 'purple', 'gold', 'pink', 'blue', 'white', 'crimson', 'green')[(int(u // 4) + int(v // 6.3) * 3) % 8] if u % 4 >= .9 and v % 6.3 < 5 else 'purple2')
    s.box(62, 11, 12, 8, 4, 1, 'steel')
    s.box(73, 10, 12, 6, 5, 5, 'purple', top='pink')
    # deliveries
    s.sprite(48, 46, 0, folk.GIRL_PARCEL if pose != 1 else folk.patch(folk.GIRL_PARCEL, folk.SHUT), shade=2.5)
    robot(s, 70, 40, 0, 'K')
    crate(s, 32, 66, 0, 12, 10, 6)
    s.sprite(37, 70, 5, folk.CAT_PEEK, swap=folk.GINGER)
    s.sprite(70, 66, 0, folk.CAT_SIT if pose != 2 else folk.CAT_TAIL, flip=True, shade=2.5)
    stalls = [(16, 70, '#ffb765'), (16, 36, '#ffc98a'), (36, 16, '#ffb765'), (70, 16, '#ffc07a')]
    lamps = [(x, y, 24, 33, ink, 2.8) for x, y, ink in stalls] + [(64, 64, 60, 118, '#ffcf9c', 1.35), (62, 60, 30, 60, '#ffe0ba', 1.2, None), (89, 89, 40, 130, '#8f86ff', .3, 0)]
    return lights(s, night, lamps, sun=.55, slope=(.3, -.62, .72))


# ── meeting ──────────────────────────────────────────────────────────────────
def bubble(ink, bars):
    """A speech bubble holding a scrap of waveform."""
    w = len(bars) * 2 + 5
    rows = ['.' + '#' * (w - 2) + '.'] + ['#' * w for _ in range(7)] + ['.' + '#' * (w - 2) + '.', '...##' + '.' * (w - 5), '...#' + '.' * (w - 4)]
    rows = [list(r) for r in rows]
    for i, b in enumerate(bars):
        for k in range(b):
            rows[4 - b // 2 + k][3 + i * 2] = '+'
    return [''.join(r) for r in rows], {'#': ink, '+': 'on'}


def meeting(night, pose=0):
    """Who said what: every voice at the table gets a track of its own on the wall."""
    s = Room(138, 122, 69, 52, night, INK)
    shell(s, 56, 56, 46, planks, 'sage', 'sage2')
    west, north = Wall(s, False), Wall(s, True)
    voice = lambda u, k: abs(math.sin(u * 1.9 + k * 2) + math.sin(u * .77 + k)) * 1.5

    def tracks(u, v):
        if u < 1 or u >= 37 or v < 1 or v >= 25:
            return 'steel2'
        k = int((v - 2) // 7.6)
        mid = 2 + k * 7.6 + 3.8
        for a, b, w in ((3, 9, 0), (10, 15, 1), (16, 23, 2), (24, 28, 0), (26, 35, 1), (30, 35, 2)):
            if a <= u < b and w == 2 - k and abs(v - mid) < .6 + voice(int(u), k) and int(u) % 2 == 0:
                return ('onr', 'onb', 'ong')[w]
        return 'scr2' if abs(v - mid) < .5 and k < 3 else 'scr'
    west.box(8, 0, 13, 38, 1.5, 26, 'dark', front=tracks, top='steel2')
    north.box(7, 0, 0, 42, 7, 36, 'oak', top='oak2', front=lambda u, v: 'oak2' if u < 1.5 or u > 40.5 or 20 < u < 21.2 or v > 34.5 else books(3)(u, v - 0))
    plant(s, 52, 5, 0, .7, 'clay')
    s.cyl(31, 31, 0, 3, 8, 'walnut2')
    s.cyl(31, 31, 8, 14.5, 2, 'walnut', top=lambda x, y, z: 'oak' if math.hypot(x - 31, y - 31) < 13 else 'walnut')
    s.sprite(31, 31, 10, ['.jj.', 'jggj', 'jghj', 'jghj', '.jj.', '.jj.', 'jjjj'])
    s.box(36, 24, 10, 6, 5, .6, 'paperw')
    s.box(23, 37, 10, 5, 6, .6, 'paperw')
    for x, y, cat, flip in ((16, 47, folk.WHITE, False), (47, 16, folk.GINGER, True)):
        s.cyl(x, y, 0, 5, 7, 'crimson' if flip else 'blue', top='pink' if flip else 'sky2')
        s.sprite(x, y, 7, folk.CAT_SIT, swap=cat, flip=not flip, shade=3)
    s.sprite(17, 17, 0, folk.GIRL if pose != 1 else folk.patch(folk.GIRL, folk.SHUT), shade=3)
    s.sprite(48, 48, 0, folk.CAT_BACK, swap=folk.BLACK, shade=3)
    talk = [((17, 17, 32), 'onr', (3, 5, 3)), ((16, 47, 21), 'onb', (1, 3, 5)), ((47, 16, 21), 'ong', (5, 3, 1))]
    for k, ((x, y, z), ink, bars) in enumerate(talk):
        if pose >= 3 and k != pose - 3:                          # poses 3 to 5: one of them has the floor
            continue
        rows, swap = bubble(ink, bars)
        s.sprite(x, y, z, rows, swap=swap, dx=5 if ink != 'onb' else -3)
    return lights(s, night, [(30, 30, 43, 86, '#ffbd70', 2.5), (6, 28, 26, 34, '#8fb4ff', .8, 0), (55, 55, 34, 90, '#ff9a80', .4, 0)], sun=.5, slope=(.25, -.62, .74))


# ── bid ──────────────────────────────────────────────────────────────────────
def bid(night, pose=0):
    """The study where proposals get written."""
    s = Room(138, 122, 69, 52, night, INK)
    shell(s, 56, 56, 46, planks, 'night', 'night2')
    west, north = Wall(s, False), Wall(s, True)
    # the plan of the agent: a graph of steps
    nodes = [(5, 13, 'ony'), (14, 19, 'onb'), (14, 7, 'onp'), (24, 13, 'ong'), (33, 13, 'onr')]
    links = [(0, 1), (0, 2), (1, 3), (2, 3), (3, 4)]

    def graph(u, v):
        if u < 1 or u >= 37 or v < 1 or v >= 25:
            return 'oak'
        for x, y, ink in nodes:
            if math.hypot(u - x - .5, v - y - .5) < 3:
                return ink
        for a, b in links:
            (x0, y0, _), (x1, y1, _) = nodes[a], nodes[b]
            t = (u - x0) / (x1 - x0)
            if 0 <= t <= 1 and abs(y0 + (y1 - y0) * t - v + .5) < .8:
                return 'steel2'
        return 'paperw'
    west.box(9, 0, 13, 38, 1.5, 26, 'oak', front=graph, top='oak2')
    north.box(4, 0, 0, 30, 7, 38, 'walnut', top='walnut2', front=lambda u, v: 'walnut2' if u < 1.5 or u > 28.5 or v > 36.5 else books(8, wide=(3, 4), shelf='walnut2', gap='ink')(u, v))
    north.box(38, 0, 17, 15, 1, 19, 'gold2', front=lambda u, v: 'gold2' if u < 1 or u >= 14 or v < 1 or v >= 18 else 'crimson' if math.hypot(u - 10, v - 5) < 2.4 else 'steel' if int(v) in (15, 12, 10, 8) and (3 <= u < 12 if v < 14 else 5 <= u < 10) and not (u > 7 and v < 9) else 'paperw', cast=False)
    # the desk
    s.box(15, 24, 0, 30, 14, 11, 'oak', top='oak', left=lambda x, y, z: 'oak2' if z > 9.5 or (x - 15) % 10 < 1 else 'gold' if 6 < z < 7.5 and 4 < (x - 15) % 10 < 7 else 'oak')
    s.box(14, 23, 11, 32, 16, 1.4, 'walnut')
    s.sprite(26, 21, 9, folk.GIRL_DESK if pose != 1 else folk.patch(folk.GIRL_DESK, folk.SHUT), shade=2.5)
    for k in range(5):                                           # the pile of proposals
        s.box(16 + k % 2 * .8, 27 + k % 3 * .5, 12.4 + k * 1.8, 8, 9, 1.4, 'paperw', top='paperw', left='paperl' if k % 2 else 'white2', right='steel')
    s.box(16, 30.5, 12.4, 9, 2, 9, 'crimson')
    s.box(28, 30, 12.4, 9, 7, .6, 'paperw', top=lambda x, y, z: 'steel2' if int(y) % 2 == 0 and 29 < x < 35.5 else 'paperw')
    s.cyl(39, 36, 12.4, 1.6, 4, 'crimson')
    s.cyl(42, 28, 12.4, 2.4, 1, 'gold2')
    s.cyl(42, 28, 13.4, .7, 7, 'gold')
    s.cyl(42, 28, 19, 5, 6, 'paper', r2=3)
    for k in range(3):
        s.box(12 + k, 45 + k % 2, k * 2.4, 12, 9, 2, 'paperw', left='paperl', right='steel')
    s.sprite(18, 49, 7, folk.CAT_LOAF if pose != 2 else folk.CAT_LOAF_TAIL, shade=3)
    crate(s, 40, 44, 0, 9, 8, 6)
    s.box(41, 45, 6, 7, 6, 3, 'paperw', left='paperl', right='steel')
    return lights(s, night, [(42, 30, 23, 76, '#ffbe72', 2.4), (28, 34, 43, 90, '#ffc98f', 2.1), (55, 55, 34, 90, '#a58fff', .35, 0)], sun=.5, slope=(.25, -.62, .74))


# ── flow-kit ─────────────────────────────────────────────────────────────────
def belt(s, z=7):
    """A square loop of conveyor, 40 across and 9 wide."""
    a, b, w = 11, 51, 9
    tread = lambda q: 'dark' if int(q) % 4 == 0 else 'steel2'
    for x, y, ww, dd, along in ((a, a, b - a, w, 0), (a, b - w, b - a, w, 0), (a, a + w, w, b - a - 2 * w, 1), (b - w, a + w, w, b - a - 2 * w, 1)):
        s.box(x, y, 3, ww, dd, z - 3, 'steel', top=lambda p, q, r, k=along: tread(q if k else p), left=lambda p, q, r: 'gold' if r > z - 1.5 else 'steel', right=lambda p, q, r: 'gold2' if r > z - 1.5 else 'steel2')
    for x, y in ((a + 1, b - 3), (b - 3, a + 1), (b - 3, b - 3), (a + 18, b - 3), (b - 3, a + 18)):
        s.box(x, y, 0, 2, 2, 3, 'dark')


def carried(step):
    """Where the work is on the loop: [(x, y, how far along it has come)]."""
    side, out = 31, []
    for k in range(4):
        q = (k * side + step * side / 4 + 4) % (4 * side)
        i, t = int(q // side), q % side
        out.append(((15.5 + t, 15.5), (46.5, 15.5 + t), (46.5 - t, 46.5), (15.5, 46.5 - t))[i] + (i,))
    return out


def flow_kit(night, pose=0):
    """One line, several agents: each adds its part and passes the work on."""
    s = Room(138, 122, 69, 52, night, INK)
    shell(s, 56, 56, 46, checks('mint', 'mint2'), 'sky', 'sky2')
    west, north = Wall(s, False), Wall(s, True)
    note = {(0, 0): 'pink', (0, 1): 'gold', (0, 2): 'pink', (1, 0): 'onb', (1, 1): 'gold', (2, 0): 'leaf3', (2, 1): 'leaf3', (2, 2): 'onb'}

    def kanban(u, v):
        if u < 1 or u >= 33 or v < 1 or v >= 23:
            return 'steel2'
        i, j = int((u - 1) // 10.7), int((22 - v) // 6.4)
        p, q = (u - 1) % 10.7, (22 - v) % 6.4
        if p < .9 and i:
            return 'steel'
        return note[i, j] if (i, j) in note and 2 <= p < 9 and 1.4 <= q < 5.6 else 'white'
    west.box(11, 0, 17, 34, 1.5, 24, 'white', front=kanban, top='steel2')
    rack = [(6, 9, 5, 'crimson'), (17, 12, 6, 'steel2'), (29, 8, 5, 'gold')]

    def gears(u, v):
        for x, y, r, ink in rack:
            q, t = math.hypot(u - x, v - y), math.atan2(v - y, u - x)
            if q < r * .32:
                return 'white2'
            if q < r - 1 + 1.3 * (math.sin(t * 8) > 0):
                return ink
        return 'white2' if u < 1 or u >= 35 or v < 1 or v >= 21 else 'cream2' if int(u) % 4 == 2 and int(v) % 4 == 2 else 'cream'
    north.box(12, 0, 18, 36, 1.5, 22, 'cream', front=gears, top='white2')
    belt(s)
    for x, y, i in carried(max(0, pose - 2)):                    # poses 3 to 5: the work moves on
        inks = [('paperw', 'paperl', 'steel'), ('sky2', 'blue', 'blue2'), ('leaf3', 'green', 'green2'), ('pink', 'crimson', 'crimson2')][i]
        s.box(x - 3, y - 3, 7, 6, 6, 5, inks[0], left=inks[1], right=inks[2])
    robot(s, 6, 30, 0, 'gold')
    robot(s, 31, 5, 0, 'blue')
    robot(s, 53, 32, 0, 'green', True)
    robot(s, 32, 54, 0, 'crimson')
    s.box(25, 25, 0, 12, 12, 5, 'oak', top='oakf3')
    s.sprite(31, 31, 5, folk.CAT_SIT if pose != 2 else folk.CAT_TAIL, shade=3)
    return lights(s, night, [(31, 31, 36, 86, '#ffc487', 2.0), (6, 28, 40, 40, '#8fb4ff', .5, 0), (55, 55, 34, 90, '#7fa0ff', .4, 0)], sun=.5, slope=(.25, -.62, .74))


# ── the two links ────────────────────────────────────────────────────────────
def plinth(s, x, y, w, d, top):
    side = lambda a, b, c: 'slab2' if c < -3 else 'slab'
    s.box(x, y, -5, w, d, 5, 'slab', top=top, left=side, right=side)


def crown(s, x, y, z, wide, tall, seed, tones=('w', 'p', 'P', 'k'), lumps=6, rough=1.0):
    """Blossom: a few round masses, paler where they face the light, broken up into flowers."""
    rng = Rng(seed)
    turn = rng.uniform(0, 6)
    parts = [(0, 0, .1, .62)] + [(math.cos(turn + k * 2 * math.pi / lumps) * .62, math.sin(turn + k * 2 * math.pi / lumps) * .62, rng.uniform(-.55, .35), rng.uniform(.42, .56)) for k in range(lumps)] + [(-.1, -.1, .72, .46)]
    for k, (dx, dy, dz, r) in enumerate(parts):
        cx, cy, cz, r = x + dx * wide, y + dy * wide, z + dz * tall, r * wide * 1.15

        def ink(a, b, c, cx=cx, cy=cy, cz=cz, r=r):
            k = ((c - cz) * 1.05 - (a - cx) * .5 + (b - cy) * .12) / r + (c - z) / tall * .35
            k += (noise(a * .8 + 40, b * .8 + c * .8 + 40, seed) - .5) * 1.5 * rough
            return tones[0 if k > .62 else 1 if k > .02 else 2 if k > -.62 else 3]
        s.ball(cx, cy, cz, r, ink, cast=False)
    q = wide * .8
    s.casts.append((x - q, y - q, z - tall * .7, x + q, y + q, z + tall))


def sapling(s, x, y, tall, wide, seed=3):
    """A young cherry tree in flower."""
    s.cyl(x, y, 0, 1.7, tall, 'bark', r2=1.1)
    crown(s, x, y, tall + 1, wide, wide * .8, seed)


def repositories(night, pose=0):
    """A chest with a drawer for every repository."""
    s = Room(76, 92, 38, 60, night, INK)
    plinth(s, -16, -16, 32, 32, planks)
    front = lambda u, v: 'walnut2' if u % 10 < 1 or v % 8 < 1 else 'gold' if 4 <= u % 10 < 7 and 4 <= v % 8 < 5.5 else 'oak' if (int(u // 10) * 5 + int(v // 8) * 3) % 4 else 'oakf2'
    west = Wall(s, False)
    west.box(-15, -14, 0, 31, 14, 2, 'walnut2')
    west.box(-15, -14, 2, 31, 14, 33, 'oak', top='oakf3', front=front, end=lambda x, y, z: 'oak2' if z < 3 or z > 34 or x < -13 or x > -1 else 'oak')
    west.box(-16, -15, 35, 33, 16, 1.6, 'walnut')
    # one drawer stands open, full of folders
    s.box(0, -14, 18, 9, 9, 7, 'oak', top='walnut2', right=lambda x, y, z: 'walnut2' if y < -13 or y > -6 or z < 19 or z > 24 else 'gold' if -11 < y < -8 and 21 < z < 22.6 else 'oakf2', left='oak2')
    for k, ink in enumerate(('blue', 'paperw', 'crimson', 'gold')):
        s.box(1 + k * 1.9, -13, 22, 1.2, 7, 5.5 + k % 2, ink, cast=False)
    s.sprite(-7, 7, 36.6, folk.CAT_LOAF if pose != 2 else folk.CAT_LOAF_TAIL, shade=2)
    for k, ink in enumerate(('crimson', 'blue', 'gold')):
        s.box(-11 + k % 2, -12, 36.6 + k * 2.4, 9 - k, 8, 2.2, ink, top=ink, right='paperw', left='paperl')
    s.sprite(9, 9, 0, folk.GIRL_BACK, shade=2)
    return lights(s, night, [(18, 6, 46, 84, '#ffc27c', 2.2), (40, 40, 20, 90, '#8f86ff', .5, 0)], sun=.45, slope=(.5, .1, .8))


XMARK = ['ww......ww', '.ww....ww.', '..ww..ww..', '...www....', '....ww....', '....www...', '..ww..ww..', '.ww....ww.', 'ww......ww']


def x(night, pose=0):
    """The pillar box at the corner; it only takes letters to X."""
    s = Room(76, 92, 38, 60, night, INK)
    slabs = lambda a, b, c: 'lilac2' if int(a + 16) % 8 == 0 or int(b + 16) % 8 == 0 else 'lilac'
    plinth(s, -16, -16, 32, 32, slabs)
    s.box(-16, -16, 0, 12, 32, 1, 'leaf3', top=lambda a, b, c: 'leaf' if math.sin(a * 2.7) + math.sin(b * 3.1 + a) > .9 else 'leaf3')
    sapling(s, -9, 2, 33, 10)
    s.cyl(7, 3, 0, 8.4, 3, 'crimson2')
    s.cyl(7, 3, 3, 7.2, 26, 'crimson')
    s.cyl(7, 3, 29, 8.6, 2.2, 'crimson')
    s.cyl(7, 3, 31.2, 7.6, 3.4, 'crimson', r2=3.4)
    s.sprite(13.5, 9.5, 25, ['~~~~~~~~~~~', '.#########.', '.#########.'], swap={'#': 'ink', '~': 'pink'})
    s.sprite(13.5, 9.5, 8, ['.111111111111.', '11111111111111'] + ['11' + r.replace('.', '1') + '11' for r in XMARK] + ['11111111111111', '.111111111111.'])
    s.sprite(-7, 13, 1, folk.CAT_SIT if pose != 2 else folk.CAT_TAIL, swap=folk.BLACK, shade=2)
    return lights(s, night, [(26, 14, 50, 90, '#ffc27c', 2.2), (40, 40, 20, 90, '#8f86ff', .5, 0)], sun=.45, slope=(.5, .1, .8))
