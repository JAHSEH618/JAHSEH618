"""Writes pixel pictures as SVG: flat outlines, plus stepped CSS animation.

A picture is a dict {(x, y): '#rrggbb'}. Shapes are stacked: a shape is drawn without
holes and whatever sits inside it is drawn on top, so every border is written once.
Nothing is tweened. Parts swap whole frames and petals move in whole pixels, and with
reduced motion only the still remains.
"""
from html import escape

from pixel import outline

PX = 2                                   # CSS pixels per art pixel at the README's own width

# What is printed on the page's own ground, by day and by night: names, what is said of them, hairlines, a way on.
INKS = INK, SOFT, RULE, MARK = ('#1e1e49', '#f4efff'), ('#625b8c', '#a9a1d3'), ('#d5cfe9', '#3f3e70'), ('#e0254b', '#ff6f8c')

# A <picture> follows the reader's system. Where GitHub is set to the other theme, the ground under the type is the other
# one too, and the type takes the inks for it: inside a picture this query answers for the page around it. In WebKit,
# which alone knows -webkit-nbsp-mode, it answers for the system, so there it is left out.
OTHER_GROUND = '<style>@supports not (-webkit-nbsp-mode:space){%s}</style>' % ''.join(
    '@media(prefers-color-scheme:%s){%s}' % (scheme, ''.join('[class^=t] [fill="%s"]{fill:%s}' % (ink[not k], ink[k]) for ink in INKS))
    for k, scheme in enumerate(('light', 'dark')))


def num(v):
    s = ('%.2f' % v).rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s


def shapes(px):
    """Connected areas of one colour as (colour, pixels, the same with holes filled), biggest first."""
    seen, out = set(), []
    for start in sorted(px):
        if start in seen:
            continue
        col, body, todo = px[start], {start}, [start]
        seen.add(start)
        while todo:
            x, y = todo.pop()
            for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if q not in seen and px.get(q) == col:
                    seen.add(q)
                    body.add(q)
                    todo.append(q)
        out.append((col, body, filled(body, px)))
    out.sort(key=lambda s: (-len(s[2]), s[0], min(s[1])))
    return out


def filled(body, px):
    """`body` with its holes, unless the page shows through them."""
    if len(body) < 8:
        return body
    xs, ys = [p[0] for p in body], [p[1] for p in body]
    x0, x1, y0, y1 = min(xs) - 1, max(xs) + 1, min(ys) - 1, max(ys) + 1
    if (x1 - x0 - 1) * (y1 - y0 - 1) == len(body):
        return body
    out = {(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1) if x in (x0, x1) or y in (y0, y1) or (x, y) not in px}
    todo = list(out)
    while todo:
        x, y = todo.pop()
        for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if x0 < q[0] < x1 and y0 < q[1] < y1 and q not in out and q not in body:
                out.add(q)
                todo.append(q)
    return {(x, y) for y in range(y0 + 1, y1) for x in range(x0 + 1, x1) if (x, y) not in out}


def paths(px):
    """The picture as <path> elements, outer shapes first."""
    depth, levels = {}, []
    for col, body, whole in shapes(px):
        k = depth.get(next(iter(body)), -1) + 1
        for p in whole:
            depth[p] = k
        while len(levels) <= k:
            levels.append({})
        levels[k].setdefault(col, set()).update(whole)
    return ''.join('<path fill="%s" d="%s"/>' % (short(col), outline(level[col]).replace(' -', '-')) for level in levels for col in sorted(level))


def short(c):
    return '#' + c[1::2] if c[1] == c[2] and c[3] == c[4] and c[5] == c[6] else c


def bands(rows, w, inset=lambda y: 0):
    """Dithered rows [(y, ground colour, dots colour, which of four columns are dots)] as dashed lines.
    `inset(y)` holds a row back from both sides, to round the corners of a panel."""
    grounds, dots = [], {}
    for y, a, b, cols in rows:
        n = inset(y)
        if grounds and grounds[-1][2:] == [a, n]:
            grounds[-1][1] = y + 1
        else:
            grounds.append([y, y + 1, a, n])
        if cols:
            first = next(i for i in cols if (i - 1) % 4 not in cols)
            run = 1
            while (first + run) % 4 in cols:
                run += 1
            dash = '1 1' if len(cols) == 2 and run == 1 else '%d %d' % (run, 4 - run)
            x = first - 4
            while x + run <= n:
                x += 2 if dash == '1 1' else 4
            dots.setdefault((b, dash), []).append('M%d %sH%d' % (x, y + .5, w - n))
    out = ''.join('<path fill="%s" d="M%d %dh%dv%dh-%dz"/>' % (c, n, a, w - 2 * n, b - a, w - 2 * n) for a, b, c, n in grounds)
    for (c, dash), d in sorted(dots.items()):
        out += '<path stroke="%s" stroke-dasharray="%s" d="%s"/>' % (c, dash, ''.join(d))
    return out


class Motion:
    """Collects the CSS and markup of everything that moves."""

    def __init__(self):
        self.css, self.body, self.names = [], [], {}

    def over(self, px, cues, delay=0):
        """Lay a picture over the still for part of the time: `cues` lists (shown or not, seconds)."""
        total, key = sum(s for _, s in cues), 'k%d' % len(self.names)
        self.names[key] = True
        stops, t, last = [], 0, None
        for on, s in cues:
            if on != last:
                stops.append('%s%%{opacity:%d}' % (num(100 * t / total), on))
            last, t = on, t + s
        self.css.append('@keyframes %s{%s}' % (key, ''.join(stops)))
        self.body.append('<g class="z" style="animation:%s %ss step-end -%ss infinite">%s</g>' % (key, num(total), num(delay), paths(px)))

    def path(self, px, stops, seconds, delay=0, rest=(0, 0)):
        """Carry a picture along [(share of the time, dx, dy, shown)] in whole pixels, one step at a time."""
        key = 'k%d' % len(self.names)
        self.names[key] = True
        self.css.append('@keyframes %s{%s}' % (key, ''.join('%s%%{transform:translate(%dpx,%dpx);opacity:%d}' % (num(100 * t), x, y, on) for t, x, y, on in stops)))
        self.body.append('<g transform="translate(%d %d)"><g style="animation:%s %ss step-end -%ss infinite">%s</g></g>' % (*rest, key, num(seconds), num(delay), paths(px)))

    def petal(self, px, x, y, seconds, delay, strokes=3):
        """Let a petal fall from (x, y), swinging to and fro."""
        key = 'p%d' % strokes
        if key not in self.names:
            self.names[key] = True
            at = [(0, 0)]
            for k in range(strokes):
                at.append((at[-1][0] + (-14, 7)[k % 2], at[-1][1] + 28))
            ox, oy = at[strokes // 2]
            stops = ['%s%%{transform:translate(%dpx,%dpx);opacity:%d}' % (num(100 * k / strokes), a - ox, b - oy, 0 < k < strokes) for k, (a, b) in enumerate(at)]
            stops[1:1], stops[-1:-1] = ['4%{opacity:1}'], ['95%{opacity:1}']
            self.css.append('@keyframes %s{%s}.%s{animation:%s infinite;animation-timing-function:steps(14)}' % (key, ''.join(stops), key, key))
        self.body.append('<g transform="translate(%d %d)"><g class="%s" style="animation-duration:%ss;animation-delay:-%ss">%s</g></g>' % (x, y, key, num(seconds), num(delay), paths(px)))

    def still(self, px):
        """A layer that sits above whatever was added before it."""
        self.body.append('<g>%s</g>' % paths(px))


def printed(px):
    """Type and hairlines on the page's own ground, as markup. `document` knows them by a class that begins with t."""
    return '<g class="t">%s</g>' % paths(px)


def document(w, h, title, px, motion=None, under=''):
    """The finished file. `under` is markup that lies beneath the picture, or beside it: type is set there."""
    css, body = '', under + paths(px)
    if motion:
        css, body = ''.join(motion.css), body + ''.join(motion.body)
    if css:
        css = '<style>.z{opacity:0}%s@media(prefers-reduced-motion:reduce){*{animation:none!important}}</style>' % css
    if '<g class="t' in under:
        css += OTHER_GROUND
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" shape-rendering="crispEdges" role="img">'
            '<title>%s</title>%s%s</svg>\n' % (w, h, w * PX, h * PX, escape(title), css, body))
