#!/usr/bin/env python3
"""Draws every picture in the README into assets/, once for day and once for night.

    python3 scripts/build.py

Standard library only. The town of contributions is the exception: it depends on
live data, so .github/workflows/town.yml draws it with town.py.
"""
import os
from concurrent.futures import ProcessPoolExecutor

import cards
import hero
import svg

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets')

TITLES = {
    'hero': '%s: %s, %s' % (hero.NAME, *hero.LINES),
    'clappaw': 'ClapPaw',
    'shopify': 'Shopify Apps',
    'meeting': 'meeting',
    'bid': 'bid',
    'flow-kit': 'flow-kit',
    'repositories': 'All repositories',
    'x': '@JahsehLiu on X',
    'stack-1': ', '.join(cards.TOOLS[0]),
    'stack-2': ', '.join(cards.TOOLS[1]),
}


def draw(job):
    name, night = job
    if name == 'hero':
        under, px, motion = hero.compose(night)
        return svg.document(hero.W, hero.H, TITLES[name], px, motion, under)
    if name.startswith('stack'):
        w, h, px, motion = cards.stack(int(name[-1]) - 1, night)
    elif name in cards.LINKS:
        w, h, px, motion = cards.link(name, night)
    else:
        w, h, px, motion = cards.project(name, night)
    return svg.document(w, h, TITLES[name], px, motion)


def main():
    os.makedirs(OUT, exist_ok=True)
    jobs = [(name, night) for name in TITLES for night in (False, True)]
    with ProcessPoolExecutor() as pool:
        pictures = list(pool.map(draw, jobs))
    for old in os.listdir(OUT):
        if old.endswith('.svg'):
            os.remove(os.path.join(OUT, old))
    for (name, night), picture in zip(jobs, pictures):
        with open(os.path.join(OUT, '%s-%s.svg' % (name, 'dark' if night else 'light')), 'w', encoding='utf-8') as fh:
            fh.write(picture)


if __name__ == '__main__':
    main()
