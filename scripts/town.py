#!/usr/bin/env python3
"""The last year of contributions as a small town: one plot a day, built higher on busier days.

    GITHUB_TOKEN=... python3 scripts/town.py <login> <day.svg> <night.svg>

The older half of the year stands behind the canal, the recent half in front of it, weeks
running from left to right. Run daily by .github/workflows/town.yml. Standard library only.
"""
import datetime
import json
import math
import os
import sys
import urllib.request

import people as folk
import svg
from cards import EDGE, INK, SHADE, SOFT, write
from iso import Room, limit
from lettering import advance
from pixel import Rng
from rooms import INK as INKS, crown

T = 9                                     # one plot is T by T units
HALF = 27                                 # weeks on each side of the canal
QUAY = 3 * T                              # the canal and its banks
LONG, DEEP = HALF * T, 14 * T + QUAY
W, H = 414, 268
OX, OY = 5 + 4 + DEEP, 44                 # the far corner of the town on the picture
MONTHS = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
LEVELS = ['NONE', 'FIRST_QUARTILE', 'SECOND_QUARTILE', 'THIRD_QUARTILE', 'FOURTH_QUARTILE']
TALL = [0, 5, 9, 15, 22]                  # wall height by level
SUN = (-.50, .42, .76)                    # by day it stands to the left, a little in front

QUERY = '''query($login: String!) {
  user(login: $login) { contributionsCollection { contributionCalendar {
    totalContributions
    weeks { contributionDays { date weekday contributionLevel } }
  } } }
}'''

GROUND = {'pave': ('#f4f0fc', '#2c2e62'), 'paves': ('#d5cdec', '#2c2e62'), 'lawn': ('#cdebd2', '#2a4c62'), 'lawns': ('#a7cfba', '#2a4c62'), 'blade': ('#a9d6b4', '#356072'), 'daisy': ('#ffffff', '#7d86b8'),
          'pool1': ('#f4f0fc', '#4d4473'), 'pool2': ('#f4f0fc', '#7c6282'), 'water': ('#86b4f4', '#262a66'), 'water2': ('#9dc4f8', '#30357a'), 'glint': ('#e3f1ff', '#5560a8'), 'kerb': ('#ffffff', '#4a4a86'),
          'glass': ('#8ba6e4', '#232759'), 'lit': ('#8ba6e4', '#ffdc8c'), 'lit2': ('#8ba6e4', '#ffb566'), 'dusk1': ('#e5374f', '#cf3f62'), 'dusk2': ('#e5374f', '#972b54')}
PAINT = {'wall': '#fff6e8', 'wall2': '#f7ebf3', 'door': '#a2645c', 'roof1': '#b4c4f6', 'roof2': '#7f98ec', 'roof3': '#4259c4', 'roof4': '#e5374f', 'trim': '#ffffff', 'stone': '#cfc6ea', 'red': '#e5374f'}


def fetch(login, token):
    body = json.dumps({'query': QUERY, 'variables': {'login': login}}).encode()
    url = os.environ.get('GITHUB_GRAPHQL_URL', 'https://api.github.com/graphql')
    req = urllib.request.Request(url, body, {
        'Authorization': 'bearer ' + token, 'Content-Type': 'application/json', 'User-Agent': 'contribution-town'})
    with urllib.request.urlopen(req, timeout=60) as res:
        reply = json.load(res)
    if reply.get('errors') or not (reply.get('data') or {}).get('user'):
        raise SystemExit('GitHub said: %s' % json.dumps(reply)[:500])
    return reply['data']['user']['contributionsCollection']['contributionCalendar']


def studio(w, h, ox, oy, night):
    """A stage for one piece of the town, lit like the rooms."""
    s = Room(w, h, ox, oy, night, {**INKS, **GROUND, **PAINT})
    if night:
        s.look = ('#5a5fae', (1, .82, .62), 7)
    else:
        s.sun = (SUN, [.42, .33, .20])
        s.look = ('#ebe8ff', (.9, .84, .74), 7)
    return s


def house(level, kind, night):
    """One day's building, as pixels around the far corner of its plot."""
    s, h, rng = studio(24, 52, 12, 40, night), TALL[level], Rng(level * 37 + kind * 11 + 5)
    roof, wall = 'roof%d' % level, ('wall', 'wall2')[kind % 2]
    glow = {(f, i, k): rng.pick(['lit', 'lit', 'lit2', 'glass'] if level > 1 else ['lit', 'glass']) for f in range(2) for i in range(2) for k in range(6)}

    def front(f):
        def ink(x, y, z):
            u, k = (x - 1, 0) if f == 0 else (8 - y, 0)
            if level == 1:
                return 'door' if f == 0 and 2 <= u < 4 and z < 3.4 else glow[f, 1, 0] if 5 <= u < 6.9 and 1.6 <= z < 3.8 else glow[f, 0, 0] if f and 1 <= u < 3 and 1.6 <= z < 3.8 else wall
            k = int((z - 1.4) // 3.6)
            if 0 <= (z - 1.4) % 3.6 < 2.1 and z > 1.4 and z < h - .6 and (1 <= u < 3 or 4 <= u < 6):
                return glow[f, int(u >= 4), k]
            return wall
        return ink
    s.box(1, 1, 0, 7, 7, h, wall, left=front(0), right=front(1))
    if level < 3:                                          # a gable, ridge along x or along y
        a, b, lo, up = .5, 8.5, h - .5, h + (3.2 if level == 1 else 3.8)
        g = (up - lo) / 4
        if kind % 2:
            s.hull([(a, a, lo), (b, a, lo), (a, b, lo), (b, b, lo), (a, 4.5, up), (b, 4.5, up)], [(1, 0, 0, b), (-1, 0, 0, -a), (0, 0, -1, -lo), (0, g, 1, up + 4.5 * g), (0, -g, 1, up - 4.5 * g)], lambda x, y, z, n: wall if n[0] else roof)
        else:
            s.hull([(a, a, lo), (b, a, lo), (a, b, lo), (b, b, lo), (4.5, a, up), (4.5, b, up)], [(0, 1, 0, b), (0, -1, 0, -a), (0, 0, -1, -lo), (g, 0, 1, up + 4.5 * g), (-g, 0, 1, up - 4.5 * g)], lambda x, y, z, n: wall if n[1] else roof)
        if level == 2:
            s.box(6 if kind % 2 else 2, 2, h + 1, 1.5, 1.5, 3.4, 'door', soft=True)
    elif level == 3:
        s.box(.5, .5, h, 8, 8, 1.6, roof)
        s.box(2.5 if kind % 2 else 4, 2, h + 1.6, 3, 3, 2.4, 'trim', top=roof)
    else:
        s.box(.5, .5, h, 8, 8, 1.4, 'trim')
        g = 5.5 / 4
        s.hull([(1, 1, h + 1.4), (8, 1, h + 1.4), (1, 8, h + 1.4), (8, 8, h + 1.4), (4.5, 4.5, h + 7)],
               [(g, 0, 1, h + 7 + 4.5 * g), (-g, 0, 1, h + 7 - 4.5 * g), (0, g, 1, h + 7 + 4.5 * g), (0, -g, 1, h + 7 - 4.5 * g), (0, 0, -1, -h - 1.4)], roof if not night else lambda x, y, z, n: 'dusk1' if n[1] > 0 else 'dusk2')
        s.box(4.2, 4.2, h + 6, .8, .8, 4, 'gold', soft=True)
    return {(x - 12, y - 40): c for (x, y), c in s.paint().items()}


def tree(kind, night):
    s = studio(36, 48, 18, 40, night)
    if night:                                              # the blossom keeps some light of its own
        s.look = ('#a08bc9', (1, .84, .62), 7)
    s.cyl(0, 0, 0, 1.1, 9, 'bark', cast=False)
    crown(s, 0, 0, 13, (6.2, 5.2, 7)[kind], (5, 4.6, 5.6)[kind], 5 + kind * 4, lumps=5)
    s.casts = []
    return {(x - 18, y - 40): c for (x, y), c in s.paint().items()}


def bridge(night):
    """Red rails over the canal; pixels around its far corner."""
    s = studio(60, 60, 34, 24, night)
    n = QUAY - 8
    rise = lambda t: 4.5 * math.sin(math.pi * t)
    for k in range(n):
        z = rise((k + .5) / n)
        s.box(0, 4 + k, z - 1.5, 10, 1, 1.5, 'wall2', soft=True, cast=False)
        for x in (0, 9):
            s.box(x, 4 + k, z + 2.6, 1, 1, 1, 'red', soft=True, cast=False)
            if k % 5 == 0 or k == n - 1:
                s.box(x, 4 + k, z, 1, 1, 3.6, 'red', soft=True, cast=False)
    return {(x - 34, y - 24): c for (x, y), c in s.paint().items()}


def lamp(night):
    s = studio(14, 26, 7, 22, night)
    s.box(-.5, -.5, 0, 1, 1, 9, 'j', soft=True)
    s.box(-1.5, -1.5, 9, 3, 3, 3, 'lit' if night else 'trim')
    s.box(-2, -2, 12, 4, 4, 1, 'j')
    return {(x - 7, y - 22): c for (x, y), c in s.paint().items()}


def boat(night):
    s = studio(40, 34, 14, 20, night)
    s.box(0, 0, 0, 16, 6, 2.2, 'oak2', top='oakf2', cast=False)
    s.box(4, 1, 2.2, 8, 4, 4, 'paperw', top='walnut', left=lambda x, y, z: 'lit' if int(x) % 3 else 'walnut', right='lit', cast=False)
    return {(x - 14, y - 20): c for (x, y), c in s.paint().items()}


def plots(weeks):
    """Every day as (column, row, half, level, date), older half first."""
    first = max(0, len(weeks) - HALF + 1)                  # the recent half leaves one column free
    for i, week in enumerate(weeks):
        for day in week['contributionDays']:
            half = int(i >= first)
            yield i - first if half else i + HALF - first, day['weekday'], half, LEVELS.index(day['contributionLevel']), day['date']


def spot(i, j, half):
    return i * T, j * T + half * (7 * T + QUAY)


LAMPS = [(x, y) for x in range(14, LONG, 45) for y in (7 * T + 3, 7 * T + QUAY - 3)]


def ground(days, night):
    """The slab with its lots, streets and canal, and by day the shadows of the houses."""
    s = studio(W, H, OX, OY, night)
    s.sun = None
    a, b = 7 * T, 7 * T + QUAY                             # banks of the canal
    level = {(i, j, half): k for i, j, half, k, _ in days}
    rng = Rng(5)
    tuft = {(rng.range(0, LONG), rng.range(0, DEEP)) for _ in range(1500)}

    def shaded(x, y):
        """Does a house stand between this spot and the sun?"""
        dx, dy = -SUN[0] / SUN[2], SUN[1] / SUN[2]
        for p in range(3):
            for q in range(3):
                u, w = x - p * T, y + q * T
                half = int(w >= b)
                if a <= w < b:
                    continue
                i, j = int(u // T), int((w - half * b) // T)
                k = level.get((i, j, half), 0)
                if not k:
                    continue
                x0, y0 = i * T + 1, j * T + half * b + 1
                lo, hi = max(0, (x - x0 - 7) / dx, (y0 - y) / dy), min(TALL[k] + 2, (x - x0) / dx, (y0 + 7 - y) / dy)
                if lo < hi:
                    return True
        return False

    def top(x, y, z):
        half = int(y >= b)
        v = y - half * b
        i, j = int(x // T), int(v // T)
        if a <= y < b:
            j = None
        dark = not night and shaded(x, y)
        if j is not None and 1 <= x % T < 8 and 1 <= v % T < 8 and (i, j, half) in level:
            if (int(x), int(y)) in tuft and not dark:
                return 'daisy' if (int(x) * 7 + int(y)) % 5 == 0 else 'blade'
            return 'lawns' if dark else 'lawn'
        if night:
            q = min(math.hypot(x - p, y - r) for p, r in LAMPS)
            if q < 9:
                return 'pool2' if q < 4.6 else 'pool1'
        return 'paves' if dark else 'pave'

    def water(x, y, z):
        k = math.sin(x * .23 + y * .6) + math.sin(x * .11 - y * .37 + 2) + math.sin(y * 1.3)
        return 'glint' if k > 2.1 else 'water2' if k > .9 else 'water'
    edge = lambda x, y, z: 'slab2' if z < -5 else 'slab'
    s.box(-4, -4, -7, LONG + 8, a + 8, 7, 'slab', top=top, left=lambda x, y, z: 'kerb' if z > -1 else 'stone', right=edge, soft=True)
    s.box(-4, a + 4, -7, LONG + 8, QUAY - 8, 2.5, 'water', top=water, left='water', right=lambda x, y, z: 'water2' if z > -5.5 else 'water', soft=True)
    s.box(-4, b - 4, -7, LONG + 8, 7 * T + 8, 7, 'slab', top=top, left=edge, right=edge, soft=True)
    return s.paint()


def placed(px, x, y):
    return {(x + a, y + b): c for (a, b), c in px.items()}


def at(x, y, z=0):
    return OX + x - y, OY + math.floor((x + y) / 2 - z)


def compose(calendar, night):
    weeks = calendar['weeks'][1 - 2 * HALF:]
    days = sorted(plots(weeks), key=lambda d: (d[2], d[0] + d[1], d[0]))
    base = {}
    for grow, tone in ((4, 0), (2, 1)):                    # the shadow of the slab on the page
        for x in range(-4 - grow, LONG + 4 + grow):
            for y in range(-4 - grow, DEEP + 4 + grow):
                if x > LONG - 2 or y > DEEP - 2 or x < 0 or y < 0:
                    for q in (0, 1):
                        base[OX + x - y - q, OY + 9 + (x + y) // 2] = SHADE[night][tone]
    base.update(ground(days, night))
    base = {p: c for p, c in base.items() if 0 <= p[0] < W and 0 <= p[1] < H}

    defs, uses = [], [[], []]
    for level in range(1, 5):
        for kind in range(4):
            defs.append('<g id="h%d%d">%s</g>' % (level, kind, svg.paths(limit(house(level, kind, night), 14))))
    for i, j, half, level, date in days:
        if level:
            x, y = at(*spot(i, j, half))
            uses[half].append('<use href="#h%d%d" x="%d" y="%d"/>' % (level, (int(date[8:]) * 7 + i * 3 + j) % 4, x, y))
    for k in range(3):
        defs.append('<g id="t%d">%s</g>' % (k, svg.paths(limit(tree(k, night), 12))))
    defs.append('<g id="b">%s</g><g id="l">%s</g>' % (svg.paths(limit(bridge(night), 14)), svg.paths(lamp(night))))
    rng, quay = Rng(3), [[], []]
    a, b = 7 * T, 7 * T + QUAY
    spans = (62, 170)                                      # where the bridges cross
    for side, y in ((0, a + 1), (1, b - 1)):               # blossom behind the water, a tree here and there before it
        x = 5 + side * 20
        while x < LONG:
            if all(not s - 5 < x < s + 15 for s in spans) and all(abs(x - p) > 5 for p, _ in LAMPS):
                quay[side].append((x, '<use href="#t%d" x="%d" y="%d"/>' % (rng.range(0, 2), *at(x, y))))
            x += rng.range(11, 14) if not side else rng.range(30, 40)
    for x, y in LAMPS:
        quay[int(y > a + QUAY / 2)].append((x, '<use href="#l" x="%d" y="%d"/>' % at(x, y)))
    quay = [''.join(u for _, u in sorted(q)) for q in quay]

    # a boat goes down the canal, under both bridges
    steps = (LONG + 40) // 2
    x0, y0 = at(-30, a + 10, -5)
    css = '.o{animation:o %ds steps(%d) -30s infinite}@keyframes o{to{transform:translate(%dpx,%dpx)}}' % (steps * .5, steps, steps * 2, steps)
    ferry = '<clipPath id="c"><path d="M%d %dl%d %dv40l-%d-%dz"/></clipPath><g clip-path="url(#c)"><g transform="translate(%d %d)"><g class="o">%s</g></g></g>' % (
        *at(-4, a + 4, 12), LONG + 8, (LONG + 8) // 2, LONG + 8, (LONG + 8) // 2, x0, y0, svg.paths(limit(boat(night), 12)))
    bridges = ''.join('<use href="#b" x="%d" y="%d"/>' % at(x, a) for x in spans)

    # she lives at the end of the last street, where tomorrow will be built
    x, y = spot(HALF - 1, 3, 1)
    s = studio(60, 50, 34, 42, night)
    s.sprite(0, 0, 0, folk.GIRL)
    s.sprite(-8, 10, 0, folk.CAT_SIT, swap=folk.GINGER)
    if night:
        s.lamp(20, 10, 30, 80, '#ffd09a', 1.6, 0)
    hx, hy = at(x + 6, y + 2)
    c = placed(limit({(a - 34, b - 42): v for (a, b), v in s.paint().items()}, 26), hx, hy)

    total = '{:,}'.format(calendar['totalContributions'])
    right = W - EDGE - 1
    write(c, total, 'title', right - sum(advance(k, 'title') for k in total), 24, INK[night])
    write(c, 'contributions', 'body', right, 40, SOFT[night], True)
    write(c, 'in the last year', 'body', right, 53, SOFT[night], True)
    seen = None
    for i, week in enumerate(weeks):                       # each month is named where it begins
        day = datetime.date.fromisoformat(week['contributionDays'][0]['date'])
        if day.month != seen:
            col, _, half, _, _ = next(d for d in days if d[4] == week['contributionDays'][0]['date'])
            if (seen or day.day <= 14) and col < HALF - 2:
                if half:
                    px, py = at(col * T, DEEP + 4)
                    write(c, MONTHS[day.month - 1], 'body', max(1, px - 13), py + 27, SOFT[night])
                else:
                    px, py = at(col * T, -4)
                    write(c, MONTHS[day.month - 1], 'body', px + 2, py - 28, SOFT[night])
            seen = day.month
    x, y = EDGE, H - 12
    write(c, 'less', 'body', x, y, SOFT[night])
    x += 44
    key = ''
    for level in range(1, 5):
        key += '<use href="#h%d1" x="%d" y="%d"/>' % (level, x, y - 8)
        x += 20
    write(c, 'more', 'body', x - 4, y, SOFT[night])
    over = '<defs>%s</defs>' % ''.join(defs) + ''.join(uses[0]) + quay[0] + ferry + bridges + quay[1] + ''.join(uses[1]) + key + svg.paths(c)
    return svg.document(W, H, total + ' contributions in the last year', base, None, over=over, css=css)


def main():
    login, day, night = sys.argv[1:]
    calendar = fetch(login, os.environ['GITHUB_TOKEN'])
    for path, dark in ((day, False), (night, True)):
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        with open(path, 'w', encoding='utf-8') as fh:
            fh.write(compose(calendar, dark))


if __name__ == '__main__':
    main()
