"""Bitmap lettering. art/glyphs.json holds each glyph as
[advance, x offset, y offset from the baseline, row bits in hex..., width],
and the pairs a typeface sets closer or wider, run together under the pixels to add.
At title and head size only the letters now in use are redrawn: redraw a new one before setting it."""
import json
import os

ART = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'art')

with open(os.path.join(ART, 'glyphs.json'), encoding='utf-8') as fh:
    FONTS = json.load(fh)
KERN = {name: {pairs[i:i + 2]: int(by) for by, pairs in font.get('kern', {}).items() for i in range(0, len(pairs), 2)}
        for name, font in FONTS.items()}


def letters(s, font):
    """The glyphs that spell `s`, each with the way the pen moves after it. A pair that has a drawing
    of its own (fl, where the f would run into the l) is one glyph."""
    glyphs, run = FONTS[font]['glyphs'], []
    for ch in s:
        if run and run[-1] + ch in glyphs:
            run[-1] += ch
        else:
            run.append(ch)
    return [(glyphs[a], glyphs[a][0] + KERN[font].get(a[-1] + b[:1], 0)) for a, b in zip(run, run[1:] + [''])]


def pixels(s, font, x, y):
    """Pixels of `s`; y is the baseline (the row under the letters)."""
    out = set()
    for g, step in letters(s, font):
        if len(g) > 1:
            w = g[-1]
            for j, bits in enumerate(g[3:-1]):
                v = int(bits, 16)
                out.update((x + g[1] + i, y + g[2] + j) for i in range(w) if v >> (w - 1 - i) & 1)
        x += step
    return out
