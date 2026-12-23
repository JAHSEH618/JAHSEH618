"""Cherry blossom, boughs and petals, grown from a few parameters."""
import math

from pixel import dither, edge, ellipse, poly, spline, stroke

# Outline of one petal: angle from its axis (degrees) -> share of the radius.
# The dip at zero is the notch that makes it a cherry petal.
PETAL = [(0, .84), (4, .90), (10, 1.0), (19, .98), (26, .86), (31, .66), (36, .36)]


def _rim(a):
    for (a0, r0), (a1, r1) in zip(PETAL, PETAL[1:]):
        if a <= a1:
            return r0 + (r1 - r0) * (a - a0) / (a1 - a0)
    return PETAL[-1][1]


def blossom(c, cx, cy, R, turn=0.0, squash=1.0, lean=0.0, shade=False):
    """A five-petal flower. `squash` < 1 turns it away along the `lean` angle."""
    cos, sin = math.cos(lean), math.sin(lean)
    body, tone = set(), {}
    span = int(R + 2)
    for y in range(-span, span + 1):
        for x in range(-span, span + 1):
            u, v = x * cos + y * sin, (-x * sin + y * cos) / squash
            r = math.hypot(u, v) / R
            a = math.degrees(math.atan2(v, u) - turn) % 72
            a = min(a, 72 - a)
            if r > _rim(a):
                continue
            p = (int(round(cx + x)), int(round(cy + y)))
            body.add(p)
            if r < .17:
                t = 'K'
            elif r < .27 or (r < .40 and a < 7):
                t = 'k'
            elif r < .56 - a * .010 or (a > 31 and r < .52):
                t = 'P'
            elif r < .70 - a * .010 or shade:
                t = 'p'
            else:
                t = 'w'
            tone[p] = t
    for p, t in tone.items():
        c.fill({p}, t)
    rim = edge(body)
    for x, y in rim:
        lit = (x - cx) * .5 + (y - cy) < -R * .15
        c.fill({(x, y)}, 'P' if lit else 'k')
    # shadowed side of the rim
    c.fill({(x, y) for x, y in rim if (x - cx) * .5 + (y - cy) > R * .62}, 'K')
    # stamens
    if R >= 7:
        for k in range(10):
            a = turn + math.radians(36 * k + 18)
            for rr, ch in ((.36, 'K'), (.45, 'K' if k % 2 else 'o')):
                if rr > .4 and R < 11:
                    continue
                u, v = R * rr * math.cos(a), R * rr * math.sin(a) * squash
                c.fill({(int(round(cx + u * cos - v * sin)), int(round(cy + u * sin + v * cos)))}, ch)
        c.fill({(int(round(cx)), int(round(cy)))}, 'l')
    return body


BUD = ['..KK.', '.KkPK', '.kPpP', '.kPpP', '.lkP.', '..l..']
HALF = ['..PP..PP..', '.PwwPPwwP.', 'PwwwppwwwP', 'PwppPPppwk', '.kPPkkPPk.', '..lkKKkl..', '...lKKl...', '....ll....']
# Petals close to the viewer.
NEAR = [
    ['....pPP..', '..pwwpPk.', '.pwwppPkk', 'pwwpPPkkK', 'PwpPPkkK.', '.PPkkKK..', '..kKK....'],
    ['..PP...', '.pwpPP.', 'pwwpPPk', 'PwpPPkK', '.PPkkK.', '..kKK..'],
    ['....pP', '..pwpP', '.pwpPk', 'pwpPkK', 'PPPkK.', '.kKK..'],
    ['.pPPPk..', 'pwwpPPkk', '.PPPkkKK', '...kKK..'],
]
PETALS = [  # single petals seen at different turns
    ['.pP.', 'pwPk', 'PPk.'], ['..pP', '.pPk', 'pPk.', 'Pk..'], ['pP.', 'PPk', '.kK'], ['pPPk', '.kk.'], ['.p', 'pP', 'Pk'],
    ['pP', 'Pk'], ['.P', 'Pk'], ['Pk']]


def bough(c, pts, w0, w1):
    """Tapering branch: lit on top, dark below, with a few rings of bark."""
    path = spline(pts, False, 14)
    n = len(path)
    under, core, lit = set(), set(), set()
    for i, (x, y) in enumerate(path):
        w = w0 + (w1 - w0) * i / (n - 1)
        wob = .35 * math.sin(i * .9) if w > 2.2 else 0
        d = ellipse(x, y, max(.8, w / 2 + wob))
        core |= d
        under |= {(a, b) for a, b in d if b - y > w * .16}
        lit |= {(a, b) for a, b in d if b - y < -w * .24}
    c.fill(core, 'n')
    c.fill(under, 'N')
    if w0 > 2.5:
        c.fill({(x, y) for x, y in lit if dither(x * 3, y) < .62}, 'm')
    c.fill(edge(core, ((0, 1), (1, 0))), 'N')
    return core


def leaf(c, x, y, ln, ang, wide=.34):
    """The young bronze leaf that opens beside the flowers."""
    cos, sin = math.cos(ang), math.sin(ang)
    side = [(t, wide * math.sin(math.pi * t ** .8)) for t in [i / 10 for i in range(11)]]
    at = lambda u, v: (x + ln * (u * cos - v * sin), y + ln * (u * sin + v * cos))
    m = poly([at(u, v) for u, v in side] + [at(u, -v) for u, v in reversed(side)])
    c.fill(m, 'n')
    c.fill(poly([at(u, 0) for u, _ in side] + [at(u, -v) for u, v in reversed(side)]), 'm', m)
    for k in (.26, .46, .66):
        c.fill(stroke([at(k, 0), at(k + .15, -wide * .6)], False), 'n', m)
        c.fill(stroke([at(k, 0), at(k + .15, wide * .6)], False), 'N', m)
    c.fill(stroke([at(0, 0), at(.96, 0)], False), 'N', m)
    return m
