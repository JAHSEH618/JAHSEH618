#!/usr/bin/env python3
"""Draws every picture in the README into assets/, once for day and once for night.

    python3 scripts/build.py

Standard library only. The year of contributions is the exception: it depends on
live data, so .github/workflows/year.yml draws it with year.py.
"""
import os
from concurrent.futures import ProcessPoolExecutor
from functools import partial

import hero
import plates
import svg

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets')


def cover(night):
    under, px, motion = hero.compose(night)
    return svg.document(hero.W, hero.H, '%s: %s, %s' % (hero.NAME, *hero.LINES), px, motion, under)


# file name: how to draw it by night or by day
PICTURES = {'hero': cover}
for key in plates.FLAGSHIPS:
    PICTURES[key] = partial(plates.flagship, key)
    PICTURES[key + '-title'] = partial(plates.title, key)
    PICTURES[key + '-state'] = partial(plates.state, key)
    PICTURES[key + '-1'] = partial(plates.column, key, 0)
    PICTURES[key + '-2'] = partial(plates.column, key, 1)
PICTURES.update((key, partial(plates.view, key)) for key in plates.VIEWS)
PICTURES.update({'stack-1': partial(plates.stack, 0), 'stack-2': partial(plates.stack, 1)})
PICTURES.update((key, partial(plates.link, key)) for key in plates.LINKS)


def draw(job):
    name, night = job
    return PICTURES[name](night)


def main():
    os.makedirs(OUT, exist_ok=True)
    jobs = [(name, night) for name in PICTURES for night in (False, True)]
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
