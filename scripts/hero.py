"""The title picture: the heroine on the hill above the town, and the name across the sky."""
import math
import os

from flora import BUD, NEAR, PETALS, blossom, bough, leaf
from iso import limit
from lettering import ART, pixels
from pixel import BAYER, Art, Rng, colour, ellipse, grow
from scenery import Town, cloud, heap, noise, ridge, sky
from svg import Motion, bands

W, H, HORIZON = 414, 296, 186
HX, HY = 253, 70                 # where the heroine stands
NAME = 'JAHSEH'
LINES = ['AI agents · local LLM inference', '0→1 products']

SKY = ([(0, '#2f62cc'), (.13, '#3a70da'), (.26, '#4a82e6'), (.39, '#6198f0'), (.51, '#7eb0f7'), (.62, '#9dc6fb'), (.73, '#bcd9fd'), (.83, '#d6e7fe'), (.92, '#eaf2ff'), (1, '#fbf6f4')],
       [(0, '#0b0e2f'), (.13, '#10143c'), (.26, '#171a4b'), (.39, '#20215c'), (.51, '#2d296d'), (.62, '#3f337d'), (.73, '#573f8a'), (.83, '#754d92'), (.92, '#9a6093'), (1, '#c67f8e')])
CLOUD = (['#86a5ea', '#9fbaf3', '#bcd0fa', '#d8e4fd', '#eff4ff', '#ffffff'], ['#26245f', '#332d73', '#443886', '#5a4898', '#7a60aa', '#a583bd'])
HILLS = (['#a4bdf1', '#86a3e4'], ['#4c3a80', '#3a3274'])
SEA = (['#d3e4fd', '#a6c4f9', '#86adf1', '#6f9aea'], ['#8c5c92', '#5d4689', '#40387c', '#302e6c'])
LETTERS = (['#ffffff', '#f3f8ff', '#e3edff'], ['#ffffff', '#f4efff', '#dcd4f8'])
SMALL = ('#1b2a72', '#f3edff')
RIM = ({'0': '#4a5bb0', '1': '#4a5bb0', '2': '#5b6fc8', '3': '#7d8ff0', '4': '#5f7be8', '5': '#a583ea', 't': '#e0254b', 's': '#e0254b', 'q': '#f8566f', 'r': '#f8566f'},
       {'0': '#8d7fd6', '1': '#8d7fd6', '2': '#9a8ce2', '3': '#b3a6f2', '4': '#8f93f0', '5': '#c79cf0', 't': '#ee6f8c', 's': '#ee6f8c', 'q': '#ff8ea0', 'r': '#ff8ea0', 'V': '#fff3e4', 'v': '#fff3e4', 'x': '#fff3e4'})

# three tones for every surface in the town, from lit to shaded
TOWN = ({'haze': '#cfe0fd', 'roof1': ('#6c83c6', '#5165ac', '#3c4c8e'), 'roof2': ('#d08a78', '#b26763', '#8c4a55'), 'roof3': ('#78a3a4', '#598790', '#45697b'),
         'roof4': ('#9aa0c4', '#7a80ab', '#5f648f'), 'wall1': ('#fffaf0', '#ecebf6', '#c5c9e6'), 'wall2': ('#fdefdc', '#ead9d3', '#c2b3c6'), 'wall3': ('#eef3ff', '#d3ddf5', '#abb9e0'),
         'glass': ('#8fb0ea', '#6f8fd0'), 'lamp': ('#ffe9b0', '#ffd98a', '#ffc86a'), 'flat': ('#e3e5f4', '#c3c7e2'), 'sakura': ('#fff0f4', '#ffd3df', '#f8aec6', '#dc8bb0'),
         'green': ('#a5d0a8', '#7fb592', '#5c987f', '#477c70'), 'bark': ('#6b4a5e',), 'land': ('#c5d0e9',)},
        {'haze': '#4b3d86', 'roof1': ('#3b4794', '#2c3578', '#1f265b'), 'roof2': ('#653d76', '#4d2e64', '#382150'), 'roof3': ('#345580', '#26406a', '#1b2f53'),
         'roof4': ('#474a86', '#363970', '#272a58'), 'wall1': ('#6d6bb4', '#525098', '#3a3a78'), 'wall2': ('#75629f', '#594a86', '#40366b'), 'wall3': ('#5e6bb6', '#465299', '#323c79'),
         'glass': ('#262b66', '#1f245a'), 'lamp': ('#ffe9a8', '#ffcd6e', '#ffab58'), 'flat': ('#4e5196', '#3a3d7c'), 'sakura': ('#e6aecb', '#bf87b7', '#8f61a0', '#654686'),
         'green': ('#3f6a80', '#30536e', '#25415c', '#1c324c'), 'bark': ('#2a1f4a',), 'land': ('#2b2d62',)})


def load(name):
    """Read a text sprite; an optional first line '@ x y' is its offset."""
    with open(os.path.join(ART, name), encoding='utf-8') as fh:
        rows = fh.read().split('\n')
    dx = dy = 0
    if rows[0].startswith('@'):
        dx, dy = map(int, rows.pop(0)[1:].split())
    return {(x + dx, y + dy): ch for y, r in enumerate(rows) for x, ch in enumerate(r) if ch != '.'}


def town(c, night):
    rng, sea = Rng(11), SEA[night]
    t = Town(c, W, H, HORIZON, TOWN[night], night, cx=170)

    def coast(x):
        return 545 + 34 * math.sin(x * .011 + 1) + 20 * noise(x * .02, 0, 5) - (120 if x > 105 else 0)

    def canal(y):
        return -34 + (y - 95) * .17 + 12 * math.sin(y * .016)

    def where(x, y):
        """The place on the ground seen through pixel (x, y)."""
        far = t.f * (t.eye - 3) / (y + .5 - t.hz)
        for _ in range(4):
            far = t.f * (t.eye - t.ground(far)) / (y + .5 - t.hz)
        return (x - t.cx) * far / t.f, far
    for y in range(HORIZON, H):
        for x in range(W):
            d = y - HORIZON
            c[x, y] = sea[0 if d < 2 else 1 if d < 5 else 2 if d < 11 else 3]
            if d > 3:
                gx, gy = where(x, y)
                if gy < coast(gx):
                    c[x, y] = t.haze('land', gy)
                if gy < 545 and abs(gx - canal(gy)) < 4.5:
                    c[x, y] = sea[1 if (x + y * 3) % 7 == 0 else 2]
    for i in range(-50, 80):
        for j in range(-20, 80):
            if j % 3 == 2 or i % 7 == 6:                        # streets
                continue
            p, q = i * 12.5 + rng.uniform(-1, 1), j * 13 + rng.uniform(-1, 1)
            x, y = p * t.cos - q * t.sin, 95 + p * t.sin + q * t.cos
            if not 97 < y < coast(x) - 8 or abs(x - canal(y)) < 14 or abs(t.f * x / y + t.cx - W / 2) > W / 2 + 30:
                continue
            k = rng.uniform()
            if k < .10:
                t.tree(x, y, rng.uniform(3.4, 5), rng, rng.pick(['sakura', 'green', 'green']))
            elif k < .16 and y > 150:
                t.house(x, y, 11, 13, rng.uniform(12, 19), 'roof4', 'wall3', rng, 0, True)
            else:
                t.house(x, y, rng.uniform(7.5, 10), rng.uniform(8, 10.5), rng.pick([5.5, 6, 9.5]), rng.pick(['roof1', 'roof1', 'roof1', 'roof2', 'roof3', 'roof4']),
                        rng.pick(['wall1', 'wall1', 'wall2', 'wall3']), rng, rng.range(0, 1))
    for s in (-1, 1):                                            # cherry trees along the water
        y = 100 + 5 * (s > 0)
        while y < 540:
            t.tree(canal(y) + s * rng.uniform(7.6, 9.6), y, rng.uniform(3.6, 5), rng)
            y += rng.uniform(13, 18)
    t.paint()


def ferry(c, x, y, night):
    hull, deck, light = ('#ffffff', '#5f7fcc', '#33488f') if not night else ('#6a5a9a', '#ffd98a', '#2a2660')
    for i in range(11):
        c[x + i, y] = light
        if 1 <= i <= 9:
            c[x + i, y - 1] = hull
        if 2 <= i <= 7:
            c[x + i, y - 2] = deck if i % 2 else hull
        if 3 <= i <= 6:
            c[x + i, y - 3] = hull


def branch(night):
    """The flowering bough that crosses in front of her."""
    a, d = Art(W + 20, H + 30), math.radians
    bough(a, [(428, 250), (404, 266), (378, 276), (346, 283), (312, 282), (284, 286), (258, 282), (236, 285)], 9, 1.4)
    bough(a, [(312, 281), (298, 272), (286, 266), (277, 256)], 3, 1.4)
    for k in ((258, 282, 18, d(150)), (286, 266, 16, d(230)), (352, 282, 19, d(70)), (396, 270, 19, d(-50)), (300, 284, 17, d(100))):
        leaf(a, *k)
    for k in ((372, 291, 12, d(-20), .8, d(20), True), (334, 291, 11, d(-60), .8, d(-20), True), (412, 282, 13, d(-60), .8, d(30), True)):
        blossom(a, *k)
    for k in ((397, 271, 16, d(-80)), (355, 283, 14, d(-100)), (310, 280, 13, d(-64)), (415, 252, 13, d(-90)), (378, 270, 10, d(-70)), (333, 280, 10, d(-88)), (285, 284, 10, d(-96)), (262, 282, 8, d(-70))):
        blossom(a, *k)
    for pts, (bx, by) in (([(277, 256), (274, 251), (273, 246)], (271, 241)), ([(236, 285), (231, 282), (227, 281)], (223, 276))):
        a.line(pts, 'l')
        a.sprite(bx, by, BUD)
    return {p: colour(ch, night) for p, ch in a.g.items() if p[0] < W and p[1] < H}


def corner(y):
    """How far row y stays away from the sides: the panel has rounded corners."""
    k = min(y, H - 1 - y)
    return (7, 5, 3, 2, 2, 1, 1)[k] if k < 7 else 0


def trim(px):
    return {(x, y): c for (x, y), c in px.items() if 0 <= y < H and corner(y) <= x < W - corner(y)}


def backdrop(night):
    """Everything behind her except the sky itself."""
    c, rng = {}, Rng(29)
    tones = CLOUD[night]
    if night:
        for _ in range(130):
            x, y = rng.range(2, W - 3), int(rng.uniform() ** 1.4 * 150) + 2
            if 14 < x < 244 and 84 < y < 122:                    # not among the words
                continue
            c[x, y] = rng.pick(['#4b4c92', '#6f6db4', '#a8a4e0', '#f3edff'])
        mx, my, r = 222, 133, 15
        for x, y in ellipse(mx, my, r + 9):
            k = math.hypot(x - mx, y - my)
            if k <= r:
                c[x, y] = '#fff3d6' if noise(x * .17, y * .17, 4) < .62 or k > r - 2 else '#f6dcb8'
            elif (BAYER[y % 8][x % 8] + .5) / 64 < .5 * (1 - (k - r) / 9):
                c[x, y] = '#5d4a8f'
    cloud(c, W, H, heap(176, HORIZON + 6, 214, 74, Rng(5), 130), tones, seed=3)
    cloud(c, W, H, heap(392, HORIZON + 6, 120, 66, Rng(6), 70), tones, seed=8)
    cloud(c, W, H, heap(26, HORIZON + 5, 170, 56, Rng(9), 90), tones, seed=9)
    ridge(c, W, HORIZON + 1, 19, .02, 4, HILLS[night][0])
    ridge(c, W, HORIZON + 1, 10, .035, 9, HILLS[night][1])
    town(c, night)
    return c


def sparkle(c, night, turn):
    """Light on the water; `turn` picks one of two patterns."""
    out, sea = {}, SEA[night]
    for y in range(HORIZON, HORIZON + 26):
        d = y - HORIZON
        for x in range(150, 262):
            near = 1 - abs(x - 214) / (10 + d * 1.6)
            if c.get((x, y)) in sea and near > 0 and noise(x * .22, y * 1.7, 21 + turn * 5) < near * .72:
                out[x, y] = ('#ffffff' if d > 6 or near > .6 else '#e6f0ff') if not night else ('#ffdcae' if near > .55 else '#d29aa8')
    return out


def heroine(night):
    """Her pixels, and the ones that change when she blinks."""
    front = {(x + HX, y + HY): ch for (x, y), ch in load('heroine.txt').items() if x + HX < W and y + HY < H}
    c = {p: colour(ch, night) for p, ch in front.items()}
    for (x, y), ch in front.items():                             # light along the side that faces the sky
        if x - HX <= 96 and not ((x - 1, y) in front and (x - 1, y - 1) in front) and ch in RIM[night] and not (ch in 'Vvx' and y - HY > 48):
            c[x, y] = RIM[night][ch]
    shut = {(x + HX, y + HY): colour(ch, night) for (x, y), ch in load('heroine-blink.txt').items()}
    return c, {p: v for p, v in shut.items() if c.get(p) != v}


def compose(night):
    """The sky as markup, the picture in front of it, and what moves."""
    back = backdrop(night)
    light = [sparkle(back, night, k) for k in (0, 1)]
    calm = {p: back[p] for p in set(light[0]) | set(light[1])}
    c = limit(back, 72)
    her, shut = heroine(night)
    clear = grow(set(her), 2)
    for x, y in pixels(NAME, 'name', 18, 79):
        if (x, y) not in clear:
            k = (y - 11) / 68 * 2.2 - .3 + (BAYER[y % 4 * 2][x % 4 * 2] // 4 / 16 - .5) * 1.1
            c[x, y] = LETTERS[night][max(0, min(2, round(k)))]
    for k, words in enumerate(LINES):
        c.update({p: SMALL[night] for p in pixels(words, 'body', 20, 97 + k * 14)})
    c.update(light[0])
    m = Motion()
    m.over({**calm, **light[1]}, [(0, 1.1), (1, 1.1)])
    ship = {}
    ferry(ship, 0, 0, night)
    m.path(ship, [(k / 90, k - 60, 0, 1) for k in range(91)], 270, 90, (124, HORIZON + 6))
    if night:
        for k, (x, y) in enumerate(((143, 7), (262, 12), (246, 98), (404, 100))):      # a few bright stars
            m.over({(x, y): '#ffffff', (x - 1, y): '#a8a4e0', (x + 1, y): '#a8a4e0', (x, y - 1): '#a8a4e0', (x, y + 1): '#a8a4e0'}, [(1, 2.6 + k * .7), (0, .5 + k * .2)], k)
    m.still(trim(her))
    m.over(shut, [(0, 4.4), (1, .16), (0, 3.1), (1, .14), (0, .2), (1, .14)], 2)
    m.still(trim(branch(night)))
    for k, (x, y, s, d) in enumerate(((66, 150, 15, 0), (148, 214, 17, 6), (214, 168, 14, 3), (26, 226, 16, 11), (300, 208, 15, 8), (388, 176, 18, 2), (108, 256, 13, 9))):
        rows = (NEAR if k in (1, 5) else PETALS)[k % 4]
        m.petal({(i, j): colour(ch, night) for j, r in enumerate(rows) for i, ch in enumerate(r) if ch != '.'}, x, y, s, d)
    return bands(sky(0, HORIZON, SKY[night]), W, corner), trim(c), m
