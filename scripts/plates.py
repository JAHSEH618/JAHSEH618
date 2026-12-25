"""The printed side of the page: how a still is cropped, and the type set beneath it.

One grid carries everything. A full picture is 414 wide, the type under it falls into halves, and three
small stills share its width with gutters of 6. Type starts where its picture starts. There are three
sizes: titles 35 high, names 20, text 8. Names are printed in ink and what is said of them in soft; red
is a way on. Only the stills have a ground of their own, so the page may have any colour.

A row is several pictures that touch, and it shrinks with the page as one. On a phone they stand under one another
on the same left edge, and a half is as wide as the page: names and text come out twice as large against the
stills, and stay readable. What has to be drawn otherwise for that has a second cut.
"""
import stills
from lettering import pixels
from svg import INK, MARK, RULE, SOFT, Motion, document, printed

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
LISTS = 'shopify', 'stack'                # where both tables are one list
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


def plate(w, h, words, c):
    """A picture that is nothing but type."""
    return document(w, h, words, {}, under=printed(c))


def flagship(name, night):
    still, text = FLAGSHIPS[name][:2]
    c, m = framed(still, FULL, stills.H, CORNER, night)
    return document(FULL, AIR + stills.H, text, c, m)


# A title is a picture of its own beside its state, so that on a phone the state can stand under it. The state is as wide
# as its words; the title has the rest.
ROOM = {name: FULL - ink(note, 'body') for name, (_, _, note, _) in FLAGSHIPS.items()}
LONGEST = max(ink(text, 'title') for _, text, _, _ in FLAGSHIPS.values()) + sum(ARROW['title'][:2])


def title(name, night, phone=False):
    """The cut for phones is as wide as the longest title and fills the page, so both titles come out alike and as large as
    they can be. The clear rows under it make one GAP in the scale of the state that follows."""
    text, c = FLAGSHIPS[name][1], {}
    way_on(c, text, 'title', GAP + 35, night)
    w, foot = (LONGEST, round(GAP * LONGEST / HALF)) if phone else (ROOM[name], DROP)
    return plate(w, GAP + 35 + foot, text, c)


def state(name, night):
    """At the far end of the title's line."""
    text, c = FLAGSHIPS[name][2], {}
    write(c, text, 'body', 0, 8, SOFT[night])
    return plate(FULL - ROOM[name], 8 + DROP, text, c)


def half(name, k, night, phone=False):
    """One of two tables that stand side by side, and its half of the hairline. On a phone the second stands under the
    first. A list has cuts for that: the second half without the hairline, the first with so little room under it that
    the lines keep their step."""
    if name == 'stack':
        lines, tones, air = TOOLS[k], (INK, INK), AIR
        words = ('Stack: %s,', '%s.')[k] % ', '.join(tool for line in lines for tool in line)
    else:
        lines, tones, air = FLAGSHIPS[name][3][k], (INK, SOFT), 0
        words = ' '.join(': '.join(line) + '.' for line in lines)
    c, y, foot = {}, 8, FOOT
    if not (phone and k):
        rule(c, air, night, HALF)
        y = air + FIRST
    if phone and not k:
        foot = LINE - 8
    table(c, lines, y, night, tones)
    return plate(HALF, y + LINE * (len(lines) - 1) + foot, words, c)


def caption(c, name, lines, y, night):
    """A name that opens something and, in soft, what it is. Returns the row under it all."""
    way_on(c, name, 'head', y, night)
    table(c, [(line,) for line in lines], y + 18, night, (SOFT,))
    return y + 18 + LINE * (len(lines) - 1) + FOOT


def view(name, night):
    """One of three small stills that stand side by side under one sky. The gutter belongs to the one before it."""
    still, lines = VIEWS[name]
    c, m = framed(still, PANEL, stills.SMALL_H, SMALL, night)
    text = {}
    h = caption(text, name, lines, AIR + stills.SMALL_H + 11 + 20, night)
    w = PANEL + (GUTTER if name != list(VIEWS)[-1] else 0)
    return document(w, h, '%s: %s' % (name, ' '.join(lines)), c, m, printed(text))


def link(name, night):
    """A way out, close under the tools."""
    c = {}
    h = caption(c, LINKS[name][0], LINKS[name][1:], FOOT + 20, night)
    return plate(HALF, h, ' '.join(LINKS[name]), c)
