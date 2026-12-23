#!/usr/bin/env python3
"""Draws every picture in the README into assets/, once for day and once for night.

    python3 scripts/build.py

Standard library only. The contribution garden is the exception: it depends on
live data, so .github/workflows/garden.yml draws it with garden.py.
"""
import os

import hero
import lanterns
import street
import svg

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets')

TITLES = {
    'clappaw': 'ClapPaw',
    'shopify': 'Shopify Apps',
    'meeting': 'meeting',
    'bid': 'bid',
    'markdown2html': 'markdown2html',
    'repositories': 'All repositories',
    'x': '@JahsehLiu on X',
}


def pictures(night):
    """Yields (file name, drawing, title, how far petals fall in strokes)."""
    yield 'hero', hero.compose(night), '%s: %s, %s' % (hero.NAME, *hero.LINES), 6
    for name in street.SHOPS:
        yield name, street.slice_(name), TITLES[name], 3
    for k, tools in enumerate(lanterns.TOOLS):
        yield 'stack-%d' % (k + 1), lanterns.compose(k), ', '.join(tools), 3


def main():
    os.makedirs(OUT, exist_ok=True)
    for old in os.listdir(OUT):
        if old.endswith('.svg'):
            os.remove(os.path.join(OUT, old))
    for theme, night in (('light', False), ('dark', True)):
        for name, art, title, strokes in pictures(night):
            with open(os.path.join(OUT, '%s-%s.svg' % (name, theme)), 'w', encoding='utf-8') as fh:
                fh.write(svg.document(art, title, night, strokes))


if __name__ == '__main__':
    main()
