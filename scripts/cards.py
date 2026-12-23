"""Sets each room on the page: its shadow, its name, and what the project is."""
import lanterns
import rooms
from iso import lab, limit
from lettering import advance, pixels
from svg import Motion

# page colours, light and dark
INK, SOFT, RULE, MARK = ('#1e1e49', '#f4efff'), ('#625b8c', '#a9a1d3'), ('#dcd6ee', '#2f2e55'), ('#c8265a', '#ff9dbb')
SHADE = (('#f3f0fa', '#e6e1f3'), ('#0a0d14', '#06080e'))
EDGE = 9                                  # left margin shared by every card


def write(c, s, font, x, y, colour, right=False):
    """One line of text; y is the baseline. A dot between words takes less room than a letter."""
    parts = s.split(' · ')
    gap = 9
    total = sum(sum(advance(k, font) for k in p) for p in parts) + gap * (len(parts) - 1)
    if right:
        x -= total - (1 if font == 'body' else 0)
    for i, p in enumerate(parts):
        if i:
            for q in ((x + 3, y - 4), (x + 4, y - 4), (x + 3, y - 3), (x + 4, y - 3)):
                c[q] = colour
            x += gap
        for q in pixels(p, font, x, y):
            c[q] = colour
        x += sum(advance(k, font) for k in p)
    return x


def rule(c, x0, x1, y, colour):
    for x in range(x0, x1):
        c[x, y] = colour


def shadow(c, cx, cy, half, night):
    """The dark on the page under a square base whose lowest corner is at (cx, cy)."""
    for grow, tone in ((4, 0), (2, 1)):
        h = half + grow
        for x in range(cx - 2 * h, cx + 2 * h):
            k = h - abs(x + .5 - cx) / 2
            for y in range(int(cy - half - k + 1), int(cy - half + k + 1)):
                c[x, y] = SHADE[night][tone]


BLINK = (1, [(0, 4.6), (1, .16), (0, 2.9), (1, .16)], 1)
TAILS = (2, [(0, 2.2), (1, .5), (0, .5), (1, .5), (0, 3.4)], 0)
TURNS = [(3 + k, [(int(k == j), 1.5) for j in range(3)] + [(0, 2.5)], 0) for k in range(3)]
STEPS = [(3 + k, [(int(k == j - 1), .55) for j in range(4)], 0) for k in range(3)]


SKIN = ('b', 'c', 'd', '9')               # thinned out apart from the rest, or faces turn the grey of the walls


def staged(room, night, colours, dx=0, dy=0, acts=(BLINK, TAILS)):
    """A room as pixels plus the poses laid over it: her blink, the cats' tails."""
    first = room(night)
    still = first.paint()
    skin = {p: still.pop(p) for p, hit in first.hits.items() if hit[2] in SKIN}
    still = {**limit(still, colours), **limit(skin, 6)}
    names = {c: lab(c) for c in sorted(set(still.values()))}
    near = lambda c: min(names, key=lambda n: (sum((a - b) ** 2 for a, b in zip(names[n], lab(c))), n))
    motion = Motion()
    for pose, cues, delay in acts:
        take = room(night, pose)
        changed = {(x + dx, y + dy): near(c) for (x, y), c in take.paint(first.changed(take)).items()}
        if changed:
            motion.over(changed, cues, delay)
    return {(x + dx, y + dy): c for (x, y), c in still.items()}, motion


TEXT = {
    'clappaw': (rooms.clappaw, 'ClapPaw', ('PRIVATE', 'IN DEV'), ['Pet AI agent with 3-tier', 'memory, deterministic', 'tools, medical guardrails', 'and an eval loop.'], 'FastAPI · Postgres · Flutter'),
    'shopify': (rooms.shopify, 'Shopify Apps', ('0→1', 'PRODUCTS'), rooms.APPS, None),
    'meeting': (rooms.meeting, 'meeting', None, ['local diarization', '+ RAG'], None),
    'bid': (rooms.bid, 'bid', None, ['LangGraph', 'proposal agent'], None),
    'flow-kit': (rooms.flow_kit, 'flow-kit', None, ['multi-agent', 'workflow'], None),
}


def icon(c, x, y, ink, name, night):
    """A 9x9 app icon."""
    col = rooms.INK[ink]
    small = {'compass': ['...#...', '...#...', '..###..', '###.###', '..###..', '...#...', '...#...'], 'play': ['.......', '..#....', '..###..', '..####.', '..###..', '..#....', '.......'],
             'parcel': ['.......', '.##.##.', '.......', '.#####.', '.#####.', '.#####.', '.......'], 'wheel': ['...#...', '.#.#.#.', '..###..', '###.###', '..###..', '.#.#.#.', '...#...']}[name]
    for j in range(9):
        for i in range(9):
            if (i in (0, 8)) and (j in (0, 8)):
                continue
            on = 1 <= i < 8 and 1 <= j < 8 and small[j - 1][i - 1] == '#'
            c[x + i, y + j] = '#ffffff' if on else col


def project(name, night):
    """A room over its caption. Returns (width, height, pixels, motion)."""
    room, title, tag, body, foot = TEXT[name]
    big = tag is not None
    W, side = (207, 90) if big else (138, 56)
    walls, cx = (60, 103) if big else (46, 69)
    top = 2
    base = top + 4 + walls + side + 7                     # the lowest corner of the slab
    still, motion = staged(room, night, 60 if big else 52, acts={'meeting': (BLINK, *TURNS), 'flow-kit': (TAILS, *STEPS)}.get(name, (BLINK, TAILS)))
    c = {}
    shadow(c, cx, base + 2, side // 2 + 4, night)
    c.update(still)
    right = W - EDGE - 1
    y = base + (34 if big else 27)
    write(c, title, 'title' if big else 'head', EDGE - 1, y, INK[night])
    if tag:                                               # one word in each corner beside the slab
        write(c, tag[0], 'body', EDGE, base + 1, MARK[night])
        write(c, tag[1], 'body', right, base + 1, SOFT[night], True)
    y += 9 if big else 8
    rule(c, EDGE, right, y, RULE[night])
    y += 17 if big else 16
    for k, line in enumerate(body):
        if isinstance(line, tuple):
            app, what, ink, mark = line
            icon(c, EDGE, y - 9, ink, mark, night)
            write(c, app, 'body', EDGE + 14, y, INK[night])
            write(c, what, 'body', right, y, SOFT[night], True)
        else:
            write(c, line, 'body', EDGE, y, SOFT[night])
        y += 13
    if foot:
        write(c, foot, 'body', EDGE, y + 3, INK[night])
        y += 16
    return W, y - 13 + 10, c, motion


LINKS = {'repositories': (rooms.repositories, ['All', 'repositories']), 'x': (rooms.x, ['@JahsehLiu'])}


def link(name, night):
    """A small scene with where it leads written beside it."""
    room, words = LINKS[name]
    W, H = 207, 100
    still, motion = staged(room, night, 44, 3, 1)
    c = {}
    shadow(c, 41, 1 + 60 + 16 + 5 + 2, 20, night)
    c.update(still)
    x, right = 81, W - EDGE - 1
    y = 60 - 9 * (len(words) - 1)
    for w in words:
        write(c, w, 'head', x - 1, y, INK[night])
        y += 19
    y -= 11
    rule(c, x, right, y, RULE[night])
    for k in range(4):                                     # the rule ends in an arrow
        c[right - 1 - k, y - k] = c[right - 1 - k, y + k] = MARK[night]
        c[right - 1 - k, y] = MARK[night]
    return W, H, c, motion


# ── the stack ────────────────────────────────────────────────────────────────
TOOLS = [['TypeScript', 'Python', 'LangGraph', 'FastAPI'], ['PyTorch', 'MLX', 'Postgres', 'Flutter']]


def stack(k, night):
    """Paper lanterns in two columns, the name of the tool beside each; the long names come first."""
    W, H, step = 207, 104, 48
    c, at = {}, [((EDGE, 118)[i % 2], 6 + (i // 2) * step) for i in range(4)]
    if night:
        for x, y in at:
            c.update({(x + px, y + py): col for (px, py), col in lanterns.glow(12, 17).items() if 0 <= x + px < W and 0 <= y + py < H})
    for (x, y), tool in zip(at, TOOLS[k]):
        c.update({(x + px, y + py): col for (px, py), col in lanterns.lantern(tool, night).items()})
        write(c, tool, 'body', x + lanterns.W + 5, y + 21, INK[night])
    return W, H, c, Motion()
