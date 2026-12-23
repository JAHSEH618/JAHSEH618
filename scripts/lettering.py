"""Bitmap lettering. art/glyphs.json holds each glyph as
[advance, x offset, y offset from the baseline, row bits in hex..., width]."""
import json
import os

ART = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'art')

with open(os.path.join(ART, 'glyphs.json'), encoding='utf-8') as fh:
    FONTS = json.load(fh)


def advance(ch, font):
    return FONTS[font]['glyphs'][ch][0]


def pixels(s, font, x, y):
    """Pixels of `s`; y is the baseline (the row under the letters)."""
    out = set()
    for ch in s:
        g = FONTS[font]['glyphs'][ch]
        if len(g) > 1:
            w = g[-1]
            for j, bits in enumerate(g[3:-1]):
                v = int(bits, 16)
                out.update((x + g[1] + i, y + g[2] + j) for i in range(w) if v >> (w - 1 - i) & 1)
        x += g[0]
    return out

