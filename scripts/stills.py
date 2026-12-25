"""Five stills of the bay under the cover, each from another place and at a later hour.

By day they run from early afternoon to sunset, by night from the evening to moonset. Each
has a subject taken from the project it stands over. Two things never change: the horizon lies
as far down as it does on the cover, and the red light at the harbour mouth is somewhere in
every picture, near or far, and is the only red in it.
"""
import math

from pixel import Art, Rng, circle, colour, stroke
from scenery import cloud, crown, disc, dots, glitter, heap, noise, ridge, shade, stars, swell, wash

W, H, HORIZON = 414, 160, 100
SMALL_W, SMALL_H, SMALL_HORIZON = 138, 96, 60              # painted a little wider than they are shown

RED = (('#f8566f', '#e0254b', '#bd1a42', '#8b1239'), ('#c42a52', '#9c2049', '#741840', '#4d1036'))
LAMP = (('#fff5e2', '#ffdccd', '#d9b0c8'), ('#fff0ec', '#ff9fb0', '#ff6f8c'))
GLOW = ('#8d3566', '#d8446a')
FLASH = [(0, 4.9), (1, .3), (0, .5), (1, .3)]                 # twice every six seconds; all the lights on the page keep this time
QUAY = (('#fff6ec', '#a9aede', '#8d9ad6'), ('#7b83c4', '#23285e', '#1a1f50'))


def halo(c, cx, cy, r, ink, much):
    """A glow around a lamp: dots of its colour, thinner with distance, as pixels to lay over `c`."""
    return {(x, y): ink for x, y in circle(cx, cy, r) if (x, y) in c and dots(x, y, much * (1 - math.hypot(x - cx, y - cy) / r))}


def beacon(c, x, y, tall, night, wide=2):
    """The red light seen from afar, standing on row y: a tower with a pixel of glass under its cap.
    Returns what moves: its flash, after dark."""
    top = x + (wide - 1) // 2, y - tall + 1
    tower = {(x + i, y - j): RED[night][1 + (i == wide - 1)] for i in range(wide) for j in range(1, tall)}
    tower.update({top: ('#edc0cb', LAMP[1][1])[night], (top[0], top[1] - 1): RED[night][1]})
    c.update(tower)
    if not night:
        return []
    air = {p for p in c if p not in tower}
    flash = {**halo(air, *top, 9, GLOW[1], .9), top: '#ffffff'}
    c.update(halo(air, *top, 5, GLOW[0], .9))
    for d, half in ((4, 1), (6, 2), (9, 1), (12, 1), (16, 0)):   # and its reflection, broken by the swell
        dash = {(x + i + d % 3 - 1, y + d): GLOW[1] for i in range(-half, half + 1)}
        flash.update(dash)
        if d < 9:
            c.update(dash)
    return [(flash, FLASH)]


def water_light(c, y0, y1, cx, inks, seed, *shape):
    """Lay the path of the sun or moon on the water. Returns what moves: a second pattern taking turns with it."""
    one, two = (glitter(c, y0, y1, cx, inks, s, *shape) for s in (seed, seed + 5))
    calm = {p: c[p] for p in one if p not in two}
    c.update(one)
    return [({**calm, **two}, [(0, 1.3), (1, 1.3)])]


def behind(moves, before, c):
    """What moves, without the parts that something painted since `before` now covers."""
    return [({p: v for p, v in px.items() if c.get(p) == before.get(p)}, cues) for px, cues in moves]


def quay(c, x0, x1, y, night):
    """The breakwater it stands on."""
    for x in range(x0, x1):
        for j in range(3):
            c[x, y + j] = QUAY[night][j]


# ── early afternoon, evening: a dog and a cat on the sea wall ────────────────
WALL_SKY = ([(0, '#5f8ee6'), (.14, '#769eec'), (.28, '#91b3f1'), (.42, '#adc7f5'), (.56, '#c8d9f6'), (.67, '#dfe5f4'), (.77, '#f1eaed'), (.87, '#fceee0'), (1, '#ffeac9')],
            [(0, '#0c1034'), (.15, '#121744'), (.28, '#1b1e55'), (.45, '#292864'), (.59, '#3b3275'), (.72, '#533e85'), (.83, '#724f93'), (.93, '#935f9a'), (1, '#b0749b')])
WALL_SEA = (['#f4eaea', '#dfddf0', '#c9d2f2', '#b8c8f2', '#a5bdf0', '#99b3ee', '#8baaeb', '#82a1e9', '#7898e6', '#6f8fe2'],      # every other tone is for the strokes alone,
            ['#8a6199', '#735592', '#5d4a8b', '#514585', '#44407f', '#3d3b79', '#363772', '#31336c', '#2c2f66', '#282b60'])      # half a step from the water they lie on
WALL_CLOUD = (['#a29cda', '#b7aee3', '#cfc3eb', '#e6d6ec', '#f7e8e6', '#fef2e0', '#fffaec'],
              ['#5a4898', '#6a54a0', '#7a60aa', '#8868b1', '#9775b8', '#a583bd', '#b190c7', '#bd9fd1'])
# heads set by hand down the right side of the great cloud, which would otherwise fall away in one slope like a mountain's
WALL_HEADS = (312, 38, 8), (320, 55, 13), (329, 68, 9), (334, 82, 11), (345, 90, 8), (356, 97, 6), (366, 99, 4)
WALL_BANK = (12, 95, 9), (2, 96, 8), (26, 97, 7), (20, 94, 5), (36, 98, 6), (46, 98, 5), (7, 98, 5), (31, 98, 4), (54, 99, 4), (41, 99, 3.5), (61, 99, 3)
WALL_HILLS = (8, .02, 4, ('#c3cdf3', '#54408a')), (5, .022, 6, ('#afbcee', '#443679'))
WALL_STONE = ('#fffbf0', '#d3cdee', '#b5b3e1', '#a3a1d4'), ('#a7a2e2', '#4a4b97', '#383a7d', '#2c2e6b')                          # the wall's top, lip, face and joints
WALL_PAVING = ((('#fbf3e9', '#ffdfe2', '#fdb4c6', '#f78fb0', '#a99bd0'), ('#cfc8ea', '#e0c4e2', '#e9a9cc', '#d886b4', '#9385c6')),    # in the light and in the shade: stone,
               (('#5b5a9f', '#77659f', '#d9a3c8', '#b47eb1', '#37377a'), ('#40417f', '#544985', '#a877b0', '#8a609f', '#292a63')))    # a drift of petals, one petal's two pixels, a paw print
WALL_BLOOM = ((['#cf86b4', '#ee9fc0', '#ffc6d6', '#ffdfe4', '#fff1ef'], ['#5d3f82', '#8a5c9d', '#b880b3', '#d3a0c5', '#e6b2cd']),     # the near trees, and the far
              (['#dcb4cf', '#eebfd3', '#f8d5de', '#fbe4e8', '#fbeeee'], ['#56417f', '#735292', '#9470a8', '#b28cb9', '#c8a0c6']))     # with the air of the bay before them
WALL_BARK = ('#8a647a', '#634458', '#a58ba4'), ('#5c4a84', '#2a1f4a', '#403365')                                                 # its lit side, its dark side, far off
FUR = {'1': ('#d6cde6', '#b3a6e2'), '2': ('#6c679f', '#5a53a0'), '3': ('#3b3870', '#201e50'), '4': ('#282654', '#15133a'),       # the cat, from its lit rim to its shadow side
       'w': ('#fffaf0', '#f4e2ea'), 'a': ('#fff0d2', '#ecd0de'), 'b': ('#f0c08a', '#5e4a80'), 'c': ('#d79a63', '#46376c'),       # the dog, likewise
       'd': ('#ad6f50', '#33275c'), 'e': ('#7c4b49', '#231b48'), '5': ('#1f1d49', '#0f0e2c'), 's': ('#cfc8ea', '#6765b0')}       # and the shade they throw on the wall
DOG = '''
...............abbb..............
.............aabbbbbc............
............aabbbbbbbc...........
............abbbbddbbcc..........
..........aabbbbddddbbc..........
........5bbbbbbbddddebc..........
........5bbbbbbddddddecc.........
........bbbbbbbddddddecc.........
.........cccbbbddddddecc.........
............cbbdddddeecc.........
.............cbbddddeccd.........
.............abbbddeeccd.........
............aabbbbbbcccd.........
...........aabbbbbbbcccdd........
..........aabbbbbbbbcccdd........
..........abbbbbbbbbcccdd........
..........abbbbbbbbbcccdd........
..........abbbbbbbbccccdd........
..........abbbbbbbbccccdd........
.w........abbbbbbbbccccdd........
wa.......aabbbbbbbbcccccdd.......
ab......aabbbbbbbbbccdccddd......
abb....aabbbbcbbbbbccdcddddssssss
.bbc...abbbbbbcbbbcccedcdddssssss
.cbbbbbabbbbbbcbbbcccedcdddssssss
..ccbbbbbbbbbbcbbbcccedcdddssssss
....cccbbbbbbbcbbbcccedcddd......
........cbbbbcbbbbcccedddd.......
'''
CAT = '''
...1.......1.................
..133.....133................
..1334...1334................
..13334.13334................
..12333333334................
.1233333333344...............
.1233333333344...............
.1233333333444...............
.1333333334444...............
..13333334444................
...133333444.................
...12333344..................
..1233333344.................
..1233333344.................
.12333333344.................
.123333333444................
.123333333344................
.123333333344................
123333333334444..............
123333222333444..............
12333233333344444ssssssss....
12332333333344444sssssssssss.
12332333333444444ssssssssss..
13332333333444444sssssss.....
.1333333334444444............
..13333334444444.............
........34...................
........334..................
.........34..................
.........34..................
.........34..................
.........34..................
........334..................
....333334...................
....3334.....................
'''
# The shade of the two that falls past the foot of the wall: the cat's, with its ears, and the dog's, nearer to us.
PETS_SHADE = '''
............................................####....############....
........................................############################
.....................................############################...
..................................##################################
..............................#################....############.....
...........................############.............................
....................................................................
....................#########........###########....................
.................##################################.................
.............########################################...............
..........###########################################...............
......#############################################.................
...######################.........############......................
#############........................######.........................
'''
PAWS = '.#.#.. #...#. .###.. .####.', '#.#.# .###. .###.'      # near by, farther off
TRAIL = (324, 156), (312, 152), (302, 152), (290, 149), (281, 150), (270, 146), (261, 147), (251, 143), (243, 144), (233, 142)


def traced(drawing, x, y):
    """Where the marks of a drawing made of characters fall when its corner is at (x, y)."""
    return {(x + i, y + j): ch for j, row in enumerate(drawing.split()) for i, ch in enumerate(row) if ch != '.'}


def cleaned(spots):
    """A generated shape gone over as one would by hand: no run and no gap only one pixel wide, and no
    pixel unlike all its neighbours."""
    spots = {(x, y): v for (x, y), v in spots.items() if (x - 1, y) in spots or (x + 1, y) in spots}
    spots.update({(x + 1, y): v for (x, y), v in spots.items() if (x + 1, y) not in spots and (x + 2, y) in spots})
    for x, y in sorted(spots):
        near = [spots[p] for p in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)) if p in spots]
        if spots[x, y] not in near:
            spots[x, y] = max(near, key=near.count)
    return spots


def sea_wall(night):
    c, great, bank, light = {}, {}, {}, (-.66, -.50, .56)      # from the left and a little from behind us, the sun's and the moon's
    wash(c, W, 0, HORIZON, WALL_SKY[night])
    if night:
        stars(c, W, 66, 80, Rng(8782), ['#3a3b7c', '#5a59a0', '#8e8bc8', '#e9e4ff'])
    puffs = sorted([*heap(288, HORIZON + 6, 190, 92, Rng(7), 170, 3), *WALL_HEADS], key=lambda p: p[1] - p[2] * .2)      # the lower, the nearer
    cloud(great, W, HORIZON, puffs, WALL_CLOUD[night], 7, light, whole=(294, 50, 76, 56, .26))
    cloud(bank, W, HORIZON, WALL_BANK, WALL_CLOUD[night][-3:], 9, light)
    c.update(cleaned(great))
    c.update(cleaned(bank))
    for tall, scale, seed, tones in WALL_HILLS:
        ridge(c, W, HORIZON + 1, tall, scale, seed, tones[night])
    swell(c, W, HORIZON, H, WALL_SEA[night], 3, (0, 2, 2, 5, 5, 11, 11, 20, 20))
    quay(c, 0, 92, HORIZON + 3, night)
    moves = beacon(c, 88, HORIZON + 3, 11, night, 3)
    sea = dict(c)
    promenade(c, night)
    cherry_row(c, night)
    c.update({p: FUR[ch][night] for p, ch in [*traced(DOG, 131, 92).items(), *traced(CAT, 162, 92).items()]})
    return c, behind(moves, sea, c)


def on_paving(X, D):
    """Where a spot of the paving is seen, X to the right of the wall's far end and D away. The eye is 9 above it."""
    return 338 + 240 * X / D, HORIZON + 2160 / D


def shaded_paving():
    """The pixels of the paving that lie in the shade. The light carries the shadow of a thing .95 of its
    height to the right and .6 away from us."""
    def spot(x, y, r):                                         # a circle on the paving, flatter towards the horizon
        return {(i, math.floor(y + (j - y) * (y - HORIZON) / 240)) for i, j in circle(x, y, r)}

    def edge(x):                                               # of the shade of a tree at our side, out of the picture
        return 134 + 24 * (max(0, W - x) / 150) ** 1.25
    shady, light, rng = set(traced(PETS_SHADE, 169, 136)), set(), Rng(2)
    for D in range(104, 300, 40):                              # the row of cherries: a stem, a head
        shady |= {tuple(map(int, on_paving(22 + .95 * up / 4, D + .6 * up / 4))) for up in range(48)}
        shady |= spot(*on_paving(38.7, D + 10.6), 2640 / D)
    shady |= {(x, y) for x in range(256, W) for y in range(math.ceil(edge(x) + 5), H)}
    for _ in range(30):                                        # the lobes of its crown, and the light that falls through
        x, r = rng.uniform(258, 420), rng.uniform(5, 16)
        shady |= spot(x, edge(x) + rng.uniform(1, 6), r)
        x, r = rng.uniform(262, 416), rng.uniform(1.5, 4.5)
        light |= spot(x, edge(x) + 1 + 17 * rng.uniform() ** 1.7, r)
    return cleaned(dict.fromkeys(shady - light))


def petals_lie(X, D):
    """How thick the petals lie on the paving under the trees, and in the drift that the wind has drawn across the trail."""
    return math.exp(-((X - 19) / 13) ** 2), math.exp(-((D - 54 - X * .9) / 7) ** 2)


def promenade(c, night):
    """The wall running out to the horizon, and the paving with what has fallen on it. Every edge of the
    wall drops one row in a fixed number of columns, so that its steps stay even."""
    (top, lip, face, joint), (bright, dim) = WALL_STONE[night], WALL_PAVING[night]
    shady, paved, drifts = shaded_paving(), {}, {}
    for y in range(HORIZON + 1, H):
        for x in range(W):
            run = (338 - x - .5) / (y + .5 - HORIZON)
            if 4 < run <= 13:
                c[x, y] = top if run > 10 else lip if run > 9 else face
            elif run <= 4:
                tones = paved[x, y] = dim if run > 3.4 or (x, y) in shady else bright
                c[x, y] = tones[0]
                X, D = -run * 9, 2160 / (y + .5 - HORIZON)
                under, blown = petals_lie(X, D)
                if (tones is bright and noise(X * .5, D * .28, 6) < .62 * under * min(1, (D - 36) / 20)) or noise(X * .55, D * .6, 3) < .5 * blown:
                    drifts[x, y] = tones[1]
    c.update(cleaned(drifts))
    for k in range(40):                                        # a joint between slabs; the two sit on the second one
        x = round(338 - 8640 / (27 + 14 * k))
        c.update({(x, y): joint for y in range(HORIZON, H) if c.get((x, y)) == face})
    for k, at in enumerate(TRAIL):
        paw = traced(PAWS[k > 6], *at)
        c.update(dict.fromkeys(paw, (dim if any(p in shady for p in paw) else bright)[4]))
    rng, single = Rng(21), set()
    for _ in range(520):                                       # and single petals, none touching another
        X, D = rng.uniform(-34, 44), 37 + 150 * rng.uniform() ** 1.6
        x, y = map(int, on_paving(X, D))
        under, blown = petals_lie(X, D)
        free = single.isdisjoint((x + i, y + j) for i in range(-2, 3) for j in (-1, 0, 1))
        if (x, y) in paved and free and rng.uniform() < .08 + under + .6 * blown:
            single.add((x, y))
            c[x, y] = paved[x, y][2]
            if D < 90 and (x + 1, y) in paved:
                c[x + 1, y] = paved[x + 1, y][3]


def cherry_row(c, night):
    """The cherry trees along the paving, the farthest first."""
    lit, dark, far = WALL_BARK[night]
    for k in range(7, -1, -1):
        D = 64 + 40 * k
        (x, foot), s = on_paving(22, D), 240 / D
        r, middle, knee = 10.8 * s, HORIZON - 8.6 * s, (x + 1.1 * s, HORIZON + 3.4 * s)
        wood, head, wide = {}, {}, max(1, round(r * .14))
        for limb in ([(x, foot), knee], [knee, (x - 2.4 * s, middle)], [knee, (x + 4.5 * s, middle)]) if k < 3 else ([(x, foot), (x, middle)],):
            for px, py in stroke(limb, False):
                wood.update({(px + i, py): far if k > 2 else dark if i else lit for i in range(wide)})
        if k < 3:                                              # the near ones spread a little at the foot
            low = max(py for _, py in wood)
            across = [px for px, py in wood if py == low]
            wood[min(across) - 1, low], wood[max(across) + 1, low] = lit, dark
        c.update((p, v) for p, v in wood.items() if p[0] < W and p[1] < H)
        rng = Rng(60 + k)
        lumps = [(rng.uniform(-.74, .74), rng.uniform(-.7, .7), rng.uniform(.15, .27)) for _ in range(max(9, round(r * 2.2)))]
        crown(head, W, H, x, middle, r, [m for m in lumps if math.hypot(m[0], m[1]) < .79], WALL_BLOOM[k > 2][night], 60 + k, (-.44, -.60), .44, .42, .9, .7)
        c.update(cleaned(head))


# ── late afternoon, midnight: wires over the shopping street ─────────────────
WIRE_SKY = ([(0, '#7596ee'), (.14, '#8ba6f2'), (.31, '#a6b7f6'), (.45, '#c0c6f6'), (.59, '#d8cff2'), (.73, '#ecd5ea'), (.87, '#fadbe2'), (.94, '#ffe6e2'), (1, '#fff2e6')],
            [(0, '#141a4e'), (.14, '#1a225c'), (.31, '#232d6b'), (.45, '#303c7b'), (.59, '#414e8c'), (.73, '#56629d'), (.87, '#707aae'), (.94, '#8d93bf'), (1, '#aca9cc')])
WIRE_SEA = (['#fbe3e2', '#e2cbe8', '#c3bdee', '#a5b0ec', '#8ea2e6', '#7d93de'], ['#8287b8', '#5a659f', '#424e8c', '#313c7a', '#262f6b', '#1d255d'])
WIRE_CLOUD = (['#c9b2e0', '#dcbfe2', '#eccde4', '#f8dbe6', '#ffe8ea', '#fff6f0'], ['#3a4683', '#495592', '#5b66a1', '#7079b0', '#8f95c3', '#bab9d8'])
STREET = {                                                     # what it is painted with, by day and by night, when nothing outshines the moon
    # the poles and their wires: ink, the side towards the light, its edge, the edge of a wire growing thin, all of it far off
    'wire': (('#2f3270', '#4b4f99', '#b7a6d8', '#9a92c8', '#5458a0'), ('#0b0f33', '#323b7c', '#8792cf', '#6974b3', '#0d1238')),
    # roofs: ridge, tile, joint, eave; `west` is the end of the last one, which looks into the sun
    'rose': (('#f6d3d2', '#b98aac', '#a2769d', '#6f4f86'), ('#b6a3cf', '#4a3c74', '#3b2f63', '#231c49')),
    'blue': (('#c3c3ec', '#6f78bb', '#5f68ad', '#454b92'), ('#8f9ad6', '#1f2862', '#182053', '#10153f')),
    'plum': (('#f3d3d6', '#9480ae', '#826ea1', '#5c4b83'), ('#a99ace', '#373569', '#2c2b5c', '#191a44')),
    'west': (('#f6d8d6', '#e6bccb', '#d2a5bf'), ('#312f62', '#29285a', '#21214f')),
    'moonlit': (('#a2769d', '#6f4f86'), ('#5b5e9e', '#4a4d8f')),  # the far side of the first one, which looks at the moon: tile, joint
    # the walls of the four: face, a shade down, under the eaves; `end` is a side wall in the last sun and out of it
    'wall1': (('#b9abd6', '#ab9dcd', '#8f85c2'), ('#3c3f80', '#353877', '#272a62')),
    'wall2': (('#b3aedd', '#a5a0d2', '#8580c0'), ('#464f92', '#3e4788', '#2c346f')),
    'wall3': (('#a29cd1', '#968fc8', '#7c76b6'), ('#30376f', '#2a3168', '#1f2554')),
    'wall4': (('#bcb2dc', '#aea4d3', '#8e86c4'), ('#3b4182', '#343a79', '#262c64')),
    'end': (('#ffe6dc', '#c9b1d4'), ('#262c66', '#20265b')),
    # the first wall in the light of its lamp: each of its tones close by and farther off
    'lit': ((('#fff0d2', '#f0d3d6'), ('#fbe6cb', '#e6c7d2'), ('#eccdc6', '#cdb0cc')), (('#c4957c', '#73598a'), ('#b58873', '#6a5284'), ('#95716f', '#544579'))),
    'coping': ('#dcd3ee', '#6a75b4'), 'frame': ('#756bb0', '#262b63'), 'dark': ('#4b468a', '#15183f'), 'cloth': ('#6a70b8', '#4a4584'),
    'white': ('#fffaf0', '#fff0cc'), 'light': ('#ffeabc', '#ffe9a8'), 'amber': ('#ffd394', '#ffcd6e'), 'dim': ('#f0c0a4', '#c08a62'), 'rust': ('#eba883', '#e39a62'),
    'cool': (('#f8feff', '#d3efff', '#a8d4fa', '#a2cbf8', '#88aeea', '#6c8cd6'), ('#dcf3ff', '#aee0fd', '#72b4ee', '#4b82cc', '#35599f', '#294786')),
    'card': (('#f7d9c2', '#dcaea0', '#c9999b', '#b58b9c', '#957aa3', '#f9e4d0'), ('#ffcf96', '#d09070', '#a9726e', '#84596f', '#5f466f', '#ffdfae')),
    'goods': (dict(w='#fffaf0', y='#f7c690', o='#e29a80', r='#cf9a98', m='#a57f9f', b='#8189c6', v='#aab4e6'),
              dict(w='#fff0cc', y='#f3b766', o='#cd7f52', r='#b57c68', m='#865b74', b='#5b65a6', v='#8c98d2')),
    # the road, its kerb, the ground behind it; warm and cool light on it, near and far; the rail by the water
    'road': (('#a9a0d3', '#d3c9e8', '#8f86c3'), ('#20265c', '#333b7a', '#151a48')),
    'warm': (('#e6c6ca', '#c6b0d2'), ('#80607a', '#443a6c')), 'chill': (('#bccdf0', '#b0b3e0'), ('#4673b2', '#2c4383')),
    'rail': (('#fdf4f6', '#cfc4e6'), ('#9aa3da', '#525c9c')),
    'bloom': (('#c37db0', '#f0a2c0', '#ffd0d8', '#fff0ee'), ('#463d70', '#64538a', '#8a71a5', '#b194bd')),
}
# typed drawings: what stands on the three shelves of the last shop, in three bays, and a cloud for the screen in the second
GOODS = '''
..m...m...m...m. ..wwww......... .b..b..b..b..b..
.yoo.yoo.yoo.yoo ..rrrr..wwwww.. .vb.vb.vb.vb.vb.
.yoo.yoo.yoo.yoo .wwwwww.rrrrr.. .vb.vb.vb.vb.vb.
.yoo.yoo.yoo.yoo .rrrrrr.rrrrr.. .vb.vb.vb.vb.vb.

................ ..m...m...m...b .www.www.....b..
.wwwwww.www.www. .yoo.yoo.yoo.mb .mmm.mmm.www.bm.
.rrrrrr.ooo.ooo. .yoo.yoo.yoo.mb .www.www.mmm.bmb
.rrrrrr.ooo.ooo. .yoo.yoo.yoo.mb .mmm.mmm.mmm.bmb

.b..b..b........ ............... ..m...m...m.....
.vb.vb.vb.wwwww. .wwwwww.wwwwww. .yoo.yoo.yoo.www
.vb.vb.vb.rrrrr. .mmmmmm.mmmmmm. .yoo.yoo.yoo.rrr
.vb.vb.vb.rrrrr. .mmmmmm.mmmmmm. .yoo.yoo.yoo.rrr
'''
SCREEN = '''
.....................aaa........
..................aaaaaaa.......
....aa.........aaaaaaaaaaa......
..aaaaaa....aaaaaaaaaaaaaaaa....
aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa
'''
# the strokes of the moon's light on the water: rows down from the horizon, columns from the moon, length
MOONPATH = ((0, -3, 5), (1, -2, 6), (2, -4, 5), (3, 0, 4), (4, -3, 7), (6, -5, 8), (6, 6, 2), (7, 1, 3), (8, -4, 6), (10, -2, 8), (11, -6, 5), (13, -4, 9), (14, 3, 4), (14, -9, 3),
            (16, -5, 6), (17, 0, 6), (19, -6, 9), (20, 7, 3), (22, -2, 8), (24, -7, 6), (27, -1, 8), (28, -10, 4), (31, -5, 7), (35, 0, 6), (38, -6, 5))


def oblong(c, x, y, w, h, ink):
    c.update(((x + i, y + j), ink) for i in range(w) for j in range(h))


def typed(c, x, y, rows, inks):
    """A drawing typed as rows of characters; those without an ink stay clear."""
    c.update(((x + i, y + j), inks[ch]) for j, row in enumerate(rows.split('\n')) for i, ch in enumerate(row) if ch in inks)


def tiled(c, eave, ridge, tones, lit):
    """A roof that slopes towards us, from its eave up to its ridge, both (x0, x1, y); `lit` is the end in the light, 0 or 1."""
    (a0, a1, low), (b0, b1, top), (pale, tile, joint, edge) = eave, ridge, tones
    for y in range(top, low + 1):
        up = (low - y) / (low - top)
        ends = round(a0 + (b0 - a0) * up), round(a1 + (b1 - a1) * up)
        for x in range(ends[0], ends[1] + 1):
            course = (low - y) % 3 == 0 and (x + (low - y) // 3 * 5) % 11 > 0
            c[x, y] = pale if y == top or x == ends[lit] else edge if y == low else joint if course else tile


def end_wall(c, x0, x1, top, sun, inks):
    """The side of a house, seen in the gap before it. The last sun comes down it to row `sun`, less far to the right."""
    for x in range(x0, x1):
        for y in range(top, 154 - (x1 - x) // 3):
            c[x, y] = inks[y > sun - (x - x0) // 2]


def doorlight(c, x0, x1, inks, road):
    """Light from an opening between x0 and x1, lying on the road in front of it."""
    for y in range(155, H):
        for x in range(x0 - 12, x1 + 13):
            aside = max(0, x0 - x - (y - 155), x - x1 - (y - 155))
            c[x, y] = shade((*inks, road), .8 * (aside / 9 + max(0, y - 156) / 5), x, y)


def shop_lamp(c, s, night):
    """Discoverly, to be found: a lamp burning over the door."""
    (wall, lap, under), (pale, tile, joint, edge) = s['wall1'], s['rose']
    m, top = 34, 107                                           # the peak of the roof, which falls one row in two columns
    for i in range(-1, 25):                                    # its far side: the ridge and the courses run back to the right
        for x in range(m + (2 * i if i > 0 else -6 * i), m + min(20 + 2 * i, 97 - 2 * i, 57)):
            c[x, top + i] = s['moonlit'][int(.8 * i + (x - m) / 10 + 8) % 4 == 0]
    for x in range(81, 85):                                    # the side wall, in the shade
        oblong(c, x, 132, 1, 102 - x, under)
    for x in range(-34, 47):
        y = top + abs(x) // 2
        for j in range(y + 4, 154):
            c[m + x, j] = under if j < y + 6 else lap if j % 3 == 0 else wall
    oblong(c, 0, 130, 81, 1, pale)                             # a pent roof across the front
    oblong(c, 0, 131, 82, 2, tile)
    for x in range(2, 82, 4):
        oblong(c, x, 131, 1, 2, joint)
    oblong(c, 0, 133, 83, 1, edge)
    oblong(c, 0, 134, 81, 3, under)
    lamp, reach, lit = (50, 125), (11.5, 15)[night], dict(zip((wall, lap, under), s['lit']))
    for p in circle(*lamp, reach):
        off = math.dist(p, lamp)
        if c.get(p) in lit and p[1] < 130 and dots(*p, 2.4 * (1 - off / reach)):
            c[p] = lit[c[p]][off > 5.7]
    typed(c, 47, 120, '...d...\n..ddd..\n..www..\n.wwwww.\n.wwwww.\n.wwwww.\n..lll..', {'d': s['dark'], 'w': s['white'], 'l': s['light']})
    for x in range(-34, 49):                                   # the front edge of the roof
        y = top + abs(x) // 2
        for j, ink in enumerate((pale if (x < 1) != night else tile, tile, tile, edge)):
            if y + j < 134:
                c[m + x, y + j] = ink
    oblong(c, 5, 138, 25, 11, s['frame'])                      # a latticed window
    for x in range(6, 29, 3):
        oblong(c, x, 139, 2, 9, s['dim'])
    oblong(c, 38, 137, 25, 17, s['frame'])                     # sliding doors behind a short curtain
    oblong(c, 39, 137, 23, 16, s['light'])
    oblong(c, 39, 148, 23, 1, s['amber'])
    oblong(c, 50, 137, 1, 16, s['frame'])
    for x in (39, 45, 51, 57):
        oblong(c, x, 137, 5, 6, s['cloth'])
    doorlight(c, 39, 61, s['warm'], s['road'][0])


def shop_screen(c, s, night):
    """MaxProof, video: the cool glow of a screen in the window."""
    (wall, lap, under), (white, pale, light, glow, dim, deep) = s['wall2'], s['cool']
    for j in range(4):                                         # a flat roof, seen from a little above
        oblong(c, 101 - j, 118 + j, 68 + j * 2, 1, s['coping'])
    oblong(c, 97, 122, 75, 32, wall)
    oblong(c, 97, 122, 75, 1, under)
    if not night:                                              # the last sun, on its corner
        oblong(c, 97, 123, 1, 18, s['end'][0])
    oblong(c, 147, 111, 12, 8, lap)
    oblong(c, 147, 111, 12, 2, s['coping'])
    oblong(c, 100, 130, 70, 1, s['coping'])                    # a thin canopy
    oblong(c, 100, 131, 70, 1, under)
    oblong(c, 101, 132, 68, 1, lap)
    for x in range(103, 151):                                  # the window: the nearer the screen, the lighter
        for y in range(133, 150):
            off = math.hypot(max(0, 110 - x, x - 143), 1.5 * max(0, 136 - y))
            c[x, y] = glow if off < 4.5 else dim if off < 9 else deep
    oblong(c, 102, 150, 50, 1, s['coping'])                    # its ledge
    oblong(c, 102, 151, 50, 1, under)
    oblong(c, 110, 136, 34, 14, s['dark'])                     # the screen, and on it the bay at noon
    oblong(c, 111, 137, 32, 6, pale)
    oblong(c, 111, 143, 32, 6, light)
    typed(c, 111, 138, SCREEN.strip(), {'a': white})
    oblong(c, 155, 135, 12, 19, dim)                           # the door
    oblong(c, 156, 136, 10, 17, glow)
    oblong(c, 156, 136, 10, 7, light)
    oblong(c, 164, 144, 1, 4, dim)
    doorlight(c, 105, 164, s['chill'], s['road'][0])


def shop_parcels(c, s, night):
    """ShipLedger, shipping: parcels stacked by the door."""
    wall, lap, under = s['wall3']
    end_wall(c, 168, 179, 118, 140, s['end'])
    oblong(c, 179, 130, 71, 24, wall)
    oblong(c, 179, 133, 71, 3, under)
    tiled(c, (176, 253, 132), (173, 245, 116), s['blue'], night)
    oblong(c, 186, 136, 28, 3, lap)                            # the shutter, rolled up
    oblong(c, 186, 137, 28, 1, under)
    oblong(c, 186, 139, 28, 13, s['light'])                    # behind the door a rack, and more to send
    oblong(c, 186, 152, 28, 2, s['amber'])
    oblong(c, 188, 145, 24, 1, s['rust'])
    for x, y, w, h in ((190, 141, 6, 4), (197, 142, 5, 3), (204, 140, 6, 5), (189, 147, 8, 5), (199, 148, 5, 4), (205, 146, 5, 6)):
        oblong(c, x, y, w, h, s['amber'])
    light, near, mid, far, shady, tape = s['card']             # duller the farther they stand from the door
    for x, y, w, h, face in ((217, 145, 12, 9, near), (230, 147, 9, 7, mid), (240, 146, 8, 8, far), (218, 139, 9, 6, near), (229, 141, 9, 6, mid), (220, 135, 6, 4, near)):
        oblong(c, x, y, w, h, face)
        oblong(c, x, y, w, 1, light)
        oblong(c, x + w - 2, y + 1, 2, h - 1, shady)
        oblong(c, x + w // 2 - 1, y, 2, 3, tape)
    doorlight(c, 188, 212, s['warm'], s['road'][0])


def shop_shelves(c, s, night):
    """StockSteer, stock: shelves full of goods behind the glass."""
    wall, lap, under = s['wall4']
    board = s['goods']['m']
    end_wall(c, 243, 259, 126, 145, s['end'])
    for y in range(17):                                        # the end of the roof, falling away to the left
        for x in range(max(240, 264 - y * 5 // 2), 265 - y * 3 // 5):
            c[x, 114 + y] = s['west'][0 if y == 0 else 2 if y % 4 == 3 else 1]
    oblong(c, 259, 130, 75, 24, wall)
    oblong(c, 259, 132, 75, 3, under)
    oblong(c, 259, 152, 75, 2, lap)
    tiled(c, (255, 337, 131), (265, 321, 114), s['plum'], night)
    for y, shelf in zip((135, 140, 145), GOODS.strip().split('\n\n')):
        oblong(c, 264, y, 49, 1, s['light'])
        oblong(c, 264, y + 1, 49, 3, s['amber'])
        typed(c, 264, y, shelf, s['goods'])
        oblong(c, 264, y + 4, 49, 1, board)
    oblong(c, 280, 135, 1, 15, board)
    oblong(c, 296, 135, 1, 15, board)
    oblong(c, 318, 136, 11, 10, s['light'])                    # the door
    oblong(c, 318, 146, 11, 8, s['amber'])
    oblong(c, 326, 143, 1, 4, s['frame'])
    doorlight(c, 266, 328, s['warm'], s['road'][0])


def wires(night):
    c, s = {}, {name: inks[night] for name, inks in STREET.items()}
    wash(c, W, 0, HORIZON, WIRE_SKY[night])
    moon = 354                                                 # clear of the roofs, over open water
    if night:
        stars(c, W, 60, 70, Rng(48343), ['#3f4b8a', '#5f6aa6', '#9aa0cf', '#f3edff'])  # none on a wire or in the moon's halo
        disc(c, moon, 34, 9.4, ('#fff3d6', '#f6dcb8'), '#cfd0f0', .3)
    else:                                                      # a day moon, its lit side to the sun
        c.update((p, '#f4f1fc') for p in circle(moon, 34, 7.4) if math.dist(p, (moon + 3.6, 32)) > 7.4)
    lit = ((-.8, -.35, .48), (.1, -.86, .5))[night]
    lobes = [(-.75, .16, .2), (-.45, .36, .15), (-.18, .66, .14), (.04, .9, .13), (.2, 1, .12), (.4, .6, .13), (.66, .26, .16)]
    cloud(c, W, HORIZON, heap(150, HORIZON + 5, 250, 34, Rng(3), 90, 2.4), WIRE_CLOUD[night], 3, light=lit)
    cloud(c, W, HORIZON, heap(350, HORIZON + 5, 190, 46, Rng(12), 130, 1.6, lobes), WIRE_CLOUD[night], 5, light=lit)
    ridge(c, W, HORIZON + 1, 12, .018, 14, ('#c7bbe8', '#3d4a88')[night])
    swell(c, W, HORIZON, H, WIRE_SEA[night], 6)
    quay(c, 383, W, HORIZON + 6, night)
    moves = beacon(c, 384, HORIZON + 6, 8, night)
    if night:
        for d, dx, long in MOONPATH:                           # duller towards us and out to the sides
            oblong(c, moon + dx, HORIZON + d, long, 1, ('#d3cddc', '#8f97c6', '#5a659f')[(d > 17 or abs(2 * dx + long) > 8) + (d > 27)])
    sea = dict(c)

    # The poles stand in line along a lane that runs down to the bay, 17.3 m to our left: how far off each is, and its head
    # above the eye, in metres. On every one hang four wires, one for each shop: aside, below the head, and how far each
    # sags in the four spans, so that they keep clear of one another.
    ink, side, gleam, thin, far = s['wire']
    line = (-4, 7.4), (12, 5.35), (29, 1.9), (46, -.4), (63, -6.4)
    four = (1.1, .12, (.5, .45, .1, .1)), (-1.1, .12, (.5, .35, .1, .1)), (.95, 1.62, (.6, .35, .05, .2)), (-.95, 1.62, (.6, .8, .35, .3))

    def at(aside, away, up):
        """Where a point of the scene, given in metres, lies in the picture; the lane meets the horizon at column 376.3."""
        return 376.3 + 200 * aside / away, HORIZON - 200 * up / away

    def span(k):
        """The wires from pole k to the next: two rows deep close by, the upper one in the light, then one, then paler."""
        (near, head), (off, foot) = line[k:k + 2]
        for aside, below, sag in four:
            pts = []
            for i in range(121):
                u = i / 120
                if near + (off - near) * u > 1.2:              # the first pole stands behind us
                    pts.append(at(aside - 17.3, near + (off - near) * u, head + (foot - head) * u - below - 4 * sag[k] * u * (1 - u)))
            for x, y in stroke(pts, False):
                away = 200 * (aside - 17.3) / (x - 376.3)
                if (x, y - 1) in c and away < 21:
                    c[x, y - 1] = (side, gleam)[night] if away < 16 else thin
                if (x, y) in c:                                # by night they turn pale where the water behind them is as dark as they are
                    c[x, y] = ink if k < 2 else gleam if night and y > 106 else far

    def pole(k):
        away, head = line[k]
        (x, y), metre = map(round, at(-17.3, away, head)), 200 / away
        wide, tone = max(1, round(.34 * metre)), ink if k < 3 else far
        oblong(c, x - wide // 2, y, wide, H - y, tone)
        if k == 1:
            for i, edge in enumerate((gleam, side)):
                oblong(c, x + (i - 3, 2 - i)[night], y, 1, H - y, edge)
        for below, half in (.3, 1.18), (1.8, 1.03):            # the crossarms
            arm, left, long = round(at(0, away, head - below)[1]), round(x - half * metre), 2 * round(half * metre) + 1
            oblong(c, left, arm, long, max(1, round(.13 * metre)), tone)
            if k == 1:                                         # up close, their lit edge and an insulator under every wire
                oblong(c, left, arm, long, 1, side)
                for end in (.08 - half, half - .08):
                    oblong(c, round(x + end * metre), arm - 3, 2, 3, side)
                    oblong(c, round(x + end * metre), arm - 3, 2, 1, gleam)

    def drop(x0, y0, x1, y1, sag):
        """The wire that comes down from a pole to a shop."""
        pts = [(x0 + (x1 - x0) * u, y0 + (y1 - y0) * u + 4 * sag * u * (1 - u)) for u in (i / 40 for i in range(41))]
        c.update((p, gleam if night and p[1] > 106 else ink) for p in stroke(pts, False))
        c[x1, y1] = s['white']

    for k in 3, 2:
        span(k)
        pole(k)
    span(1)
    road, kerb, ground = s['road']
    oblong(c, 0, 150, W, 4, ground)
    oblong(c, 334, 150, 80, 1, kerb)
    oblong(c, 0, 154, W, 6, road)
    oblong(c, 0, 154, W, 1, kerb)
    oblong(c, 334, 142, 80, 1, s['rail'][0])
    oblong(c, 334, 143, 80, 2, s['rail'][1])
    for x in range(342, 414, 15):
        oblong(c, x, 145, 1, 6, s['rail'][1])
    shop_shelves(c, s, night)
    drop(258, 97, 276, 113, 1.5)
    shop_parcels(c, s, night)
    drop(256, 97, 238, 115, 1.5)
    lumps = [(-.7, .02, .27), (-.5, -.2, .26), (-.18, -.4, .3), (.18, -.36, .28), (.5, -.2, .28), (.74, .06, .24), (-.25, 0, .4), (.25, 0, .4)]
    crown(c, W, H, 112, 115, 20, lumps, s['bloom'], 3, grain=.6, light=((-.5, -.4), (.3, -.6))[night])
    shop_screen(c, s, night)
    shop_lamp(c, s, night)
    span(0)
    pole(1)
    for j in range(13):                                        # the transformer
        for i in range(8):
            if 0 < j < 12 or 0 < i < 7:
                k = (i, 7 - i)[night]                          # columns from its lit edge
                c[92 + i, 53 + j] = gleam if k == 0 else side if k == 1 or j in (1, 10) else ink
    drop(85, 66, 35, 106, 5)
    drop(95, 66, 116, 120, 5)
    return c, behind(moves, sea, c)


# ── sunset, moonset: three views under one sky ───────────────────────────────
LOW_SKY = ([(0, '#97a0ea'), (.17, '#acaaeb'), (.32, '#c5b4e8'), (.47, '#debfe1'), (.62, '#f2c8d8'), (.75, '#fdd2d3'), (.86, '#ffdfd1'), (.94, '#ffecda'), (1, '#fff5e4')],
           [(0, '#0e1440'), (.17, '#161e54'), (.34, '#222a67'), (.5, '#343777'), (.66, '#4d4886'), (.78, '#6e5e96'), (.9, '#967ba4'), (1, '#c39cab')])
LOW_SEA = (['#ffeadb', '#f8d3d6', '#e4bddb', '#c9abdf', '#ae9cda', '#9890d4'], ['#a888ab', '#6e5f98', '#474482', '#2f326c', '#20265a', '#171c4a'])
# the hills from far to near: their tone, and that of the mist at their foot
LOW_HILLS = ((('#d0afdb', '#e2c4dc'), ('#b797d2', '#c9aad8'), ('#917fc0', '#a690cb')), (('#403c77', '#534b84'), ('#32346b', '#3e3d74'), ('#222859', '#2c3164')))
# The three hang side by side, 134 wide and 6 apart, so they are painted as parts of one view 414 wide: the far shore runs on from one to the next.
# Its crest on both sides of the open sea, as (column, height)
FAR_SHORE = ([(-6, 12), (10, 15), (24, 12), (38, 13), (52, 9), (64, 8), (78, 3), (90, 1), (97, 0)],
             [(212, 0), (224, 3), (236, 4), (250, 7), (262, 6), (276, 9), (290, 12), (306, 9), (322, 7), (336, 11), (350, 16), (362, 18), (376, 16), (392, 13), (404, 14), (420, 13)])
# and the stars, faint, middling and bright, each clear of what stands before it
LOW_STARS = (('#3a4280', [(16, 3), (28, 17), (40, 14), (52, 3), (64, 11), (101, 6), (143, 22), (164, 9), (181, 24), (204, 29),
                          (221, 17), (232, 9), (284, 24), (313, 4), (329, 13), (367, 19), (386, 3), (391, 27), (405, 22)]),
             ('#6a6fae', [(4, 17), (24, 9), (33, 5), (57, 17), (87, 4), (148, 5), (190, 17), (200, 8), (227, 4), (238, 14), (303, 18), (335, 6), (344, 28), (377, 11), (409, 9)]),
             ('#d9d4f4', [(10, 8), (48, 8), (73, 6), (98, 15), (156, 15), (176, 4), (213, 19), (267, 8), (291, 9), (321, 22), (357, 5), (397, 15)]))


def lay(c, x, y, rows, ink):
    """Lay a drawing typed in characters over the picture, its corner at (x, y). A character without an ink is left clear."""
    c.update(((x + i, y + j), ink[ch]) for j, row in enumerate(rows) for i, ch in enumerate(row) if ch in ink)


def wake(c, strokes, night):
    """Foam on the water, in strokes given as (column, row, length)."""
    c.update(((x + i, y), ('#f7e6ee', '#8781bf')[night]) for x, y, n in strokes for i in range(n))


def low_hill(c, crest, base, tones, x0=0):
    """A range under the points of its crest, standing on row `base` in the mist."""
    for x, y in stroke([(x - x0, base - high) for x, high in crest]):
        for j in range(y, base):
            if 0 <= x < SMALL_W:
                c[x, j] = tones[j > base - 5 + x % 2]


def lull(c, night, seed):
    """The sea at the end of the day: flat tones, and on them a few long strokes lying in pairs."""
    rng = Rng(seed)

    def tone(y, step=0):
        return LOW_SEA[night][max(0, min(5, step + sum(y - SMALL_HORIZON >= s for s in (2, 5, 10, 17, 26))))]
    c.update(((x, y), tone(y)) for y in range(SMALL_HORIZON, SMALL_H) for x in range(SMALL_W))
    y = SMALL_HORIZON + 1
    while y < SMALL_H - 1:
        d, x = y - SMALL_HORIZON, rng.range(-10, 14)
        while x < SMALL_W:
            n, ink = round((2.5 + d * .3) * rng.uniform(.6, 1.5)), tone(y, -1 if rng.chance(.62) else 1)
            c.update(((i, y), ink) for i in range(x, x + n) if 0 <= i < SMALL_W)
            if d > 7:
                c.update(((i, y + 1), ink) for i in range(x + n // 2, x + n // 2 + round(n * .7)) if 0 <= i < SMALL_W)
            x += n + round((12 + d * .9) * rng.uniform(.5, 1.7))
        y += 1 + (d > 2) + (d > 7) + d // 11


def small(night, k):
    """What the three share: sky, stars, sea and far shore, as seen in the k-th of them."""
    c, x0 = {}, 140 * k
    wash(c, SMALL_W, 0, SMALL_HORIZON, LOW_SKY[night])
    if night:
        c.update(((x - x0, y), ink) for ink, places in LOW_STARS for x, y in places if 0 <= x - x0 < SMALL_W)
    lull(c, night, (2929, 2468, 747)[k])                        # seas that leave no scrap of a stroke beside a boat
    for crest in FAR_SHORE:
        low_hill(c, crest, SMALL_HORIZON + 1, LOW_HILLS[night][0], x0)
    return c


# one bird calls, one listens, one leans in from the twig above. a: the edge that has the light, b: breast, c: back, d: wing and tail, e: bill and eye;
# g, f: the open bill of the one that calls and the front of its head, dark against the sunset, by night all that the moon finds of it
BIRDS = [(34, 20, ['..............g.',
                   '.........ccc.g..',
                   '........ccccfgg.',
                   '........ccecf...',
                   '........cccccf..',
                   '.......cccccbbf.',
                   '......ccccccbbba',
                   '.....cddcccbbbba',
                   '....cdddccbbbbba',
                   '...cddddccbbbba.',
                   '...dddddcbbbba..',
                   '..ddddddcbbba...',
                   '..dddd.cbba.....',
                   '.ddd...e.e......',
                   '.dd....e.e......',
                   'ddd.............',
                   'dd..............']),
         (57, 25, ['....cccc.....',
                   '...cccccc....',
                   '..cceccccc...',
                   'eecbbccccc...',
                   '..bbbbcccca..',
                   '..bbbbbcddca.',
                   '.bbbbbbdddca.',
                   '.bbbbbbcddda.',
                   '.bbbbbbbcdda.',
                   '..bbbbbbccdd.',
                   '...bbbbb..ddd',
                   '....e.e....dd',
                   '....e.e......']),
         (78, 12, ['...............d',
                   '..............dd',
                   '.............dd.',
                   '....ccc....ddd..',
                   '..bccccccdddd...',
                   '.bbeccccddd.....',
                   '.ebbbbccddd.....',
                   'e.bbbbbccdd.....',
                   '..bbbbbbbcc.....',
                   '...bbbbbbb......',
                   '.....bbb........',
                   '.....e.e........',
                   '.....e.e........'])]
PLUMAGE = (({'a': '#d99fc0', 'b': '#6a5599', 'c': '#3f357b', 'd': '#2a2259', 'e': '#19133a', 'f': '#6a5599', 'g': '#19133a'},
            {'a': '#ffe3cc', 'b': '#dcb4b0', 'c': '#a0727f', 'd': '#7a5270', 'e': '#432a4a'},
            {'b': '#fffaf4', 'c': '#e9dbf1', 'd': '#a48ecb', 'e': '#5b4486'}),
           ({'a': '#bba2df', 'b': '#52458f', 'c': '#1a1445', 'd': '#110d33', 'e': '#0b0824', 'f': '#bba2df', 'g': '#d2bdea'},
            {'a': '#cdb4de', 'b': '#a98fb4', 'c': '#7c608f', 'd': '#594276', 'e': '#221740'},
            {'b': '#e6dcf7', 'c': '#c0b0e0', 'd': '#8b79b8', 'e': '#2c2154'}))
# the bough by its upper and its lower edge, and the twigs on it
BOUGH = ([(150, 13), (138, 19), (126, 24), (117, 27), (106, 32), (96, 35), (84, 36), (72, 38), (60, 37), (50, 36)],
         [(150, 18), (138, 23), (126, 28), (117, 31), (106, 35), (96, 38), (84, 39), (72, 40), (60, 39), (50, 38)])
TWIGS = ([(50, 36), (38, 34), (28, 29), (19, 25)], [(50, 37), (38, 35), (30, 31)], [(110, 31), (104, 27), (97, 26), (90, 25), (80, 25), (73, 23)], [(110, 32), (104, 28), (96, 27)],
         [(96, 36), (92, 42), (86, 47)], [(124, 28), (120, 36), (112, 44)], [(150, 0), (134, 5), (122, 4), (114, 6)], [(150, 1), (134, 6), (128, 6)])
# blossom, smaller than the birds: three open flowers, one from behind, two buds
SPRIGS = [['...w.w...', '...wwp...', '.wwPwPww.', 'wwwpkpwwp', '.wpkKkpp.', '..PpkpP..', '.wwpPwwP.', '.wwP.wwP.', '..P...P..'],
          ['..ww.w...', '..wwwP.w.', 'ww.wPwwwP', 'wwwpkpwP.', '.ppkKkP..', '..wwkpwP.', '.wwwP.wwP', '..wP...P.'],
          ['.ww.ww...', '.wwpwwPw.', 'wwpkpwwwP', '.ppKkpwP.', '.wwpPwP..', '..wP.P...'],
          ['...ww.w.', '.w.wwwP.', 'wwwpwPwP', '.wwPkwwP', '..PkKPP.', '...lK...'],
          ['..l', '.l.', '.K.', 'PkK', 'PkK', '.k.'], ['l...', '.l..', '.lK.', '.PkK', '..Pk']]
# where they grow, from back to front, as (which, column, row). A minus puts a flower in the shade of the others, one tone down
FLOWERS = ((-1, 123, 11), (-2, 118, 33), (-3, 130, 30), (-1, 106, 43), (0, 115, 17), (1, 130, 14), (2, 125, 28), (0, 112, 38), (3, 105, 36), (1, 114, 46), (-1, 128, -3),
           (0, 119, -2), (2, 110, 3), (3, 129, 5), (4, 117, 6), (0, 83, 44), (-2, 78, 41), (2, 76, 48), (4, 92, 40), (2, 14, 20), (5, 24, 28), (4, 70, 24))
SHADED = {'w': 'p', 'p': 'P', 'P': 'k', 'k': 'K', 'K': 'l', 'l': 'l'}
MOONLIT = {'w': '#ecd3ec', 'p': '#dba9cf', 'P': '#c684b6', 'k': '#ab5e95', 'K': '#8a3d7e', 'l': '#5a2a66', 'm': '#5d3e7c', 'n': '#331f52', 'N': '#211640'}


def ripple(c, cx, cy, half, inks):
    """A ring running out over the water: its far side catches the light, its near side is in shade."""
    for k in range(-half, half + 1):
        rise = round(half * .24 * math.sqrt(1 - (k / (half + .5)) ** 2))
        c[cx + k, cy - rise], c[cx + k, cy + rise] = inks


def through_blossom(night):
    """For meeting: three birds in talk on a bough of cherry, the light far off behind them."""
    c, z = small(night, 0), SMALL_HORIZON
    quay(c, 0, 46, z + 4, night)
    moves = beacon(c, 43, z + 4, 10, night, 3)
    for y in range(z - 5, z + 4):                              # here the sun is on its right
        c[43, y], c[45, y] = c[45, y], c[43, y]
    for x, y, half in ((84, 82, 15), (84, 82, 7), (62, 89, 8)):
        ripple(c, x, y, half, (('#e6cbe6', '#9186c9'), ('#5a5a97', '#11163f'))[night])
    a = Art(SMALL_W + 20, SMALL_H)
    for twig in TWIGS:
        a.fill(stroke(twig), 'n')
    foot = dict(stroke(BOUGH[1]))
    for x, y in stroke(BOUGH[0]):
        n = foot[x] - y + 1
        for j in range(n):                                     # light along its top, dark beneath
            a.fill({(x, y + j)}, 'm' if j == 0 else 'N' if j > n - 1 - n // 3 else 'n')
    for k, x, y in FLOWERS:
        a.sprite(x, y, SPRIGS[k] if k >= 0 else [''.join(SHADED.get(ch, ch) for ch in row) for row in SPRIGS[-k]])
    for x, y in ((84, 81), (61, 88)):                          # the petals that made the rings
        a.sprite(x, y, ['pP'])
    c.update({p: MOONLIT[ch] if night else colour(ch, night) for p, ch in a.g.items() if p[0] < SMALL_W})
    for (x, y, rows), ink in zip(BIRDS, PLUMAGE[night]):
        lay(c, x, y, rows, ink)
    return c, moves


# a boat folded from a page, its bow to the open sea. B, A: the sail, w: the writing on it, b, a: the hull, j, i: the inside of its far edge, u: its foot,
# d: waterline; p, q: its image in the water. Of each pair the first is turned to the sun
PAPER = ['.............B...............',
         '............BA...............',
         '............BAA..............',
         '............BAA..............',
         '...........BBAAA.............',
         '.j.........BBAAAA............',
         '.bjjj.....BBBwwAA............',
         '.bbjjjj...BBBAAAAA...........',
         '..bbbjjjjBBBBwwwAAA..........',
         '...bbbjjjBBBBAAAAAA..........',
         '....bbbbBBBBBAwwwwAA.......aa',
         '....bbbbbBBBBAAAAAAAiiiiaaaa.',
         '.....bbbbbBBBAAAAAAAaaaaaaa..',
         '.....bbbbbbaaaaaaaaaaaaaaa...',
         '......bbbbbaaaaaaaaaaaaaa....',
         '.......bbbbaaaaaaaaaaaa......',
         '........bbbuuuuuuuuuuu.......',
         '.......dddddddddddddddd......',
         '........ppppqqqqqqqqq........',
         '.......pppppqqqqqqqqqqq......',
         '.........pppqqqqqqqq.........',
         '..........ppqqqqqqq..........',
         '.........pppqqqqq............',
         '...........pqqqqq............',
         '............pqq..............']
SHEET = ({'A': '#ecdaec', 'B': '#fffaf0', 'w': '#ab8ac6', 'a': '#dac5e8', 'b': '#fff4ec', 'i': '#fae6e0', 'j': '#9f7bc0', 'u': '#a88dcd', 'd': '#7768b6', 'q': '#c0a9dc', 'p': '#d6bfe0'},
         {'A': '#c3b9e6', 'B': '#fff4dc', 'w': '#9b91ca', 'a': '#9c92cc', 'b': '#efe6fa', 'i': '#dcd2f2', 'j': '#6e67a8', 'u': '#7069a8', 'd': '#10143c', 'q': '#4d4c8a', 'p': '#7a75b0'})
# the lighthouse from close by, as (how many rows, a row): the reds from lit to shaded, and the two panes of the lantern
TOWER = [(2, '.......1.......'), (1, '......112......'), (1, '....1111222....'), (2, '...111112223...'), (6, '....0gg1GG2....'),
         (1, '111101112222222'), (2, '1.1.0111222.2.2'), (1, '111111112223333'), (1, '333333333333333'),
         (3, '...111112223...'), (5, '...0111122233..'), (2, '..01113122233..'), (6, '..01111122233..'), (3, '..011111222333.'), (2, '..011131222333.'), (3, '..011111222333.'),
         (5, '.0011111222333.'), (5, '.0011333222333.'), (1, '111113332223333'), (1, '111111112223333')]
# the breakwater it stands on: top, end, side, joints, the wet foot, the tower's shadow, the image in the water
PIER = (('#fff3e6', '#f3cfd8', '#a797d0', '#9384c3', '#8b7cbd', '#cbb4dc', '#9a8bcb'), ('#a49dd2', '#6f6ba8', '#33366f', '#2a2d63', '#22265a', '#5d5a98', '#1b2052'))


def pier(c, night):
    """The end of the breakwater from close by: the sun lights its end, the side toward us is in shade."""
    top, end, side, joint, wet, dusk, image = PIER[night]
    for x in range(85, SMALL_W):
        n = x - 85
        c.update(((x, y), top) for y in range(72, min(76, 73 + n)))
        if n < 3:
            c.update(((x, y), end) for y in range(73 + n, 80 + n))
        else:
            c.update(((x, y), wet if y > 80 else joint if x % 24 == 15 else side) for y in range(76, 83))
    c.update(((x, y), dusk) for y in (73, 74) for x in range(114, SMALL_W))
    for j, (x0, x1) in enumerate(((88, SMALL_W), (89, SMALL_W), (88, 108), (92, SMALL_W), (90, 100), (110, 132))):
        c.update(((x, 83 + j), image) for x in range(x0, x1))


def the_light(night):
    """For bid: a proposal on its way, a boat folded from a written page that heads out past the light."""
    c, z, boat, tower = small(night, 1), SMALL_HORIZON, {}, {}
    lay(boat, 37, 70, PAPER, SHEET[night])
    rows = [row for n, row in TOWER for _ in range(n)]
    lay(tower, 100, 21, rows, dict(zip('0123gG', RED[night] + LAMP[night])))
    disc(c, 29, z - 12, 7.4, (('#fffaf0', '#fffaf0'), ('#ffeecb', '#f3d3ab'))[night], '#fff4ea', (.6, .3)[night], 6)
    # the bow is in the path of the light, which parts around it: three pixels of calm water keep its outline
    water = {(x, y): ink for (x, y), ink in c.items() if not any((x + i, y) in boat for i in range(-3, 4))}
    moves = water_light(water, z, SMALL_H, 29, (('#fffaf0', '#ffe4d4'), ('#ffe3b8', '#a88fae'))[night], 3917, 5, .5)
    c.update(water)
    pier(c, night)
    c.update(tower)
    if night:
        air = {p for p in c if p[1] < z and p not in tower}
        c.update(halo(air, 107, 29, 12, '#7a3a76', 2))
        flash = {**halo(air, 107, 29, 28, GLOW[0], 1), **halo(air, 107, 29, 15, GLOW[1], 1.5)}
        lay(flash, 100, 21, rows, {'g': '#ffffff', 'G': '#ffffff'})
        moves.append((flash, FLASH))
    wake(c, ((62, 86, 5), (68, 88, 3), (73, 90, 2)), night)
    c.update(boat)
    return c, moves


# five of a kind, each smaller than the one before it. L: lamp, m: mast, t: roof, f: what faces the sun, w: windows, c: cabin, b: bulwark, h: hull,
# k: waterline; under it their image in the water, with that of the lamp in 1, 2 and 3
CONVOY = [(11, 76, ['................L.........',
                   '................m.........',
                   '................m.........',
                   '............ttttttt.......',
                   '............fwwwwww.......',
                   'bb..........fcccccc.......',
                   'fbbb........fcccccc.......',
                   '.fhbbbb.....fcccccc...bbb.',
                   '.fhhhhbbbb..fccccccbbbbhh.',
                   '..fhhhhhhbbbbbbbbbbhhhhhh.',
                   '..fhhhhhhhhhhhhhhhhhhhhh..',
                   '...hhhhhhhhhhhhhhhhhhhhh..',
                   '....kkkkkkkkkkkkkkkkkkk...',
                   '...qqqqqqqqqqqqqqqqqqqqq..',
                   '.....qqqqqqqqqq111qqqqq...',
                   '...qqqq...qqqqqqqqqq......',
                   '............qq11111.......',
                   '.............qqqqqqq......',
                   '...............222........']),
          (47, 70, ['...........L......',
                    '...........m......',
                    '........ttttt.....',
                    '........fwwww.....',
                    'bb......fcccc.....',
                    'fbbb....fcccc..bb.',
                    '.fhhbbb.fccccbbbh.',
                    '.fhhhhhbbbbbbhhhh.',
                    '..hhhhhhhhhhhhhh..',
                    '...kkkkkkkkkkkkk..',
                    '..qqqqqqqqqqqqqqq.',
                    '....qqqqqq111qq...',
                    '.......qqqqqqq....',
                    '........qq222.....',
                    '..................',
                    '..........33......']),
          (73, 66, ['........L....',
                    '........m....',
                    '......tttt...',
                    'b.....fwww...',
                    'fbb...fccc.b.',
                    '.fhbbbfcccbh.',
                    '.fhhhhbbbbhh.',
                    '..kkkkkkkkk..',
                    '..qqqqqqqqqq.',
                    '.....qq11q...',
                    '.............',
                    '.......22....',
                    '.............',
                    '........3....']),
          (91, 65, ['.....L...',
                    '....ttt..',
                    'b...fww..',
                    'fbb.fccb.',
                    '.fhbbbbh.',
                    '..kkkkk..',
                    '...qq1qq.',
                    '.........',
                    '.....2...']),
          (103, 64, ['....L..',
                     '...tt..',
                     'b..fc..',
                     '.fbbbb.',
                     '..kkk..',
                     '...q1..',
                     '.......',
                     '....2..'])]
HULLS = ({'t': '#fffaf0', 'f': '#fff1e8', 'b': '#fffaf0', 'h': '#e0d0ec', 'c': '#cbb8e2', 'w': '#7569ae', 'k': '#6d62a8', 'm': '#8c80c0', 'L': '#fffaf0', 'q': '#b7a6de', '1': '#d6c4e8'},
         {'t': '#b9b0e4', 'f': '#d6ccf2', 'b': '#aca3da', 'h': '#625d9d', 'c': '#54508f', 'w': '#171a47', 'k': '#0d1036', 'm': '#6a66a0', 'L': '#fff0bc', 'q': '#2c2f69',
          '1': '#ffdc96', '2': '#e2ab7c', '3': '#a0768c'})


def homeward(night):
    """For flow-kit: five boats on one errand, each in the wake of the one ahead, on their way past the light."""
    c, z = small(night, 2), SMALL_HORIZON
    low_hill(c, [(64, 0), (76, 3), (90, 7), (104, 10), (118, 9), (140, 11)], z + 3, LOW_HILLS[night][1])
    low_hill(c, [(-8, 21), (4, 18), (16, 12), (26, 5), (33, 0)], z + 6, LOW_HILLS[night][2])
    quay(c, 116, SMALL_W, z + 7, night)
    moves = beacon(c, 117, z + 7, 8, night)
    wake(c, ((35, 88, 5), (41, 86, 3), (45, 84, 2), (64, 79, 4), (68, 77, 2), (71, 75, 2), (85, 73, 3), (88, 72, 1), (90, 71, 1), (99, 70, 2), (102, 69, 1)), night)
    for x, y, rows in reversed(CONVOY):
        lay(c, x, y, rows, HULLS[night])
    return c, moves
