"""Writes the drawings as SVG: plain paths, plus stepped CSS animation.

Nothing is tweened. Actors swap whole frames and petals move in whole pixels,
so the picture stays on its grid. With reduced motion only the still remains.
"""
from html import escape

from pixel import PX

# One stroke of a falling petal; the way it leans alternates.
STROKE = [(-14, 28), (7, 28)]


def num(v):
    return ('%.2f' % v).rstrip('0').rstrip('.')


def actor(frames, cues, delay, key, night):
    if len(frames) == 1:                          # a plain layer that sits above the petals
        return '', '<g>%s</g>' % frames[0].paths(night)
    total = sum(s for _, s in cues)
    css, body = [], []
    for f, art in enumerate(frames):
        stops, t, last = [], 0, None
        for cue, s in cues:
            on = int(cue == f)
            if on != last:
                stops.append('%s%%{opacity:%d}' % (num(100 * t / total), on))
            last, t = on, t + s
        name = '%s%d' % (key, f)
        css.append('@keyframes %s{%s}' % (name, ''.join(stops)))
        body.append('<g class="f%s" style="animation-name:%s;animation-duration:%ss;animation-delay:-%ss">%s</g>'
                    % (' z' if f else '', name, num(total), num(delay), art.paths(night)))
    return ''.join(css), ''.join(body)


def falling(strokes):
    """Keyframes for a petal; its resting place is part of the way down."""
    at = [(0, 0)]
    for k in range(strokes):
        at.append((at[-1][0] + STROKE[k % 2][0], at[-1][1] + STROKE[k % 2][1]))
    ox, oy = at[strokes // 2]
    stops = ['%s%%{transform:translate(%dpx,%dpx);opacity:%d}' % (num(100 * k / strokes), x - ox, y - oy, 0 < k < strokes) for k, (x, y) in enumerate(at)]
    stops[1:1] = ['4%{opacity:1}']
    stops[-1:-1] = ['95%{opacity:1}']
    return '@keyframes fall{%s}' % ''.join(stops)


def document(art, title, night, strokes=3, under='', extra_css=''):
    """`art` with its actors and petals; `under` is markup painted over the still."""
    css, body = [], []
    if art.petals:
        css.append(falling(strokes) + '.p{animation:fall infinite;animation-timing-function:steps(14)}')
        body += ['<g transform="translate(%d %d)"><g class="p" style="animation-duration:%ss;animation-delay:-%ss">%s</g></g>'
                 % (x, y, num(seconds), num(delay), petal.paths(night)) for petal, x, y, seconds, delay in art.petals]
    for k, (frames, cues, delay) in enumerate(art.actors):
        c, b = actor(frames, cues, delay, 'abcdefghijklmnopqrstuvwxyz'[k], night)
        css.append(c)
        body.append(b)
    css.append(extra_css)
    css = ''.join(css)
    if css:
        css = ('<style>.f{animation:step-end infinite}.z{opacity:0}%s'
               '@media(prefers-reduced-motion:reduce){*{animation:none!important}}</style>' % css)
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" shape-rendering="crispEdges" role="img">'
            '<title>%s</title>%s%s%s%s</svg>\n'
            % (art.w, art.h, art.w * PX, art.h * PX, escape(title), css, art.paths(night), under, ''.join(body)))
