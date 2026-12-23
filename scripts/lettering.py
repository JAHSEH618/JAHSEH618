"""Bitmap lettering. art/glyphs.json holds each glyph as
[advance, x offset, y offset from the baseline, row bits in hex..., width]."""
import json
import os

ART = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'art')

with open(os.path.join(ART, 'glyphs.json'), encoding='utf-8') as fh:
    FONTS = json.load(fh)


def cap(font):
    return FONTS[font]['cap']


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


def width(s, font):
    return max((p[0] for p in pixels(s, font, 0, 0)), default=-1) + 1


def line(c, s, font, x, y, ch, align='centre', dot='&'):
    """Draw one line with baseline y; its separators and arrows are picked out."""
    if align == 'centre':
        x -= width(s, font) // 2
    for part in s.replace('·', '|·|').replace('→', '|→|').split('|'):
        c.fill(pixels(part, font, x, y), dot if part in ('·', '→') else ch)
        x += sum(advance(k, font) for k in part)


def wrap(s, font, room):
    """Break `s` into lines no wider than `room` pixels."""
    lines = ['']
    for word in s.split(' '):
        trial = (lines[-1] + ' ' + word).strip()
        if lines[-1] and width(trial, font) > room:
            lines.append(word)
        else:
            lines[-1] = trial
    return lines
