"""Five stills of the bay under the cover, each from another place and at a later hour.

By day they run from early afternoon to sunset, by night from the evening to moonset. Each
has a subject taken from the project it stands over. Two things never change: the horizon lies
as far down as it does on the cover, and the red light at the harbour mouth is somewhere in
every picture, near or far, and is the only red in it.
"""
import math

from pixel import Art, Rng, circle, colour, stroke
from scenery import blend, cloud, crown, disc, glitter, heap, noise, ridge, stars, swell, wash

W, H, HORIZON = 414, 160, 100
SMALL_W, SMALL_H, SMALL_HORIZON = 138, 96, 60              # painted a little wider than they are shown

RED = (('#f8566f', '#e0254b', '#bd1a42', '#8b1239'), ('#c42a52', '#9c2049', '#741840', '#4d1036'))
LAMP = (('#fff5e2', '#ffdccd'), ('#fff0ec', '#ff9fb0'))
GLOW = ('#8d3566', '#d8446a', '#f8566f')                      # what it lights up red, from dim to bright
FLASH = [(0, 4.9), (1, .3), (0, .5), (1, .3)]                 # twice every six seconds; all the lights on the page keep this time
QUAY = (('#fff6ec', '#a9aede', '#8d9ad6'), ('#7b83c4', '#23285e', '#1a1f50'))


def haze(c, lamp, r):
    """The glow in the air around the red light, as pixels to lay over `c`: its colour mixed into what is there in four
    flat steps, each half as strong as the one inside it. Dots this small would look like sparks."""
    return {p: blend(c[p], GLOW[2], .5 ** int(math.dist(p, lamp) / r * 4)) for p in circle(*lamp, r) if p in c}


def beacon(c, x, y, tall, night, wide=2):
    """The red light seen from afar, on the end of its pier: a tower `tall` rows high that stands on row y, its shaft on
    the three columns from x. With `wide` 3 it is near enough to show two rows of glass and a foot of three, with 2 one
    row and a foot of two. Returns what moves: its flash, after dark."""
    finial, roof, glass, gallery, shaft, foot = '..r..', '.hrd.', '.GGg.', '.eee.', '.hrd.', 'rhrdr'
    panes = (('#eef4ff', '#d9a3bd'), LAMP[1])[night]           # by day they mirror the sky
    ink = dict(zip('hrdGg', RED[night][:3] + panes), e=(RED[0][3], RED[1][0])[night])      # after dark the lamp lights the gallery
    tower, lamp = {}, (x + 1, y - tall + 1 + wide / 2)         # the middle of its glass
    lay(tower, x - 1, y - tall, [finial, roof, *[glass] * (wide - 1), gallery, *[shaft] * (tall - 2 * wide - 2), *[foot] * wide], ink)
    quay(c, x - 2, x + 5, y, night)
    c.update(tower)
    if not night:
        return []
    air = {(i, j): v for (i, j), v in c.items() if (i, j) not in tower and (j < y or c[i, y] != QUAY[1][0])}      # not the pier
    flash = {**haze(air, lamp, 8.8), **{p: '#ffffff' for p, v in tower.items() if v in panes}}
    c.update(haze(air, lamp, 4.5))
    for d, out, sway, tone in (4, 0, 0, 2), (6, 1, 0, 1), (9, 0, 1, 1), (12, 0, -1, 0):      # its reflection, broken by the swell,
        dash = [(x + sway + i, y + d) for i in range(-out, 3 + out)]
        flash.update(dict.fromkeys(dash, GLOW[tone]))
        if d < 9:                                              # is shorter and a tone duller between the flashes
            c.update(dict.fromkeys(dash, GLOW[tone - 1]))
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
WALL_PAVING = ((('#fbf3e9', '#ffdfe2', '#fdb4c6', '#f78fb0', '#a99bd0'), ('#cfc8ea', '#e0c4e2', '#e9a9cc', '#d886b4', '#8877c0')),    # in the light and in the shade: stone,
               (('#5b5a9f', '#77659f', '#d9a3c8', '#b47eb1', '#2d2d6a'), ('#40417f', '#544985', '#a877b0', '#8a609f', '#1c1d4d')))    # a drift of petals, one petal's two pixels, a paw print
WALL_BLOOM = ((['#cf86b4', '#ee9fc0', '#ffc6d6', '#ffdfe4', '#fff1ef'], ['#5d3f82', '#8a5c9d', '#b880b3', '#d3a0c5', '#e6b2cd']),     # the near trees, and the far
              (['#dcb4cf', '#eebfd3', '#f8d5de', '#fbe4e8', '#fbeeee'], ['#56417f', '#735292', '#9470a8', '#b28cb9', '#c8a0c6']))     # with the air of the bay before them
WALL_BARK = (('#8a647a', '#634458'), ('#5c4a84', '#2a1f4a')), (('#ab8fa8', '#8a6885'), ('#4d3e74', '#33285a'))                   # its lit side, its dark side; far off
FUR = {'1': ('#d6cde6', '#b3a6e2'), '2': ('#6c679f', '#5a53a0'), '3': ('#3b3870', '#201e50'), '4': ('#282654', '#15133a'),       # the cat, from its lit rim to its shadow side
       'a': ('#fff0d2', '#f0d6de'), 'b': ('#f0c08a', '#9b7587'), 'c': ('#d79a63', '#6a4c74'), 'w': ('#fffaf0', '#f4e2ea'),       # the dog, likewise, and the tip of its tail,
       'f': ('#cf8f63', '#bd9ab8'), 'd': ('#ad6f50', '#37254f'), 'e': ('#7c4b49', '#201640'), 's': ('#cfc8ea', '#6765b0')}       # its ears; and the shade they throw on the wall
DOG = '''
............aaaabb.........
..........aaabbbbbbc.......
.........aabbbbbbbbbc......
.........abbbbbbbbbbc......
........fdbbbbbbbbbbcd.....
.......fddcbbbbbbbbcddd....
.......fddcbbbbbbbbcddd....
.......fdddcbbbbbbccddde...
.......fdddcbbbbbbccddde...
.......fdddcbbbbbbccddde...
.......fddd.cbbbbbccddde...
........dd..ccbbbccc.de....
...........abbbbbbccc......
..........abbbbbbbbbcc.....
.........abbbbbbbbbbccd....
........abbbbbbbbbbbccd....
........abbbbbbbbbbbccd....
........abbbbbbbbbbbccd....
........abbbbbbbbbbbccd....
........abbbbbbbbbbcccd....
........abbbbbbbbbbcccdd...
.......aabbbbbbbbbbcccddd..
......aabbbbbbbbbbbccccddd.
.....aabbbccbbbbbbccdcccdd.
.....abbbcbbbbbbbbccdccccddss
.....abbcbbbbbbbbbccdccccddss
.....abbcbbbbbbbbbccdccccddsss
.....abbcbbbbbbbbccccdcccddsss
.....bbbbcbbbbcbbccccdddd..
......bbbbcbbbbccccd.......
............bbbbc..........
.w........bbbbbcc..........
ww.....bbbbbbcc............
wbbbbbbbbbccc..............
.cbbbccccc.................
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
# A right foot and a left one, flat on ground seen from low down and with the toes to the wall: near by, farther off, at the wall.
PAWS = (('.#.#.... #...##.. ..#####. ...###..', '...#.... .#..###. #..####. ..#.##..'),
        ('.#.#... #...##. ..####.', '..#.... #...##. .#.###.'), ('.#.#.. #..##. ..##..', '..#... #..### .#.##.'))
TRAIL = (309, 155), (289, 154), (274, 150), (255, 151), (241, 146), (226, 148), (213, 144), (199, 146), (188, 142), (177, 145), (171, 141)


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
    c.update({p: FUR[ch][night] for p, ch in [*traced(DOG, 133, 90).items(), *traced(CAT, 162, 92).items()]})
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
    for D in range(104, 240, 40):                              # the row of cherries: a stem, a head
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
    """How thick the petals lie on the paving under the trees, as far as their row goes, and in the drift that the wind
    has drawn across the trail."""
    return math.exp(-((X - 19) / 13) ** 2) * max(0, min(1, (290 - D) / 50)), math.exp(-((D - 54 - X * .9) / 7) ** 2)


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
    for k, at in enumerate(TRAIL):                             # each foot darkens whatever it stepped on
        c.update((p, paved[p][4]) for p in traced(PAWS[(k > 3) + (k > 7)][k % 2], *at))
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
    """The five cherry trees along the paving, the farthest first. Each stem forks under its crown."""
    for k, seed in (4, 82), (3, 63), (2, 62), (1, 61), (0, 60):
        D, far = 64 + 40 * k, k > 2
        (x, foot), s, (lit, dark) = on_paving(22, D), 240 / D, WALL_BARK[far][night]
        r, middle, knee = 10.8 * s, HORIZON - 8.6 * s, (x + 1.1 * s, HORIZON + 3.4 * s)
        wood, head, wide = {}, {}, range(round(r * .14))
        left, right = (wide[:1], wide[-1:]) if far else (wide, wide)
        for limb, cols in ([(x, foot), knee], wide), ([knee, (x - 2.4 * s, middle)], left), ([knee, (x + 4.5 * s, middle)], right):
            for px, py in stroke(limb, False):
                wood.update({(px + i, py): dark if i else lit for i in cols})
        if not far:                                            # the near ones spread a little at the foot
            low = max(py for _, py in wood)
            across = [px for px, py in wood if py == low]
            wood[min(across) - 1, low], wood[max(across) + 1, low] = lit, dark
        c.update((p, v) for p, v in wood.items() if p[0] < W and p[1] < H)
        rng = Rng(seed)
        lumps = [(rng.uniform(-.74, .74), rng.uniform(-.7, .7), rng.uniform(.15, .27)) for _ in range(max(9, round(r * 2.2)))]
        crown(head, W, H, x, middle, r, [m for m in lumps if math.hypot(m[0], m[1]) < .79], WALL_BLOOM[far][night], seed, (-.44, -.60), .44, .42, .9, .7)
        c.update(cleaned(head))
    for x, y, beside in (383, 91, 385), (384, 91, 385), (386, 91, 385), (383, 92, 385), (384, 92, 385), (368, 87, 369), (368, 91, 369):
        c[x, y] = c[beside, y]                                 # what is left over where the crowns cross


# ── late afternoon, midnight: wires over the shopping street ─────────────────
WIRE_SKY = ([(0, '#7596ee'), (.14, '#8ba6f2'), (.31, '#a6b7f6'), (.45, '#c0c6f6'), (.59, '#d8cff2'), (.73, '#ecd5ea'), (.87, '#fadbe2'), (.94, '#ffe6e2'), (1, '#fff2e6')],
            [(0, '#141a4e'), (.14, '#1a225c'), (.31, '#232d6b'), (.45, '#303c7b'), (.59, '#414e8c'), (.73, '#56629d'), (.87, '#707aae'), (.94, '#8d93bf'), (1, '#aca9cc')])
WIRE_SEA = (['#fbe3e2', '#e2cbe8', '#c3bdee', '#a5b0ec', '#8ea2e6', '#7d93de'], ['#8287b8', '#5a659f', '#424e8c', '#313c7a', '#262f6b', '#1d255d'])
WIRE_CLOUD = (['#c9b2e0', '#dcbfe2', '#eccde4', '#f8dbe6', '#ffe8ea', '#fff6f0'], ['#3a4683', '#495592', '#5b66a1', '#7079b0', '#8f95c3', '#bab9d8'])
STREET = {                                                     # what it is painted with, by day and by night, when nothing outshines the moon
    # the near pole from left to right; the top and the underside of its crossarms, and the insulators on them;
    # a wire, and its edge in the moonlight close by and farther off; the poles and wires beyond
    'pole': (('#f4e6ea', '#beb2da', '#a99ecf', '#a99ecf', '#8379b6'), ('#0b0f33', '#0f1440', '#161c50', '#323b7c', '#8792cf')),
    'arm': (('#beb2da', '#6c66a8', '#fbf0f2'), ('#5b67ab', '#0b0f33', '#8792cf')),
    'wire': (('#6e6bb0', None, None), ('#0b0f33', '#8792cf', '#6974b3')), 'far': ('#8f89c4', '#0d1238'),
    # roofs: ridge, tile, joint, eave; the end of the last one, which looks into the sun, and the far side of the first, which looks at the moon
    'rose': (('#f6d3d2', '#a3749c', '#8d6190', '#5f4279'), ('#b6a3cf', '#4a3c74', '#3b2f63', '#231c49')),
    'blue': (('#c3c3ec', '#5d66ab', '#4f579c', '#3a4083'), ('#8f9ad6', '#1f2862', '#182053', '#10153f')),
    'plum': (('#f3d3d6', '#7b679c', '#6a578d', '#4b3b73'), ('#a99ace', '#373569', '#2c2b5c', '#191a44')),
    'west': (('#f6d8d6', '#e6bccb', '#d2a5bf'), ('#312f62', '#29285a', '#21214f')), 'east': (('#8d6190', '#6f4c80'), ('#5b5e9e', '#4a4d8f')),
    # the walls of the four: face, a shade down, under the eaves; `end` is a side wall in the last sun and out of it
    'wall1': (('#9b8dc5', '#9082bc', '#6b5f9e'), ('#383b7b', '#333672', '#272a62')),
    'wall2': (('#a49cd3', '#7a72b3'), ('#464f92', '#2c346f')),
    'wall3': (('#8f88c2', '#827bb7', '#665f9f'), ('#30376f', '#2a3168', '#1f2554')),
    'wall4': (('#a095cc', '#9287c0', '#7469aa'), ('#3b4182', '#343a79', '#262c64')),
    'end': (('#ffe0d4', '#c3a9d0'), ('#262c66', '#20265b')),
    # the first front under its lamp, close to it, farther off and at the edge of the light: board, lap, door, panes, the slit of the door
    'lit': ((('#fff4e0', '#d9c9cf', '#b3a4c9'), ('#fdeedb', '#d2c1cb', '#aa9bc3'), ('#a498b3', '#857ba8', '#6e649f'), ('#f8e2c8', '#ecc9b4', '#e2b8a7'), ('#8e859b', '#686189', '#4b467a')),
            (('#ffe8b2', '#b8958d', '#5b5580'), ('#fddfa6', '#ad8b86', '#544e76'), ('#8c7670', '#57506a', '#31315b'), ('#f0c18a', '#c0936f', '#9b7166'), ('#816c61', '#4a414e', '#252441'))),
    'coping': ('#d6cdec', '#6a75b4'), 'frame': ('#5c5399', '#1d2256'), 'dark': ('#35316f', '#10143a'),
    'white': ('#fffaf0', '#fff3d6'), 'light': ('#ffe9b8', '#ffe39a'), 'amber': ('#ffcf8e', '#fbc264'), 'dim': ('#d9a99c', '#8a6160'), 'rust': ('#d98f70', '#c9824f'),
    # the screen from the middle to its corners, the shade under the shoe, its leather, dull and bright, and its sole; the glass door beside it
    'show': (('#e2f3ff', '#aed6f9', '#7fb0ee', '#7f98d8', '#bf6a63', '#e58f6c', '#fff3e2'), ('#aee0fd', '#72b4ee', '#4b82cc', '#3f6fbe', '#b0623f', '#e8a062', '#ffeecf')),
    'glass': (('#a8d4fa', '#a2cbf8', '#88aeea'), ('#72b4ee', '#4b82cc', '#35599f')),
    'card': (('#f7d9c2', '#dcaea0', '#c9999b', '#b58b9c', '#957aa3', '#f9e4d0'), ('#ffcf96', '#d09070', '#a9726e', '#84596f', '#5f466f', '#ffdfae')),
    'goods': (dict(w='#fffaf0', y='#f3b679', o='#dd8a6c', r='#c98d8d', m='#8f6a92', b='#7078bd', v='#a0abe2'),
              dict(w='#fff0cc', y='#eda95c', o='#c4744a', r='#ab715f', m='#734f6c', b='#505a9e', v='#8390cc')),
    # the paving in the shade of the row, the line along the road, the road, the paving where the sun and the moon reach it;
    # warm and cool light on them, from close by to far off; the rail by the water
    'ground': (('#b1a6d6', '#e4dbf0', '#9c91c8', '#f0d5dc'), ('#2a316d', '#4d5899', '#1f255a', '#3b4684')),
    'warm': (('#fbe0c6', '#eac8c8', '#c8b0d2'), ('#c98f69', '#8a627a', '#483b70')), 'chill': (('#d6e8fb', '#bccdf0', '#adb0df'), ('#5c93cf', '#3b62a4', '#2b4080')),
    'rail': (('#fdf4f6', '#cfc4e6'), ('#9aa3da', '#525c9c')),
    'bloom': (('#c37db0', '#f0a2c0', '#ffd0d8', '#fff0ee'), ('#463d70', '#64538a', '#8a71a5', '#b194bd')),
}
# typed drawings: what stands on the three shelves of the last shop, in three bays, and what the screen in the second one shows
GOODS = '''
..b...b...b..... ............... .ooooooo........
..b...b...b..mmm .wwwww....mm... .ooooooo.wwwww..
.bvb.bvb.bvb.yyy ..www..r.rrrr.. .ooooooo.rrrrr.m
.bvb.bvb.bvb.yyy .wwwww..rrrrrr. .ooooooo.rrrrr.m
.bvb.bvb.bvb.yyy ..www....rrrr.. .ooooooo.rrrrr.m

................ .mmm.mmm.mmm... ....w......bb...
.vvvvvvv........ .yoo.yoo.yoo..w .mm.w......bb...
.wwwwwww.ooooooo .yoo.yoo.yoo.ww .mm.www...bbbb..
.bbbbbbb.wwwwwww .yoo.yoo.yoo.ww rrrrwwww.bbvvbb.
.vvvvvvv.rrrrrrr .yoo.yoo.yoo.ww rrrrwww...bbbb..

................ ............... ................
.wwwwww.wwwwwww. ..vvv.......... .ooo.ooo........
.mmmmmm.rrrrrrr. .bbbbb.oyoyoyo. .wwwwwww.yyyyyy.
.mmmmmm.rrrrrrr. .bvvvb.yoyoyoy. .mmmmmmm.oooooo.
.mmmmmm.rrrrrrr. .bbbbb..yoyoy.. .mmmmmmm.oooooo.
'''
SHOE = '''
...oo.......ww............
..ooorrrrr.owww...........
..oooorrrroowoo...........
..ooooooooooowow..........
..oooooooooooowoo.........
..roooooooooooowoow.......
..rooooooooooooowoooo.....
..rrooorrrrroooooooooooo..
.rrrrorrrrrrrooooooooowww.
.rrrrrrrrrrrrroooooowwwww.
.wwwwwwwwwwwwwwwwwwwwwwwww
.wwwwwwwwwwwwwwwwwwwwwwww.
'''
# the strokes of the moon's light on the water: rows down from the horizon, columns from the moon, length
MOONPATH = ((0, -3, 5), (1, -2, 6), (2, -4, 5), (3, 0, 4), (4, -3, 7), (6, -5, 8), (6, 6, 2), (7, 1, 3), (8, -4, 6), (10, -2, 8), (11, -6, 5), (13, -4, 9), (14, 3, 4), (14, -9, 3),
            (16, -5, 6), (17, 0, 6), (19, -6, 9), (20, 7, 3), (22, -2, 8), (24, -7, 6), (27, -1, 8), (28, -10, 4), (31, -5, 7), (35, 0, 6), (38, -6, 5))


def oblong(c, x, y, w, h, ink):
    c.update(((x + i, y + j), ink) for i in range(w) for j in range(h))


def lay(c, x, y, rows, ink):
    """Lay a drawing typed in characters over the picture, its corner at (x, y). A character without an ink is left clear."""
    c.update(((x + i, y + j), ink[ch]) for j, row in enumerate(rows) for i, ch in enumerate(row) if ch in ink)


def tiled(c, eave, ridge, tones, lit):
    """A roof that slopes towards us, from its eave up to its ridge, both (x0, x1, y); `lit` is the end in the light, 0 or 1."""
    (a0, a1, low), (b0, b1, top), (pale, tile, joint, edge) = eave, ridge, tones
    for y in range(top, low + 1):
        up = (low - y) / (low - top)
        ends = round(a0 + (b0 - a0) * up), round(a1 + (b1 - a1) * up)
        for x in range(ends[0], ends[1] + 1):
            c[x, y] = pale if y == top or x == ends[lit] else edge if y == low else joint if (low - y) % 3 == 0 else tile


def end_wall(c, x0, x1, top, sun, inks):
    """The side of a house, seen in the gap before it. The last sun comes down it to row `sun`, less far to the right."""
    for x in range(x0, x1):
        for y in range(top, -((x1 - x) * 2 // 5)):
            c[x, y] = inks[y > sun - (x - x0) // 2]


# The four shops. Each stands a little farther off than the one to its left, so its rows are counted up from its own foot.
def shop_lamp(c, s, night):
    """Discoverly, to be found: a lamp left burning over the door of a dark front."""
    (wall, lap, under), (pale, tile, joint, edge) = s['wall1'], s['rose']
    for x in range(36, 103):                                   # the far side of its roof, running back to the right
        for y in range(max(-56, x // 2 - 89), min(x // 2 - 74, -4 - x // 3) + 1):
            c[x, y] = s['east'][0]
    for k in range(1, 5):
        c.update(dict.fromkeys(stroke([(36 + 9.6 * k, 4.8 * k - 56), (67 + 7 * k, 3.4 * k - 55)], False), s['east'][1]))
    for x in range(80, 98):                                    # the side wall
        for y in range(-31 - max(0, x - 84) // 3, -((x - 80) * 3 // 4)):
            c[x, y] = under
    for x in range(80):                                        # the front, of boards
        eaves = abs(x - 36) // 2 - 50
        for y in range(eaves - 2, 0):
            c[x, y] = under if y < eaves or y == -1 else lap if y % 3 == 0 else wall
    oblong(c, 4, -17, 16, 11, s['frame'])                      # a latticed window
    for x in range(5, 19, 3):
        oblong(c, x, -16, 2, 9, s['dim'])
    oblong(c, 25, -20, 23, 20, s['frame'])                     # sliding doors with small panes
    for x in 27, 31, 39, 43:
        for y in -18, -14, -10:
            oblong(c, x, y, 3, 3, s['dim'])
    oblong(c, 36, -19, 1, 18, s['dark'])
    lit = dict(zip((wall, lap, s['frame'], s['dim'], s['dark']), s['lit']))
    for x in range(14, 59):                                    # the lamp's light, less with distance and to the sides, where the shade is in the way
        for y in range(-34, -1):
            far = math.hypot(x - 36, y + 36) ** 3 / (y + 36) ** 2
            if far < 56 and c[x, y] in lit:
                c[x, y] = lit[c[x, y]][(far > 13.5) + (far > 28)]
    lay(c, 31, -40, '.....d..... .....d..... ....ddd.... ..ddddddd.. .ddddddddd. ...wwwww... ...wwwww...'.split(), {'d': s['dark'], 'w': s['white']})
    oblong(c, 24, -1, 25, 1, s['coping'])                      # the doorstep
    for x in range(85):                                        # the front edge of the roof
        for j, ink in enumerate((pale if (x < 37) != night else tile, tile, tile, edge)):
            c[x, abs(x - 36) // 2 - 56 + j] = ink


def shop_screen(c, s, night):
    """MaxProof, video: a screen as wide as its window, and on it one thing for sale."""
    (wall, under), (upper, lower, frame), (*glow, shade, dull, bright, sole) = s['wall2'], s['glass'], s['show']
    for j in range(3):                                         # a flat roof, seen from a little above
        oblong(c, 100 - j, j - 40, 70 + j * 2, 1, s['coping'])
    oblong(c, 97, -37, 75, 37, wall)
    oblong(c, 97, -37, 75, 1, under)
    oblong(c, 97, -1, 75, 1, under)
    if not night:                                              # the last sun, on its corner
        oblong(c, 97, -36, 1, 24, s['end'][0])
    oblong(c, 104, -28, 46, 22, s['dark'])
    for x in range(105, 149):
        for y in range(-27, -7):
            c[x, y] = glow[sum(((x - 126.5) / a) ** 2 + ((y + 17) / b) ** 2 >= 1 for a, b in ((17, 10.5), (24, 14)))]
    oblong(c, 117, -8, 21, 1, shade)
    lay(c, 114, -20, SHOE.split(), {'r': dull, 'o': bright, 'w': sole})
    oblong(c, 103, -6, 48, 1, s['coping'])                     # its ledge
    oblong(c, 103, -5, 48, 1, under)
    oblong(c, 156, -21, 12, 21, frame)                         # the door
    oblong(c, 157, -20, 10, 8, upper)
    oblong(c, 157, -12, 10, 11, lower)
    oblong(c, 165, -11, 1, 4, frame)


def shop_parcels(c, s, night):
    """ShipLedger, shipping: parcels stacked by the door."""
    wall, lap, under = s['wall3']
    end_wall(c, 172, 179, -40, -12, s['end'])
    oblong(c, 179, -23, 71, 23, wall)
    oblong(c, 179, -22, 71, 3, under)
    oblong(c, 179, -1, 71, 1, under)
    tiled(c, (176, 253, -23), (172, 241, -41), s['blue'], night)
    oblong(c, 186, -19, 28, 3, lap)                            # the shutter, rolled up
    oblong(c, 186, -18, 28, 1, under)
    oblong(c, 186, -16, 28, 14, s['light'])                    # behind the door a rack, and more to send
    oblong(c, 186, -2, 28, 2, s['amber'])
    oblong(c, 188, -9, 24, 1, s['rust'])
    for x, y, w, h in (190, -13, 6, 4), (197, -12, 5, 3), (204, -14, 6, 5), (189, -7, 8, 5), (199, -6, 5, 4), (205, -8, 5, 6):
        oblong(c, x, y, w, h, s['amber'])
    light, near, mid, far, shady, tape = s['card']             # duller the farther they stand from the door
    for x, y, w, h, face in (217, -10, 12, 10, near), (229, -8, 9, 8, mid), (240, -7, 8, 8, far), (218, -16, 9, 6, near), (230, -14, 9, 6, mid), (220, -20, 6, 4, near):
        oblong(c, x, y, w, h, face)
        oblong(c, x, y, w, 1, light)
        oblong(c, x + w - 2, y + 1, 2, h - 1, shady)
        oblong(c, x + w // 2 - 1, y, 2, 3, tape)
        if y + h > -1:                                         # the shade at the foot of those that stand on the ground
            oblong(c, x + 1, y + h, w + 1, 1, s['ground'][2])


def shop_shelves(c, s, night):
    """StockSteer, stock: shelves full of goods behind the glass."""
    (wall, lap, under), board = s['wall4'], s['frame']
    end_wall(c, 243, 259, -27, -8, s['end'])
    for y in range(18):                                        # the end of the roof, falling away to the left
        for x in range(max(238, 262 - y * 5 // 2), 264):
            c[x, y - 41] = s['west'][0 if y == 0 else 2 if y % 4 == 3 else 1]
    oblong(c, 259, -23, 76, 23, wall)
    oblong(c, 259, -22, 76, 2, under)
    oblong(c, 259, -2, 76, 2, lap)
    tiled(c, (255, 338, -23), (263, 320, -41), s['plum'], night)
    for y, shelf in zip((-20, -14, -8), GOODS.strip().split('\n\n')):
        oblong(c, 264, y, 49, 2, s['light'])
        oblong(c, 264, y + 2, 49, 3, s['amber'])
        lay(c, 264, y, shelf.split('\n'), s['goods'])
        oblong(c, 264, y + 5, 49, 1, board)
    oblong(c, 280, -20, 1, 18, board)
    oblong(c, 296, -20, 1, 18, board)
    oblong(c, 318, -19, 12, 19, board)                         # the door
    oblong(c, 319, -18, 10, 10, s['light'])
    oblong(c, 319, -8, 10, 7, s['rust'])
    oblong(c, 327, -9, 1, 3, s['dark'])


def street(c, s, night):
    """The street, running off to the right and a little away from us, as far as a corner of the quay with its rail."""
    paving, line, road, bright = s['ground']
    for x in range(W):
        water, side = 138 - (x > 373), 156 - x // 44
        for y in range(water, H):                              # past the last house the sun comes in under a slant, the moon from beyond it
            lit = x > 334 and (night or x - 344 > (y - 138) * 5)
            c[x, y] = road if y > side else line if y == side else bright if lit else paving
        if x > 329:
            c[x, water - 7], c[x, water - 4] = s['rail']
            if x % 13 == 4:
                oblong(c, x, water - 6, 1, 7, s['rail'][1])


def spill(c, s, light, x0, x1, foot, deep, soft=5, bars=()):
    """Light from an opening between x0 and x1, lying on the ground from row `foot` on: it spreads towards us and has thinned to
    nothing `deep` rows on, or `soft` columns aside. `bars` are the uprights that part it, as (column, width)."""
    middle, half = (x0 + x1) / 2, (x1 - x0) / 2
    for y in range(foot, H):
        t = y - foot
        lean = (middle - 150) / (foot - 100) * t * .6
        for x in range(W):
            u = (x - lean - middle) / (half + 1.6 * t) * half  # from the middle of the opening, where the ray that falls here comes out
            far = (t / deep + max(0, abs(u) - half) / soft) * (.9 + .4 * noise(x * .13, y * 1.9, 8))     # the grain of the road
            far += .3 * any(b <= u + middle < b + wide for b, wide in bars)
            if far < 1 and c[x, y] in s['ground']:
                c[x, y] = s[light][max(0, min(2, int(far * 3)) - (c[x, y] == s['ground'][1]))]


def wires(night):
    c, s = {}, {name: inks[night] for name, inks in STREET.items()}
    wash(c, W, 0, HORIZON, WIRE_SKY[night])
    moon, sky = 354, dict(c)                                   # clear of the roofs, over open water
    if night:
        disc(c, moon, 34, 9.4, ('#fff3d6', '#f6dcb8'), '#cfd0f0', .3)
    else:                                                      # a day moon, its lit side to the sun
        c.update((p, '#f4f1fc') for p in circle(moon, 34, 7.4) if math.dist(p, (moon + 3.6, 32)) > 7.4)
    lit = ((-.8, -.35, .48), (.1, -.86, .5))[night]
    lobes = [(-.75, .16, .2), (-.45, .36, .15), (-.18, .66, .14), (.04, .9, .13), (.2, 1, .12), (.4, .6, .13), (.66, .26, .16)]
    for puffs, seed in (heap(150, HORIZON + 5, 250, 34, Rng(3), 90, 2.4), 3), (heap(332, HORIZON + 5, 190, 46, Rng(12), 130, 1.6, lobes), 5):
        bank = {}
        cloud(bank, W, HORIZON, puffs, WIRE_CLOUD[night], seed, light=lit)
        c.update(cleaned(bank))
    ridge(c, W, HORIZON + 1, 12.1, .018, 14, ('#c7bbe8', '#3d4a88')[night])      # at 12 its line has a notch, one column wide
    swell(c, W, HORIZON, H, WIRE_SEA[night], 6)
    quay(c, 383, W, HORIZON + 6, night)
    moves = beacon(c, 384, HORIZON + 6, 8, night)
    if night:
        for d, dx, long in MOONPATH:                           # duller towards us and out to the sides
            oblong(c, moon + dx, HORIZON + d, long, 1, ('#d3cddc', '#8f97c6', '#5a659f')[(d > 17 or abs(2 * dx + long) > 8) + (d > 27)])
    sea = dict(c)

    # The poles stand in line along a lane that runs down to the bay, 17.3 m to our left: how far off each is, and its head
    # above the eye, in metres. The last is hidden behind a roof. On every one hang four wires, one for each shop: aside, below
    # the head, and how far each sags in the three spans, so that they keep clear of one another.
    ink, gleam, faint = s['wire']
    line = (-4, 7.4), (12, 5.35), (29, 2.3), (53, -1.6)
    four = (1.1, .12, (.5, .45, 0)), (-1.1, .12, (.5, .35, .1)), (.95, 1.62, (.6, .35, .1)), (-.95, 1.62, (.6, .5, .2))

    def at(aside, away, up):
        """Where a point of the scene, given in metres, lies in the picture; the lane meets the horizon at column 376.3."""
        return 376.3 + 200 * aside / away, HORIZON - 200 * up / away

    def span(k):
        """The wires from pole k to the next."""
        (near, head), (off, foot) = line[k:k + 2]
        for aside, below, sag in four:
            pts = []
            for i in range(121):
                u = i / 120
                if near + (off - near) * u > 1.2:              # the first pole stands behind us
                    pts.append(at(aside - 17.3, near + (off - near) * u, head + (foot - head) * u - below - 4 * sag[k] * u * (1 - u)))
            for x, y in stroke(pts, False):
                away = 200 * (aside - 17.3) / (x - 376.3)
                if gleam and (x, y - 1) in c and away < 21:
                    c[x, y - 1] = gleam if away < 16 else faint
                if (x, y) in c:
                    c[x, y] = ink if k < 2 else s['far']

    def pole(k):
        away, head = line[k]
        (x, y), metre = map(round, at(-17.3, away, head)), 200 / away
        for i, tone in enumerate(s['pole'] if k == 1 else (s['far'],) * 2):
            oblong(c, x - 2 * (k == 1) + i, y, 1, H - y, tone)
        for below, half in ((.3, 1.18), (1.8, 1.03))[:3 - k]:  # the crossarms, two up close, one far off
            arm, left, long = round(at(0, away, head - below)[1]), round(x - half * metre), 2 * round(half * metre) + 1
            oblong(c, left, arm, long, 1, s['arm'][0] if k == 1 else s['far'])
            if k == 1:                                         # up close their underside, and an insulator for every wire
                oblong(c, left, arm + 1, long, 1, s['arm'][1])
                for end in .08 - half, half - .08:
                    oblong(c, round(x + end * metre), arm - 3, 2, 3, s['arm'][2])

    def drop(x0, y0, x1, y1, sag, ink):
        """The wire that comes down from a pole to a shop."""
        pts = [(x0 + (x1 - x0) * u, y0 + (y1 - y0) * u + 4 * sag * u * (1 - u)) for u in (i / 40 for i in range(41))]
        c.update((p, ink) for p in stroke(pts, False))
        c[x1, y1] = s['white']

    def stand(shop, foot):
        own = {}
        shop(own, s, night)
        c.update(((x, y + foot), tone) for (x, y), tone in own.items())

    span(2)
    pole(2)
    span(1)
    street(c, s, night)
    stand(shop_shelves, 146)
    drop(258, 97, 272, 105, 1, s['far'])
    stand(shop_parcels, 148)
    drop(256, 97, 236, 107, 1, s['far'])
    tree, lumps = {}, [(-.7, .02, .27), (-.5, -.2, .26), (-.18, -.4, .3), (.18, -.36, .28), (.5, -.2, .28), (.74, .06, .24), (-.25, 0, .4), (.25, 0, .4)]
    crown(tree, W, H, 116, 109, 19, lumps, s['bloom'], 3, grain=.6, light=((-.5, -.4), (.3, -.6))[night])
    c.update(cleaned(tree))
    stand(shop_lamp, 152)
    stand(shop_screen, 150)
    spill(c, s, 'warm', 28, 44, 152, 7, 14)
    spill(c, s, 'chill', 104, 167, 150, 8, bars=[(150, 7)])
    spill(c, s, 'warm', 186, 214, 148, 9)
    spill(c, s, 'warm', 264, 329, 146, 11, bars=[(280, 1.5), (296, 1.5), (313, 6)])
    span(0)
    pole(1)
    for y in range(53, 66):                                    # the transformer, on two brackets
        for x, k in zip(range(92, 100), (0, 1, 2, 2, 2, 2, 3, 4)):
            if 53 < y < 65 or 92 < x < 99:
                c[x, y] = s['arm'][1] if y in (55, 63) and 92 < x < 99 else s['pole'][k]
    for y in 56, 61:
        oblong(c, 91, y, 1, 2, s['arm'][1])
    drop(86, 66, 36, 95, 5, ink)
    drop(95, 66, 118, 109, 5, ink)
    if night:                                                  # the stars last, only where there is nothing but sky around them
        own = {}
        stars(own, W, 60, 80, Rng(48343), ['#3f4b8a', '#5f6aa6', '#9aa0cf', '#f3edff'])
        c.update(((x, y), tone) for (x, y), tone in own.items() if all(c.get((x + i, y + j)) == sky.get((x + i, y + j)) for i in (-1, 0, 1) for j in (-1, 0, 1)))
    return c, behind(moves, sea, c)


# ── sunset, moonset: three views under one sky ───────────────────────────────
LOW_SKY = ([(0, '#97a0ea'), (.17, '#acaaeb'), (.32, '#c5b4e8'), (.47, '#debfe1'), (.62, '#f2c8d8'), (.75, '#fdd2d3'), (.86, '#ffdfd1'), (.94, '#ffecda'), (1, '#fff5e4')],
           [(0, '#0e1440'), (.17, '#161e54'), (.34, '#222a67'), (.5, '#343777'), (.66, '#4d4886'), (.78, '#6e5e96'), (.9, '#967ba4'), (1, '#c39cab')])
LOW_SEA = (['#ffeadb', '#f8d3d6', '#e4bddb', '#c9abdf', '#ae9cda', '#9890d4'], ['#a888ab', '#6e5f98', '#474482', '#2f326c', '#20265a', '#171c4a'])
# the hills from far to near: their tone, and that of the mist at their foot
LOW_HILLS = ((('#d0afdb', '#e2c4dc'), ('#b797d2', '#c9aad8'), ('#917fc0', '#a690cb')), (('#403c77', '#534b84'), ('#32346b', '#3e3d74'), ('#222859', '#2c3164')))
FOAM = ('#f7e6ee', '#8781bf'), ('#cfbbe6', '#3d3c7a')               # on the water behind a boat, and the softer edge of it
# The three hang side by side, 134 wide and 6 apart, so they are painted as parts of one view 414 wide: the far shore runs on from one to the next.
# Its crest on both sides of the open sea, as (column, height)
FAR_SHORE = ([(-6, 12), (10, 15), (24, 12), (38, 13), (52, 9), (64, 8), (78, 3), (90, 1), (97, 0)],
             [(212, 0), (224, 3), (236, 4), (250, 7), (262, 6), (276, 9), (290, 12), (306, 9), (322, 7), (336, 11), (350, 16), (362, 18), (376, 16), (392, 13), (404, 14), (420, 13)])
# and the stars, faint, middling and bright, each clear of what stands before it
LOW_STARS = (('#3a4280', [(16, 3), (28, 17), (40, 14), (52, 3), (64, 11), (101, 6), (143, 22), (164, 9), (181, 24), (204, 29),
                          (221, 17), (232, 9), (284, 24), (313, 4), (329, 13), (367, 19), (386, 3), (391, 27), (405, 22)]),
             ('#6a6fae', [(4, 17), (24, 9), (33, 5), (57, 17), (87, 4), (148, 5), (190, 17), (200, 8), (227, 4), (238, 14), (303, 18), (335, 6), (344, 28), (377, 11), (409, 9)]),
             ('#d9d4f4', [(10, 8), (48, 8), (73, 6), (98, 15), (156, 15), (176, 4), (213, 19), (267, 8), (291, 9), (321, 22), (357, 5), (397, 15)]))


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
    lull(c, night, (2107, 7669, 3281)[k])                        # seas that leave no scrap of a stroke beside a boat
    for crest in FAR_SHORE:
        low_hill(c, crest, SMALL_HORIZON + 1, LOW_HILLS[night][0], x0)
    return c


# one bird calls, one listens, one leans in from the twig above. a: the edge that has the light, b: breast, c: back, d: wing and tail, e: bill and eye;
# h, f, g: the crown, the face and the open bill of the one that calls, dark against the sunset, by night the first of it that the moon finds
BIRDS = [(34, 20, ['..............g.',
                   '.........hhh.g..',
                   '........cccccggg',
                   '........cceccf..',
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
PLUMAGE = (({'a': '#d99fc0', 'b': '#6a5599', 'c': '#3f357b', 'd': '#2a2259', 'e': '#19133a', 'f': '#3f357b', 'g': '#19133a', 'h': '#3f357b'},
            {'a': '#ffe3cc', 'b': '#dcb4b0', 'c': '#a0727f', 'd': '#7a5270', 'e': '#432a4a'},
            {'b': '#fffaf4', 'c': '#e9dbf1', 'd': '#a48ecb', 'e': '#5b4486'}),
           ({'a': '#d6c6f2', 'b': '#8a79c6', 'c': '#5a4c9e', 'd': '#110d33', 'e': '#0b0824', 'f': '#7667b4', 'g': '#b9a8df', 'h': '#8a79c6'},
            {'a': '#cdb4de', 'b': '#a98fb4', 'c': '#7c608f', 'd': '#3f2e60', 'e': '#221740'},
            {'b': '#e6dcf7', 'c': '#c0b0e0', 'd': '#8b79b8', 'e': '#120f35'}))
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
SUNLIT = {'K': '#d9739f', 'l': '#8f4a80'}                       # hearts and buds a little paler here than elsewhere: the strong red is the lighthouse's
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
    c.update({p: MOONLIT[ch] if night else SUNLIT.get(ch) or colour(ch, 0) for p, ch in a.g.items() if p[0] < SMALL_W})
    for (x, y, rows), ink in zip(BIRDS, PLUMAGE[night]):
        lay(c, x, y, rows, ink)
    return c, moves


# a boat folded from a written page. A, B: the sail in the light and in the shade, e, f: its foot, a, b: the side of the hull, likewise, u, c: where it is wet,
# o, i, j: the far edge, the hollow behind the near one and its lit end, w, v: the writing, d: the waterline, p, q: the image in the water
PAPER = ['...........................AB.......................',
         '..........................AABB......................',
         '..........................AABB......................',
         '.........................AAABBB.....................',
         '........................AAAABBBB....................',
         '........................AAAABBBB....................',
         '.......................AAAAABBBBB...................',
         '......................AAAAAABBBBBB..................',
         '......................AAAAAAABBBBB...............jjj',
         '.....................AAwwAwwABBBBBB........jjjjjjjjb',
         '....................AAAAAAAAABBBBBBB.jjjjjjjjjjbbbbb',
         '......ooooooooooooooAAAAAAAAABBBBBBBjjjjjjjjbbbbbbb.',
         '...oooiiiiiiiiiiiiiAAAwwAwwwABBBBBBBBjjjbbbbbbbbbb..',
         'aaaaaaaiiiiiiiiiiiAAAAAAAAAAABBBBBBffbbbbbbbbbbbb...',
         '.aaaaaaaaaaaaaiiiieeeAAAAAAAABBBfffbbbbbbbbbbbbb....',
         '..aaaaaaaaaaaaaaaaaaaeeeeeeeAfffbbbbbbbbbbbbbbb.....',
         '...aaaaaaaaaaaaaaaaaaaaaaaaaefbbbbbbbbbvvvbbbb......',
         '....aaaaaaaaaaaaaaaaaaaaaaaaabbbbbvvvvbbbbbbb.......',
         '.....aaawwwwawwawwwwwawwawwwabvvvbbbbbbbbbbb........',
         '......aaaaaaaaaaaaaaaaaaaaaaabbbbbbbbbvvbbb.........',
         '.......aaaaaaaaaaaaaaaaaaaaaabbbbbbvvvbbbb..........',
         '........aaawwwawwwwwawwawwwwabvvvvbbbbbbb...........',
         '.........aaaaaaaaaaaaaaaaaaaabbbbbbbbbbb............',
         '..........aaaaaaaaaaaaaaaaaaabbbbbbbbbb.............',
         '...........aaawwwwawwaaaaaaaabbbbbbbccd.............',
         '............aaaaaaaaaaaaaaaaabbbbcccdd..............',
         '.............uuuuuuuuuuuuuuuuccccddd................',
         '............dddddddddddddddddddddd..................',
         '...........ppppppppppppppppqqqqqqqqqqq..............',
         '.........pppppppppppppppppqqqqqqqqqqqqqq............',
         '............ppppppppppp.....qqqqqqqqq...............',
         '........pppppppppppppppp..qqqqqqqqqqqqqqq...........',
         '...........ppppppppp......qqqqqqqqqqq...............']
SHEET = ({'A': '#fffaf0', 'B': '#f8e2e3', 'e': '#ead0dd', 'f': '#d6bade', 'a': '#fff7ee', 'b': '#ead1e5', 'u': '#dfc4de', 'c': '#c9afda', 'o': '#fffaf0', 'i': '#9f7bc0', 'j': '#fff6ea',
          'w': '#8877ba', 'v': '#b196cd', 'd': '#7768b6', 'p': '#cdb7e2', 'q': '#ab98d8'},
         {'A': '#fff4dc', 'B': '#b9addf', 'e': '#c9bbdd', 'f': '#7f75b4', 'a': '#ece2f8', 'b': '#978dca', 'u': '#b3a8da', 'c': '#7a70b0', 'o': '#d9cff2', 'i': '#5f589c', 'j': '#dcd2f2',
          'w': '#7d74b2', 'v': '#6f67a8', 'd': '#10143c', 'p': '#6a659f', 'q': '#45447f'})
# the lighthouse, as (how many rows, a row): the reds from lit to shaded, and the two panes of the lantern
TOWER = [(1, '.....1.....'), (1, '....112....'), (1, '...11122...'), (4, '...0ggG2...'), (1, '11111122222'), (1, '1.1011222.2'), (1, '11111122233'), (1, '..3333333..'),
         (2, '...01123...'), (2, '...01323...'), (4, '...01123...'), (5, '..0111223..'), (2, '..0113223..'), (2, '..0111223..'), (3, '..0133323..'), (1, '.013333223.')]
# the breakwater it stands on: top, end, side, the wet foot, the tower's shadow, the image in the water
PIER = (('#fcebe0', '#f3cfd8', '#a797d0', '#8b7cbd', '#cbb4dc', '#9a8bcb'), ('#a49dd2', '#6f6ba8', '#33366f', '#22265a', '#5d5a98', '#1b2052'))


def pier(c, x0, y, night):
    """The end of the breakwater: the sun lights its end, the side toward us is in shade."""
    top, end, side, wet, dusk, image = PIER[night]
    for x in range(x0, SMALL_W):
        c.update(((x, y + j), ink) for j, ink in enumerate((top, top, side, side, side, wet)))
    c.update(((x0 + i, y + 2 + j), end) for i in range(2) for j in range(3 + i))
    c.update(((x, y), dusk) for x in range(x0 + 18, SMALL_W))
    for j, x1 in enumerate((SMALL_W, x0 + 22, SMALL_W)):
        c.update(((x, y + 6 + j), image) for x in range(x0 + 1 + 2 * j, x1))


def the_light(night):
    """For bid: a proposal on its way, a boat folded from a written page that heads out past the light."""
    c, z, boat, tower = small(night, 1), SMALL_HORIZON, {}, {}
    lay(boat, 42, 63, PAPER, SHEET[night])
    rows = [row for n, row in TOWER for _ in range(n)]
    lay(tower, 114, 35, rows, dict(zip('0123gG', RED[night] + LAMP[night])))
    disc(c, 20, z - 12, 7.4, (('#fffaf0', '#fffaf0'), ('#ffeecb', '#f3d3ab'))[night], '#fff4ea', (.6, .3)[night], 6)
    moves = water_light(c, z, SMALL_H, 20, (('#ffe3d2', '#f5ced4'), ('#ffe3b8', '#a88fae'))[night], 7182, 5, .3)
    pier(c, 105, 66, night)
    c.update(tower)
    if night:
        air = {p: ink for p, ink in c.items() if p[1] < z and p not in tower}
        flash = haze(air, (119, 39.5), 16)
        c.update(haze(air, (119, 39.5), 8))
        lay(flash, 114, 35, rows, {'g': '#ffffff', 'G': '#ffffff'})
        moves.append((flash, FLASH))
    c.update(((x + i, y), FOAM[0][night]) for x, y, n in ((84, 89, 8), (94, 87, 6), (102, 85, 4)) for i in range(n))
    c.update(boat)
    return c, moves


# the convoy, typed from near to far: a boat that leads, and four small ones of another make, no two trimmed alike.
# L, g: the lamp and its glow after dark, m, M: masts, t: roof, f: what faces the sun, c, e: the side of a cabin and its edge in the shade, w: windows,
# d: the far rail, b: the near one in the light, h, s: the hull and its foot, H, S: those of the four, k, K: waterlines, o: foam at the bow, v: a sail,
# q, p: the image in the water, near and far off, 1, 2, 3: that of the lamp. What only the night has stays clear by day
CONVOY = [(4, 70, ['.........................g............',
                   '........................gLg...........',
                   '.........................m............',
                   '...........m.............m............',
                   '...........m.............m............',
                   '...........m.............m............',
                   '...........m....tttttttttttt..........',
                   '...........m.....ffcccccccce..........',
                   '...........m.....fwwcwwcwwce..........',
                   'bb.........m.....fwwcwwcwwce..........',
                   '.bbb.......m.....ffcccccccce....bbb...',
                   '.fhhbbb....m.....ffcccccccceddddeeebb.',
                   '..fhhhhbbbbbbddddffccccccccedddddbbbh.',
                   '..fhhhhhhhhhhbbbbbbbbbbbbbbbbbbbbhhhh.',
                   '...fhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhhh..',
                   '...fsssssssssssssssssssssssssssssss...',
                   '....fssssssssssssssssssssssskkkkkk....',
                   '..oooookkkkkkkkkkkkkkkkkkkkk..........',
                   '.......qqqqqqqqqqqqqqqqqqqqqqqqqq.....',
                   '.....qqqqqqqqqqqqqqqqqqqqqqqqqqq......',
                   '.........qqqqqqqqqqqqq111qqqqq........',
                   '......qqqqqqqq....qqqqq11111..........',
                   '............qqqqqqqq..................',
                   '........................222...........',
                   '......................................',
                   '.........................33...........']),
          (52, 67, ['.........g.......',
                    '........gLg......',
                    '.........m.......',
                    '......ttttttt....',
                    '.......fwcwwe....',
                    'b......fwcwwe....',
                    'bbb....fcccce..b.',
                    '.fHbb..fccccebbH.',
                    '.fHHHbbbbbbbbHHH.',
                    '..HHHHHHHHHHHHH..',
                    '..fSSSSSSSSSSS...',
                    '...SSSSSSSSKKK...',
                    '.oooKKKKKK.......',
                    '....qqqqqqqqqq...',
                    '......qqq11qq....',
                    '........1111.....',
                    '.................',
                    '.........22......']),
          (73, 63, ['.........M....',
                    '....L....Mv...',
                    '....M....Mv...',
                    '...ttt...Mvv..',
                    '...fwc...Mvv..',
                    'b..fcc...Mvvv.',
                    'fbbfcc...Mvvv.',
                    '.fHbbbbbbbbbb.',
                    '.fHHHHHHHHHH..',
                    '..KKKKKKKK....',
                    '...ppppppppp..',
                    '....p11ppp....',
                    '..............',
                    '.....22.......']),
          (91, 64, ['.......L...',
                    '.......M...',
                    '......ttt..',
                    'b.....fwc..',
                    'fbb...fcc..',
                    '.fbbbbbbbb.',
                    '..HHHHHHH..',
                    '...KKKK....',
                    '...ppppp...',
                    '.......1...',
                    '...........',
                    '.......2...']),
          (104, 64, ['...L....',
                     '..tt....',
                     'b.fc..b.',
                     'fbbbbbH.',
                     '.HHHHH..',
                     '..KKK...',
                     '...p1...',
                     '........',
                     '....2...'])]
HULLS = ({'t': '#fffaf0', 'f': '#fff3e8', 'c': '#dac7e7', 'e': '#a58fcb', 'w': '#5d529f', 'd': '#cdb6df', 'b': '#fffaf0', 'h': '#7466b0', 's': '#6053a0', 'k': '#4b418a',
          'H': '#707cc4', 'S': '#5c68b0', 'K': '#444a94', 'm': '#5d529f', 'M': '#7f72b6', 'v': '#fff6ec', 'L': '#fffaf0', 'o': '#f7e6ee', 'q': '#8a7fcb', 'p': '#a892d6'},
         {'t': '#cbc1f0', 'f': '#d9cff4', 'c': '#8078ba', 'e': '#5f5899', 'w': '#1d1f52', 'd': '#6b659f', 'b': '#c3b8ec', 'h': '#4e4991', 's': '#3a3777', 'k': '#0f1238',
          'H': '#4b5798', 'S': '#36407c', 'K': '#0f1238', 'm': '#8c86c0', 'M': '#8c86c0', 'v': '#d9cff4', 'L': '#fff0bc', 'o': '#8781bf', 'q': '#12163f', 'p': '#1f2358',
          'g': '#8b7391', '1': '#ffdc96', '2': '#e2ab7c', '3': '#a0768c'})
# the way they have all come, from the end of the breakwater: one line that each hands on to the next
WAKE = [(118, 69), (106, 69.4), (94, 70.4), (81, 72), (70, 75), (58, 79), (45, 83.6), (30, 86.6)]


def homeward(night):
    """For flow-kit: five boats on one errand, each in the wake of the one ahead, on their way past the light."""
    c, z = small(night, 2), SMALL_HORIZON
    low_hill(c, [(64, 0), (76, 3), (90, 7), (104, 10), (118, 9), (140, 11)], z + 3, LOW_HILLS[night][1])
    low_hill(c, [(-8, 21), (4, 18), (16, 12), (26, 5), (33, 0)], z + 6, LOW_HILLS[night][2])
    way = stroke(WAKE)
    c.update(((x, y + 1), FOAM[1][night]) for x, y in way if y > 76)
    c.update((p, FOAM[0][night]) for p in way)
    quay(c, 116, SMALL_W, z + 7, night)
    moves = beacon(c, 117, z + 7, 8, night)
    before = dict(c)
    for x, y, rows in reversed(CONVOY):
        lay(c, x, y, rows, HULLS[night])
    return c, behind(moves, before, c)
