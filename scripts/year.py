#!/usr/bin/env python3
"""The last year of contributions: the town seen from the water, by day at blue hour, by night after moonset.

    GITHUB_TOKEN=... python3 scripts/year.py <login> <day.svg> <night.svg>
    CALENDAR_JSON=saved.json python3 scripts/year.py <login> <day.svg> <night.svg>

Every day is a window on the hillside, weeks from left to right and Sunday at the top, larger and
brighter the more was done. Every week lays its light on the water, longer the busier it was, and a
faint one if nothing was done. The red light at the harbour mouth stands where the year has got to: today.
Run daily by .github/workflows/year.yml. Standard library only.
"""
import datetime
import http.client
import itertools
import json
import math
import os
import sys
import time
import urllib.error
import urllib.request

import svg
from pixel import Rng, circle, limit
from plates import AIR, DROP, FIRST, FULL, GAP, HALF, INK, LINE, LONGEST, RULE, SOFT, frame, rule, write
from scenery import blend, crown, noise, sky, stars
from stills import FLASH

W, H, HORIZON = FULL, 192, 120
STEP, ROW, TOP, LAST = 7, 8, 58, 391      # a week is this wide, a day this high; the first Sunday, the last week's edge
REACH = 35                                # how far the busiest week shines over the water: not quite to the pale swell, where it would be lost
MONTHS = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
LEVELS = ['NONE', 'FIRST_QUARTILE', 'SECOND_QUARTILE', 'THIRD_QUARTILE', 'FOURTH_QUARTILE']

# The town. A column is a week, the last of the year on column 55, and a row a day. A letter is where a house
# begins: A a gable, M a wide one, H a ridge along the shore, F a flat roof; a small letter has a tree at its
# left shoulder. Dots carry the house along, colons down the slope. The rest is wood.
PLAN = '''
~~A.H..A.HM..HA.HAH.M..A.H.A.HA.HAHA.H..AH.M..HA.HA.HA.H~~~~
~~::f.h.A.HA.H..:M..AH.AH::M..Ha.:H::HA.:H.A.h.M..hA.hA:~~~~
~h..::::A.F..A.H.AF.H..:M..H.M..h.F..H..A.HAHA.H.F.H..M..~~~
~~h...M...:::h..ah::Ah.a.HAh.:::F.:::Ah.M..:F.HA.:::::A.~~~~
~~HA.m..H.A.HAH.:M..F..H..:h..A.::A.hM..aH.A:::M..H..a.H.~~~
~H...F...AM..H.A.H.A:::a.H.:::M...h..A.HM..A.F.:::A.H.F..~~~
~~a.f...A.:::A.::H..Ah.A.::M..A.h.A.H::HM..::::A.M..::A.~~~~
'''.split()
SLOPE = '666666666655544443332221111000000011122233344445555555555555'      # how low the terraces lie; no house stands across a step

# seven bands, narrower towards the crest; the stops lie so that one dithered row parts each from the next.
# By night the last two are one, for the row between them would run along the treetops
SKY = [list(zip((0, .04, .24, .44, .56, .68, .80, .92), inks)) for inks in (
    ('#3f51a8', '#3f51a8', '#5f68ba', '#8a7dc6', '#b893ca', '#dfabc4', '#f8c8c0', '#ffe6cf'),
    ('#0b0e2f', '#0b0e2f', '#121844', '#1c2357', '#282f69', '#363d78', '#464b88', '#464b88'))]
RANGE = (('#9a88c8', '#ab97cd'), ('#282e67', '#2d346d'))
# what the town is made of, by day and by night, each as a pair: up by the crest, where there is still light
# in the air, and down by the water. Its own contrasts are low, so that the windows are what one sees
RIDGE = (('#8a80c6', '#454695'), ('#3e4789', '#21275c'))
ROOF = (('#7971bc', '#383a89'), ('#2f3875', '#191d4c'))
SHADE = (('#5b56a6', '#252666'), ('#1a2051', '#0b0d29'))
WALL = (('#6964b3', '#2e2f77'), ('#262e69', '#12153c'))
SIDE = (('#5e5aaa', '#28296d'), ('#20265e', '#0f1234'))
TILES = ((None, '#c08aa8', '#6fa2b8'), (None, '#7a4a78', '#3a6c8c'))           # some roofs have these laid over them,
PLASTER = ((None, '#8f8ad6', '#8a5aa4'), (None, '#4a5296', '#4a3470'))         # and some fronts these
WOOD = ([('#504c9e', '#23246a'), ('#5854a5', '#2a2c74'), ('#6460ad', '#34367f')], [('#151a48', '#0a0d2a'), ('#1a1f4f', '#0d1031'), ('#202557', '#13173b')])
SAKURA = (['#4c4190', '#66529c', '#8268aa', '#a283b8'], ['#1e1c4e', '#2c275f', '#3c3570', '#504580'])
LAMP = (('#a9b0ee', '#ee9a68', '#ffc470', '#ffe2a0', '#fffaf0'), ('#5a66ac', '#d98a5a', '#ffbd66', '#ffdf98', '#fffaf0'))
DEEP = (('#383a86', '#2c2e74', '#262867'), ('#141945', '#0d1133', '#0a0d2a'))
WET = (('#a78bca', '#8f80c8', '#7d76c4', '#6b6dbf', '#5d65b8', '#4f5cb0'), ('#40457e', '#353b74', '#2b3269', '#22295e', '#1a2154', '#141a49'))

# the red light: its colours by the letters it is drawn with below, and what it turns the air and the water to
RED = ({'h': '#f8566f', 'r': '#e0254b', 'd': '#8b1239', 'G': '#fff5e2', 'g': '#ffd9d2'}, {'h': '#e04a6a', 'r': '#c42a52', 'd': '#741840', 'G': '#fff5e2', 'g': '#ffd9d2'})
FLARE = '#f8566f'
LIGHT = '..hr.. .hrrd. .GGgg. .GGgg. hrrrdd .hrrd. .hrrd. .hrrd. .hrrd. .hrrd. .hrrd. .hrrd. .hrrd. hrrrdd hrrrdd hrrrdd hrrrdd hrrrdd hrrrdd hrrrdd'.split()

QUERY = '''query($login: String!) {
  user(login: $login) { contributionsCollection { contributionCalendar {
    totalContributions
    weeks { contributionDays { date weekday contributionCount contributionLevel } }
  } } }
}'''


def fetch(login, token):
    body = json.dumps({'query': QUERY, 'variables': {'login': login}}).encode()
    url = os.environ.get('GITHUB_GRAPHQL_URL', 'https://api.github.com/graphql')
    req = urllib.request.Request(url, body, {
        'Authorization': 'bearer ' + token, 'Content-Type': 'application/json', 'User-Agent': 'contribution-year'})
    for wait in 5, 20, 0:                                      # a request that gets lost is worth two more; a refusal is not
        try:
            with urllib.request.urlopen(req, timeout=60) as res:
                reply = json.load(res)
            break
        except urllib.error.HTTPError as e:
            why, lost = '%s. %s' % (e, e.read(300).decode(errors='replace')), e.code >= 500
        except (OSError, ValueError, http.client.HTTPException) as e:      # no connection, half an answer, or no JSON
            why, lost = e, True
        if not (lost and wait):
            raise SystemExit('GitHub gave no calendar: %s' % why)
        time.sleep(wait)
    user = (reply.get('data') or {}).get('user')
    if reply.get('errors') or not user:
        raise SystemExit('GitHub said: %s' % json.dumps(reply.get('errors') or reply)[:500])
    return user['contributionsCollection']['contributionCalendar']


def level(day):
    return LEVELS.index(day['contributionLevel'])


def work(day):
    """What was done that day; the level stands in where a saved calendar has no counts."""
    return day.get('contributionCount', level(day))


# ── the hillside ─────────────────────────────────────────────────────────────
def crest(x):
    return (41 + 6 * noise(x * .013, 0, 3) - 8 * math.exp(-((x - 292) / 70) ** 2)
            - 2 * math.exp(-((x - 150) / 46) ** 2) + 5 * math.exp(-((x - 20) / 50) ** 2))


def lie(x):
    """How far the terraces rise and dip at column x."""
    return int(SLOPE[max(0, min(len(SLOPE) - 1, (x + 1) // STEP))]) - 3


def down(pair, t):
    """A tone a share t of the way from the crest to the water, in seven steps."""
    return blend(*pair, round(max(0, min(1, t)) * 6) / 6)


def houses():
    """The plan as (terrace under it, column, first terrace, weeks wide, kind), the farthest first."""
    for j, row in enumerate(PLAN):
        for k, kind in enumerate(row):
            if kind.isalpha():
                rest, low = row[k + 1:], j + 1
                while low < len(PLAN) and PLAN[low][k] == ':':
                    low += 1
                yield low, k, j, 1 + len(rest) - len(rest.lstrip('.')), kind


def house(c, night, x, y, w, base, kind, t, mix):
    """Seen from the water: a front w columns wide, its top windows on row y, that goes down to row `base`.
    `t` is how far down the hill it stands, and `mix` picks its tiles and its plaster."""
    ridge, roof, shade, wall, side = (down(tone[night], t) for tone in (RIDGE, ROOF, SHADE, WALL, SIDE))
    tiles, plaster, mid = TILES[night][mix % 5 % 3], PLASTER[night][mix % 7 % 3], (w - 1) / 2
    if tiles:
        ridge, roof = blend(ridge, tiles, .26), blend(roof, tiles, .26)
    if plaster:
        wall, side = blend(wall, plaster, .16), blend(side, plaster, .16)
    pitch, broad = {'A': 1, 'M': .36}.get(kind, 0), w >= STEP
    top = [y - 2 - int((mid + 1 - abs(i - mid)) * pitch) for i in range(-1, w + 1)]      # the roof's edge, from eave to eave
    for i in range(w):
        for q in range(top[i + 1] - (not pitch), base):
            c[x + i, q] = side if i >= w - 1 - broad else wall
    if pitch:
        for i in range(-1, w + 1):
            c[x + i, top[i + 1]] = ridge if i <= mid else roof
            if broad and 0 <= i < w:
                c[x + i, top[i + 1] + 1] = roof if i <= mid else shade
        return
    # a flat roof is a line and its shadow; one along the shore shows its slope, more of it on the near houses
    slab = [(-1, ridge), (0, shade)] if kind == 'F' else [(3, ridge), (2, roof), (1, roof), (-1, roof), (0, shade)][t < .6:]
    for q, (inset, ink) in enumerate(slab):
        for i in range(inset, w - inset):
            c[x + i, y - 1 - len(slab) + q] = ink


def tree(c, x, y, r, inks, seed, flat=1.0):
    rng = Rng(seed)
    lumps = [(0, 0, 1)] if r < 4 else [(rng.uniform(-.55, .55), rng.uniform(-.3, .35), rng.uniform(.52, .7)) for _ in range(5)]
    crown(c, W, HORIZON - 1, x, y, r, lumps, inks, seed, lift=.46, grain=.2, flat=flat)


def grove(c, x0, x1, y, r, seed, inks, flat=.8, gap=1.35):
    """Trees standing side by side; `y` and `inks` are asked for at every column."""
    rng, wood = Rng(seed), {}
    x = x0 + rng.uniform(0, 5)
    while x < x1:
        q = r * rng.uniform(.8, 1.2)
        tree(wood, x, y(x, q), q, inks(x), rng.range(0, 999), flat)
        x += q * gap * rng.uniform(.85, 1.15)
    c.update(((x, y), ink) for (x, y), ink in wood.items() if (x - 1, y) in wood or (x + 1, y) in wood)      # no spikes


def hillside(c, night):
    """Wood along the crest and down both sides, and between them the town."""
    def leaves(t, flower=False):
        """The tones of a tree a share t of the way down."""
        return [blend(ink, WOOD[night][0][1], t * .7) for ink in SAKURA[night]] if flower else [down(pair, t) for pair in WOOD[night]]
    for x in range(W):
        for y in range(int(crest(x) + 3), HORIZON):
            c[x, y] = down(SHADE[night], (y - lie(x) - TOP) / 48)
    for row in range(3):
        grove(c, -6, W + 6, lambda x, r: crest(x) + r * .8 + row * 7, 7.2, row, lambda x: leaves(0))
    for y in range(58, HORIZON, 7):
        for x0, x1 in ((-4, 20), (392, W + 6)):
            grove(c, x0, x1, lambda x, r: y, 7, x1 + y, lambda x: leaves((y - 50) / 58))
    for low, k, j, w, kind in sorted(houses()):
        x, y, t = STEP * k, TOP + ROW * j + lie(STEP * k), j / 6
        if kind.islower():
            tree(c, x - 1, y - 5, 3.2, leaves(t, (k + j) % 2), k * 9 + j)
        house(c, night, x, y, STEP * w - 1, HORIZON if low == len(PLAN) else y + ROW * (low - 1 - j) + 5, kind.upper(), t, k * 5 + j * 11)
    grove(c, -4, W + 6, lambda x, r: HORIZON - 1 - r * .62, 5, 5, lambda x: leaves(0, True) if noise(x * .02, 0, 5) > .42 else leaves(1), .72, 1.2)


# ── the water ────────────────────────────────────────────────────────────────
def calm(row, least):
    """A row of the water without any stroke shorter than `least`: such a one goes with the one before it, or at the
    edge of the picture with the first that is long enough."""
    runs, out = [(tone, len(list(run))) for tone, run in itertools.groupby(row)], []
    tone = next(tone for tone, run in runs if run >= least)
    for own, run in runs:
        tone = own if run >= least else tone
        out += [tone] * run
    return out


def water(c, night):
    """The hill upside down, and nearer than its crest the sky, woven into each other by the swell."""
    for y in range(HORIZON, H):
        d, row = y - HORIZON, []
        for x in range(W):
            n = noise(x / (4 + d * .34), (d if d < 14 else d // 2 + 80) * 5.3, 4)      # wider strokes, and two rows thick, near by
            edge = (HORIZON - 17 - crest(x) * .6) * .6 - (noise(x / (7 + d * .12), d * 3.7, 9) - .5) * 34
            row.append(DEEP[night][0 if n > .84 else 2 if n < .14 else 1] if d < edge else WET[night][max(0, min(5, int((d - 43) / 6 + (n - .5) * 2.4)))])
        c.update(((x, y), tone) for x, tone in enumerate(calm(row, 6 + d // 10)))


def dashes(x, n):
    """How light lies on the water under column x: dashes that part, narrow and sway as they come nearer, each as
    its row, its first column, its width and how far down the light it is. The last lies on row n, so that a busier
    week never looks the shorter one; and they keep within six columns, so that every week is a light of its own."""
    d, k = 1, 0
    while True:
        u = d / max(n, 5)
        wide = max(1, round((3.6 + min(2, n / 12)) * (1 - u) ** .6 - k % 2 * (1.2 + noise(x * .4, k * .7, 11))))
        sway = (noise(x * .06, d * .23, 3) - .5) * 4 * min(1, d / 9) + (noise(x * .9, k * 2.3, 9) - .5) * 2.4
        yield d, x + max(-2, min(4 - wide, round(sway - (wide - 2) / 2))), wide, u
        if d >= n:
            return
        step = (2 if d < 14 + n * .1 else 3 if d < 32 else 4) + (noise(x * .09, d * .7, 5) > .64) - (d < 14 and noise(x * .37, k * 1.3, 15) > .72)
        d, k = n if n - d < step + 2 else d + step, k + 1


def gleam(x, n, inks, y=HORIZON):
    """The light of a lamp on the water, from its brightest ink to its dullest."""
    out = {}
    for d, left, wide, u in dashes(x, n):
        tone = 0 if u < .3 and n > 10 else 1 if u < .62 else 2
        out.update(((left + i, y + d), inks[min(2, tone + (wide > 3 and i in (0, wide - 1)))]) for i in range(wide))
    return out


# ── the lights ───────────────────────────────────────────────────────────────
def window(c, x, y, n, night):
    """One day of level n: a dim pane, or a lit one with the light it throws on the wall around it."""
    pane, amber, gold, pale, white = LAMP[night]
    side, wall = max(2, n + 1), c[x, y]
    x, y = x - (side - 1) // 2, y - (side - 1) // 2
    out = {}
    if n > 1:
        spill = blend(wall, amber, .36)
        out.update(((x + i, y + q), spill) for i in range(-1, side + 1) for q in range(-1, side + 1) if 0 <= i < side or 0 <= q < side)
    rows = [(blend(wall, pane, .42),) * 2, (gold, amber), (gold, gold, amber), (pale, pale, pale, gold), (white, white, white, pale, pale)][n]
    out.update(((x + i, y + q), ink) for q, ink in enumerate(rows) for i in range(side))
    return out


def haze(c, lamp, r):
    """The glow in the air around the red light, as pixels to lay over `c`: its colour mixed into what is there in four
    flat steps, each half as strong as the one inside it."""
    return {p: blend(c[p], FLARE, .5 ** int(math.dist(p, lamp) / r * 4)) for p in circle(*lamp, r) if p in c}


def scene(weeks, night):
    """The panel, and what moves in it."""
    c, first = {}, LAST - STEP * len(weeks)
    if night:                                                  # none lies on a seam of the sky; the faint ones are lost in the haze over the hills
        stars(c, W, 24, 30, Rng(48125834), ['#39437f', '#6068ac'])
        stars(c, W, 37, 12, Rng(217782805), ['#dfe2fb'])
    for x in range(W):                                         # a farther range
        top = 50 - 17 * math.exp(-((x - 60) / 80) ** 2) - 12 * math.exp(-((x - 400) / 50) ** 2) - 5 * noise(x * .04, 0, 9)
        c.update(((x, y), RANGE[night][y > 46]) for y in range(int(top), 60))
    hillside(c, night)
    water(c, night)
    c.update(((x, HORIZON - 1), down(RIDGE[night], .8)) for x in range(W))
    c = limit(c, 72)

    lit, busy = {}, {}
    for i, week in enumerate(weeks):
        x = first + i * STEP + 3
        for day in week['contributionDays']:
            lit.update(window(c, x, TOP + day['weekday'] * ROW + lie(x), level(day), night))
        busy[x] = sum(map(work, week['contributionDays']))
    c.update(lit)
    most = max([12, *busy.values()])                           # so that a handful of days does not flood the bay
    pane, amber, gold, pale, _ = LAMP[night]
    for x, n in busy.items():
        if n:
            c.update(gleam(x, round(3 + (REACH - 3) * (n / most) ** .6), (pale, gold, amber)))      # small weeks still show beside a great one
        else:                                                  # the dark windows of a week without work shine too, but faintly
            for d, left, wide, u in dashes(x, 3):
                c.update(((left + i, HORIZON + d), blend(DEEP[night][1], pane, .7 - .5 * u)) for i in range(wide))

    for x in range(LAST - 1, W):                               # the breakwater, and the light on its end
        for q, tone in enumerate((down(RIDGE[night], .35), *[down(WALL[night], 1)] * 3, DEEP[night][2])):
            c[x, HORIZON + 1 + q] = tone
    x, y, red = LAST + 2, HORIZON + 2 - len(LIGHT), RED[night]
    tower = {(x + i, y + q): red[ch] for q, row in enumerate(LIGHT) for i, ch in enumerate(row) if ch != '.'}
    path = gleam(x + 2, 32, (red['r'], red['r'], blend(red['r'], DEEP[night][1], .35)), HORIZON + 5)
    c.update({**tower, **path})
    lamp = x + 2.5, y + 2.5                                    # the middle of its glass
    air = {p: v for p, v in c.items() if p[1] < HORIZON and p not in lit and p not in tower}      # lit windows shine through it
    flash = {**haze(air, lamp, 12), **dict.fromkeys(path, FLARE), **{p: '#ffffff' for p, v in tower.items() if v in (red['G'], red['g'])}}
    c.update(haze(air, lamp, 6))
    return c, flash


# ── the page ─────────────────────────────────────────────────────────────────
def months(weeks):
    """The weeks in which a month begins, with its name. The calendar opens in the middle of one, which goes
    unnamed when the next begins too soon after it: a name is three weeks wide, and a fourth parts them."""
    starts = []
    for i, week in enumerate(weeks):
        for day in week['contributionDays']:
            if day['date'].endswith('-01') or not starts:
                starts.append((i, MONTHS[int(day['date'][5:7]) - 1]))
    return starts[1:] if len(starts) > 1 and starts[1][0] - starts[0][0] < 4 else starts


def date(day):
    d = datetime.date.fromisoformat(day['date'])
    return '%d %s %d' % (d.day, MONTHS[d.month - 1], d.year)


def key(c, x, y, night):
    """A long house as tall as the letters beside it, its five windows from dark to bright. Returns its far end."""
    house(c, night, x, y - 5, 9 * 5 - 1, y, 'F', .3, 0)
    for n in range(5):
        c.update(window(c, x + 3 + 9 * n, y - 4, n, night))
    return x + 9 * 5 - 1


def dusk(night):
    """The sky as markup, cut at the corners as the panel in front of it is."""
    def corner(y):
        return min(x for x, _ in frame({(x, y - AIR): '' for x in range(W)}, W, H))
    return svg.bands([(y + AIR, *row) for y, *row in sky(0, 50, SKY[night])], W, corner)


def line(s, x, y, colour, right=False, font='body'):
    c = {}
    write(c, s, font, x, y, colour, right)
    return c


def broken(px, *at):
    """A line of text in pieces, cut in the blanks that are its letters number `at`."""
    x0 = min(x for x, _ in px)
    cuts = [0, *(7 * n + 2 for n in at), FULL]
    return [{p: v for p, v in px.items() if a <= p[0] - x0 < b} for a, b in zip(cuts, cuts[1:])]


def words(weeks, total, what, since, until, active, night, foot):
    """What is printed under the picture, from the row `foot` down: the months, the total and what it counts, a
    hairline, and how to read it all. In pieces, for a phone needs them in other places: each is its pixels, its
    baseline, and there the column it starts from (None: it ends at the right edge) and its baseline under the
    picture. The months and the words of the key have no place on a phone; the two dates stand at the ends of the picture."""
    ink, soft = INK[night], SOFT[night]
    title = foot + 16 + GAP + 35
    first, second, third = (title + DROP + FIRST + i * LINE for i in range(3))
    names, hairline, sample, scale = {}, {}, {}, {}
    for i, name in months(weeks):
        x = LAST - STEP * (len(weeks) - i) + 3
        names.update(((x, foot + k), RULE[night]) for k in (2, 3, 4))
        write(names, name, 'body', x, foot + 16, soft)
    rule(hairline, title + DROP, night)
    write(scale, 'Less', 'body', HALF, third, soft)
    write(scale, 'More', 'body', key(sample, HALF + 35, third, night) + 8, third, soft)
    counted, when = broken(line(what.replace(' ', '\u2009', 1), FULL - 1, title, soft, True), what.index(' '))      # a thin space, and it starts with the column below
    start, dash, end = broken(line('%s — %s' % (since, until), HALF, first, soft), len(since), len(since) + 2)
    return [(names, foot + 16, None), (scale, third, None), (sample, third, (None, 99)), (dash, first, None),
            (start, first, (0, 12)), (end, first, (None, 12)),
            (line('{:,}'.format(total), 0, title, ink, font='title'), title, (0, 58)),
            (counted, title, (None, 44)), (when, title, (None, 58)),
            (hairline, title + DROP, (0, 70)),
            (line('A window for every day,', 0, first, ink), first, (0, 85)), (line(active, HALF, second, soft), second, (None, 85)),
            (line('a light on the water', 0, second, ink), second, (0, 99)), (line('for every week.', 0, third, ink), third, (7 * 21, 99))]


def refit(pieces, foot):
    """The type as markup. Scaled down with the picture it would be too small to read on a phone, so there it is
    set again on a page only as wide as the longest title, and all titles come out alike."""
    big, css, out = FULL / LONGEST, '', ''
    for i, (px, y, place) in enumerate(pieces):
        how = 'display:none'
        if place:
            x0, x1 = min(x for x, _ in px), max(x for x, _ in px)
            x = LONGEST - 1 - (x1 - x0) if place[0] is None else place[0]
            how = 'transform:translate(%.2fpx,%.2fpx)scale(%.4f)' % (big * (x - x0), foot + big * (place[1] - y), big)
        css += '.t%d{%s}' % (i, how)
        out += '<g class="t%d">%s</g>' % (i, svg.paths(px))
    return '<style>@media(max-width:500px){%s}</style>%s' % (css, out)


def compose(calendar, night):
    """The panel on the page and the type under it."""
    weeks, total = calendar['weeks'], calendar['totalContributions']
    days = [day for week in weeks for day in week['contributionDays']]
    active = sum(work(day) > 0 for day in days)
    active = '%d active day%s' % (active, '' if active == 1 else 's')
    what = 'Contribution%s in the last year' % ('' if total == 1 else 's')
    since, until = date(days[0]), date(days[-1])
    c, flash = scene(weeks, night)
    m = svg.Motion()
    m.over(frame(flash, W, H, 0, AIR), FLASH)
    foot = AIR + H
    under = dusk(night) + refit(words(weeks, total, what, since, until, active, night, foot), foot)
    return svg.document(W, foot + math.ceil(102 * FULL / LONGEST), '%s: %s. %s — %s, %s' % (what, '{:,}'.format(total), since, until, active),
                        frame(c, W, H, 0, AIR), m, under)


def main():
    if len(sys.argv) != 4:
        raise SystemExit(__doc__)
    login, *paths = sys.argv[1:]
    if os.environ.get('CALENDAR_JSON'):
        with open(os.environ['CALENDAR_JSON'], encoding='utf-8') as fh:
            calendar = json.load(fh)
    elif os.environ.get('GITHUB_TOKEN'):
        calendar = fetch(login, os.environ['GITHUB_TOKEN'].strip())
    else:
        raise SystemExit('Set GITHUB_TOKEN, or CALENDAR_JSON to a saved calendar.')
    if not any(week['contributionDays'] for week in calendar['weeks']):
        raise SystemExit('The calendar has no days in it.')
    pictures = [compose(calendar, night) for night in (False, True)]
    parts = [path + '.part' for path in paths]                 # both are drawn before either is written, and each appears whole
    try:
        for part, picture in zip(parts, pictures):
            os.makedirs(os.path.dirname(os.path.abspath(part)), exist_ok=True)
            with open(part, 'w', encoding='utf-8') as fh:
                fh.write(picture)
        for part, path in zip(parts, paths):
            os.replace(part, path)
    finally:
        for part in filter(os.path.isfile, parts):             # there are some left only after a failure
            os.remove(part)


if __name__ == '__main__':
    main()
