"""The printed side of the page: how a still is cropped, and the type set beneath it.

One grid carries everything. A full picture is 414 wide, the type under it falls into halves, and three
small stills share its width with gutters of 6. Type starts where its picture starts. There are three
sizes: titles 35 high, names 20, text 8. Names are printed in ink and what is said of them in soft; red
is a way on. Only the stills have a ground of their own, so the page may have any colour.

A row is several pictures that touch. Where they do not fit side by side, as on a phone, they fall under
one another on the same left edge, and the narrow ones are scaled down less and stay readable.
"""
import stills
from lettering import pixels
from svg import Motion, document

INK, SOFT, RULE, MARK = ('#1e1e49', '#f4efff'), ('#625b8c', '#a9a1d3'), ('#d5cfe9', '#3f3e70'), ('#e0254b', '#ff6f8c')
FULL, HALF = 414, 207
PANEL, GUTTER = 134, 6                    # the three small stills
VALUE = 84                                # where the second column of a table starts
AIR, FOOT = 12, 8                         # clear rows that open every section, and that close it
GAP, DROP, FIRST, LINE = 14, 16, 16, 14   # still to title, title to hairline, hairline to text, line to line
CORNER, SMALL = (7, 5, 3, 2, 2, 1, 1), (4, 2, 1, 1)
ARROW = {'title': (7, 13, 4, 2, 13), 'head': (4, 7, 2, 1, 7)}     # clear of the word, length, half the head, stroke, height

# a still, a title and its state, then what there is to say about it in two tables
FLAGSHIPS = {
    'clappaw': (stills.sea_wall, 'ClapPaw', 'Private, in development', (
        [('Pet AI agent',), ('Memory', '3-tier'), ('Tools', 'deterministic'), ('Guardrails', 'medical'), ('Evals', 'in a loop')],
        [('FastAPI',), ('Postgres',), ('Flutter',)])),
    'shopify': (stills.wires, 'Shopify Apps', '0→1 products', (
        [('Discoverly', 'GEO'), ('MaxProof', 'shoppable video')],
        [('ShipLedger', '3PL'), ('StockSteer', 'inventory')])),
}
VIEWS = {
    'meeting': (stills.through_blossom, ('Local diarization', '+ RAG')),
    'bid': (stills.the_light, ('LangGraph', 'proposal agent')),
    'flow-kit': (stills.homeward, ('Multi-agent', 'workflow')),
}
TOOLS = [('TypeScript', 'Python'), ('PyTorch', 'MLX')], [('LangGraph', 'FastAPI'), ('Postgres', 'Flutter')]
LINKS = {'x': ('@JahsehLiu', 'on X'), 'repositories': ('All repositories', 'on GitHub')}


def frame(c, w, h, x0=0, y0=0, cut=CORNER):
    """A still cropped to w by h, its corners rounded by whole pixels, set at (x0, y0)."""
    out = {}
    for (x, y), v in c.items():
        if 0 <= y < h:
            k = min(y, h - 1 - y)
            n = cut[k] if k < len(cut) else 0
            if n <= x < w - n:
                out[x + x0, y + y0] = v
    return out


def framed(still, w, h, cut, night):
    """A still under the air that opens its section, and what moves in it."""
    c, moves = still(night)
    m = Motion()
    for px, cues in moves:
        m.over(frame(px, w, h, 0, AIR, cut), cues)
    return frame(c, w, h, 0, AIR, cut), m


def ink(s, font):
    """How wide a line is from its first column of ink to its last."""
    xs = [x for x, _ in pixels(s, font, 0, 0)]
    return max(xs) - min(xs) + 1


def write(c, s, font, x, y, colour, right=False):
    """Set a line on the baseline y, its first or its last column of ink at x."""
    line = pixels(s, font, 0, y)
    x -= (max if right else min)(p[0] for p in line)
    c.update(((px + x, py), colour) for px, py in line)


def way_on(c, s, font, y, night):
    """A name that opens something, at the left edge on the baseline y, and the arrow after it."""
    write(c, s, font, 0, y, INK[night])
    clear, long, head, stroke, high = ARROW[font]
    tip = ink(s, font) + clear + long - 1
    for t in range(stroke):
        c.update(((tip - i, y - high + t), MARK[night]) for i in range(long))
        for k in range(1, head + 1):
            c[tip - k - t, y - high - k] = c[tip - k - t, y - high + stroke - 1 + k] = MARK[night]


def rule(c, y, night, w=FULL):
    c.update(((x, y), RULE[night]) for x in range(w))


def table(c, lines, y, night, tones=(INK, SOFT)):
    for i, line in enumerate(lines):
        for x, s, tone in zip((0, VALUE), line, tones):
            write(c, s, 'body', x, y + i * LINE, tone[night])


def flagship(name, night):
    still, text = FLAGSHIPS[name][:2]
    c, m = framed(still, FULL, stills.H, CORNER, night)
    return document(FULL, AIR + stills.H, text, c, m)


# A title is a picture of its own beside its state, so that a phone scales it down by less than the still: one
# 390 CSS pixels wide leaves a picture 358 at most. The state is as wide as its words; the title has the rest.
# README.md gives both widths and says the words again: change them there too.
HEADING = GAP + 35 + DROP
ROOM = {name: FULL - ink(note, 'body') for name, (_, _, note, _) in FLAGSHIPS.items()}
LONGEST = max(ink(text, 'title') for _, text, _, _ in FLAGSHIPS.values()) + sum(ARROW['title'][:2])
SET = max(LONGEST, max(ROOM.values()) * (GAP + 35 + 12) / HEADING)      # beside a short state the feet of p and y, 12 deep, decide


def title(name, night):
    """Shown narrower than drawn, both titles are set as if their pictures were SET wide, and come out alike:
    40 CSS pixels high on that phone, like the names of the small stills, or less beside a short state."""
    text, w = FLAGSHIPS[name][1], ROOM[name]
    c = {}
    way_on(c, text, 'title', GAP + 35, night)
    return document(w, HEADING, text, c, narrow=w / SET)


def state(name, night):
    """At the far end of the title's line, or under the title where the line is too short. There the title's own
    picture leaves the less room the wider it is, and clear rows above the state make it up to 14 on that phone."""
    text, w = FLAGSHIPS[name][2], FULL - ROOM[name]
    top = max(0, round(14 - 358 / 2 * (HEADING / ROOM[name] - (GAP + 35) / SET)))
    c = {}
    write(c, text, 'body', 0, top + 8, SOFT[night])
    return document(w, top + 8 + DROP, text, c)


def column(name, k, night):
    """One of the two tables under a flagship, and its half of the hairline."""
    _, text, _, tables = FLAGSHIPS[name]
    c = {}
    rule(c, 0, night, HALF)
    table(c, tables[k], FIRST, night)
    return document(HALF, FIRST + LINE * (len(tables[k]) - 1) + FOOT, '%s, part %d' % (text, k + 1), c)


def caption(c, name, lines, y, night):
    """A name that opens something and, in soft, what it is. Returns the row under it all."""
    way_on(c, name, 'head', y, night)
    table(c, [(line,) for line in lines], y + 18, night, (SOFT,))
    return y + 18 + LINE * (len(lines) - 1) + FOOT


def view(name, night):
    """One of three small stills that stand side by side under one sky. The gutter belongs to the one before it."""
    still, lines = VIEWS[name]
    c, m = framed(still, PANEL, stills.SMALL_H, SMALL, night)
    h = caption(c, name, lines, AIR + stills.SMALL_H + 11 + 20, night)
    return document(PANEL + (GUTTER if name != list(VIEWS)[-1] else 0), h, name, c, m)


def stack(k, night):
    """One half of the tools, in the columns of the tables above. Only the first half has the air over it, and they
    stand on one line, so that on a phone the second closes up to the first."""
    c, top = {}, 0 if k else AIR
    rule(c, top, night, HALF)
    table(c, TOOLS[k], top + FIRST, night, (INK, INK))
    return document(HALF, top + FIRST + LINE + FOOT, 'Stack, part %d' % (k + 1), c)


def link(name, night):
    """A way out, close under the tools."""
    c = {}
    h = caption(c, LINKS[name][0], LINKS[name][1:], FOOT + 20, night)
    return document(HALF, h, ' '.join(LINKS[name]), c)
