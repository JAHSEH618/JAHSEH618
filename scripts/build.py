#!/usr/bin/env python3
"""Draws every picture in the README into assets/, once for day and once for night, and writes the README around them.

    python3 scripts/build.py

Standard library only. The year of contributions is the exception: it depends on
live data, so .github/workflows/year.yml draws it with year.py.
"""
import os
import re
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from html import escape

import hero
import plates
import svg

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'assets')
YEAR = 'https://raw.githubusercontent.com/JAHSEH618/JAHSEH618/output/github-contribution-grid-snake'

# The pictures of a row touch and close up to one. So there is no whitespace between the tags.
PAGE = '''\
<!-- One bay, seen from seven places. scripts/build.py writes this page and draws its pictures: change them there.
     The last one, the year of contributions, is redrawn every day by .github/workflows/year.yml. -->

<p>
  {hero}
</p>

<p>
  <a href="https://github.com/JAHSEH618">{clappaw}{clappaw-title}{clappaw-state}<br>{clappaw-1}{clappaw-2}</a>
</p>

<p>
  <a href="https://x.com/JahsehLiu">{shopify}{shopify-title}{shopify-state}<br>{shopify-1}{shopify-2}</a>
</p>

<p>
  <a href="https://github.com/JAHSEH618/meeting">{meeting}</a><a href="https://github.com/JAHSEH618/bid">{bid}</a><a href="https://github.com/JAHSEH618/flow-kit">{flow-kit}</a>
</p>

<p>
  {stack-1}{stack-2}<br><a href="https://x.com/JahsehLiu">{x}</a><a href="https://github.com/JAHSEH618?tab=repositories">{repositories}</a>
</p>

<p>
  {year}
</p>
'''

# What the views show, for those who hear the page: read out after the title. The other pictures are type, and their title
# says all of it.
SHOWN = {
    'hero': 'A girl in a white beret, one finger to her lips, on a hill above a seaside town in cherry blossom season.',
    'clappaw': 'A small dog and a cat, seen from behind, sit side by side on the sea wall and look out over the bay at a red '
               'lighthouse. Their paw prints lead through fallen petals to the foot of the wall.',
    'shopify': 'Four shops side by side in the evening under four wires, one for each app: a lamp burns over the first door, a '
               'shoe is shown on the screen in the second window, parcels are stacked beside the third, the shelves of the '
               'fourth are full. Beyond them lie the bay and the red lighthouse.',
    'meeting': 'Three birds, each in a colour of its own, on a bough of cherry blossom: one is calling, the other two are turned '
               'to it. Far behind them stands the red lighthouse.',
    'bid': 'A paper boat, folded from a written page, sails out past the red lighthouse.',
    'flow-kit': 'Five boats in convoy pass the red lighthouse: one leads, and each of the others keeps to the wake of the one ahead.',
    'year': 'The town seen from the water, its windows lit: one on the hillside for every day, larger and brighter the more was '
            'done, weeks from left to right; and below every week its light on the water, longer for a busier one. The red '
            'lighthouse stands at today.',
}


def cover(night):
    under, px, motion = hero.compose(night)
    return svg.document(hero.W, hero.H, '%s: %s, %s' % (hero.NAME, *hero.LINES), px, motion, under)


# file name: how to draw it by night or by day; what ends in -phone takes the place of its namesake there
PICTURES = {'hero': cover}
for key in plates.FLAGSHIPS:
    PICTURES[key] = partial(plates.flagship, key)
    PICTURES[key + '-title'] = partial(plates.title, key)
    PICTURES[key + '-title-phone'] = partial(plates.title, key, phone=True)
    PICTURES[key + '-state'] = partial(plates.state, key)
for key in (*plates.FLAGSHIPS, 'stack'):
    PICTURES.update(('%s-%d' % (key, k + 1), partial(plates.half, key, k)) for k in (0, 1))
for key in plates.LISTS:
    PICTURES.update(('%s-%d-phone' % (key, k + 1), partial(plates.half, key, k, phone=True)) for k in (0, 1))
PICTURES.update((key, partial(plates.view, key)) for key in plates.VIEWS)
PICTURES.update((key, partial(plates.link, key)) for key in plates.LINKS)


def draw(job):
    name, night = job
    return PICTURES[name](night)


def address(name, night):
    if name == 'year':
        return YEAR + ('', '-dark')[night] + '.svg'
    return './assets/%s-%s.svg' % (name, ('light', 'dark')[night])


def picture(name, wide, title):
    """The markup that shows a picture. The first <source> that suits the window decides on its file and its width.

    In the window of a phone, up to 543 pixels, a half fills the page, so that type stays large. Up to 1279 a full
    picture does, and a row shrinks with the page as one. From 1280 on GitHub leaves room enough, even beside a
    scrollbar, and every picture has the size it is drawn for.

    In a query with a width, prefers-color-scheme:dark is written without its space. Where a reader has set GitHub to
    one theme, a script there rewrites every query that has the space, and the width would be lost."""
    phone = name + '-phone' if name + '-phone' in wide else name
    windows = [('(max-width:543px)', phone, plates.HALF), ('(max-width:1279px)', name, plates.FULL)]
    if wide[name] == plates.FULL:
        del windows[0]                                       # as wide as the page either way
    sources = []
    for window, file, page in windows:
        share = ' width="%g%%"' % (100000 * min(wide[file], page) // page / 1000)     # rounded down: a row must fit
        sources += [(window + ' and (prefers-color-scheme:dark)', file, True, share), (window, file, False, share)]
    sources += [('(prefers-color-scheme: dark)', name, True, ''), ('(prefers-color-scheme: light)', name, False, '')]
    return '<picture>%s<img\n    src="%s" width="%d" align="%s"\n    alt="%s"></picture>' % (
        ''.join('<source\n    media="%s" srcset="%s"%s>' % (media, address(file, night), share) for media, file, night, share in sources),
        address(name, False), wide[name] * svg.PX, 'absbottom' if name.endswith('-state') else 'top',
        title + '. ' + escape(SHOWN[name]) if name in SHOWN else title)


def main():
    os.makedirs(OUT, exist_ok=True)
    jobs = [(name, night) for name in PICTURES for night in (False, True)]
    with ProcessPoolExecutor() as pool:
        drawn = dict(zip(jobs, pool.map(draw, jobs)))
    for job, text in drawn.items():
        with open(os.path.join(ROOT, address(*job)), 'w', encoding='utf-8') as fh:
            fh.write(text)
    for old in os.listdir(OUT):
        if old.endswith('.svg') and './assets/' + old not in {address(*job) for job in jobs}:
            os.remove(os.path.join(OUT, old))
    wide, titles = {'year': plates.FULL}, {'year': 'Contributions in the last year'}
    for name in PICTURES:
        w, titles[name] = re.search(r'viewBox="0 0 (\d+) .*?<title>(.*?)</title>', drawn[name, False]).groups()
        wide[name] = int(w)
    with open(os.path.join(ROOT, 'README.md'), 'w', encoding='utf-8') as fh:
        fh.write(PAGE.format_map({name: picture(name, wide, titles[name]) for name in wide}))


if __name__ == '__main__':
    main()
