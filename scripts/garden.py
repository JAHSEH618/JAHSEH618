#!/usr/bin/env python3
"""The contribution calendar as a flower bed: one plant a day, fuller for busier days.

    GITHUB_TOKEN=... python3 scripts/garden.py <login> <day.svg> <night.svg>

Run daily by .github/workflows/garden.yml. Standard library only.
"""
import datetime
import json
import os
import sys
import urllib.request

import svg
from flora import PETALS
from lettering import line, width
from pixel import Art, Rng
from street import tree

W, H = 414, 138
PITCH = 7
BED = (21, 54)                   # top left day
MONTHS = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
LEVELS = ['NONE', 'FIRST_QUARTILE', 'SECOND_QUARTILE', 'THIRD_QUARTILE', 'FOURTH_QUARTILE']

QUERY = '''query($login: String!) {
  user(login: $login) { contributionsCollection { contributionCalendar {
    totalContributions
    weeks { contributionDays { date weekday contributionLevel } }
  } } }
}'''

# What a day grows into, by level: a tuft, a sprout, a bud, a flower, full bloom.
PLANTS = [
    ['.........', '.........', '.........', '.........', '...|..|..', '..|.||...', '...|||...', '.........', '.........'],
    ['.........', '.........', '..LL.LL..', '..LMMLM..', '...MMM...', '....M....', '....M....', '.........', '.........'],
    ['.........', '....P....', '...PwP...', '...PkP...', '..LKPKL..', '..MMKMM..', '....M....', '....M....', '.........'],
    ['.........', '...kkk...', '...kPk...', '.kkkPkkk.', '.kPPKPPk.', '.kkPKPkk.', '..kPkPk..', '..kk.kk..', '.........'],
    ['...KKK...', '..KwwwK..', '.KKwPwKK.', 'KwwPKPwwK', 'KwPKoKPwK', '.KwPKPwK.', '.KwwPwwK.', '.KwwKwwK.', '..KK.KK..'],
]
CAT = [
    ['jj.............j.j..', 'jwj...........jwjwj.', '.jwj..........jwwwwj', '.jwj.jjjjjjjjjjw1w1j', '.jwwjwwwwwwwwwwwwKwj', '..jwwwwwwwwwwwwwwwj.',
     '...jwwwwwwwwwwwwjj..', '...jwwwwwwwwwwwwj...', '...jwwjwwjjjwwjwwj..', '...jwj.jwj..jwj.jwj.', '...jj..jj...jj..jj..'],
    ['.jj............j.j..', '.jwj..........jwjwj.', '.jwj..........jwwwwj', '.jwj.jjjjjjjjjjw1w1j', '.jwwjwwwwwwwwwwwwKwj', '..jwwwwwwwwwwwwwwwj.',
     '...jwwwwwwwwwwwwjj..', '...jwwwwwwwwwwwwj...', '...jwwwjwwjjwwwjwj..', '....jwwjwj..jwjwj...', '....jjjjj...jjjjj...'],
]


def fetch(login, token):
    body = json.dumps({'query': QUERY, 'variables': {'login': login}}).encode()
    url = os.environ.get('GITHUB_GRAPHQL_URL', 'https://api.github.com/graphql')
    req = urllib.request.Request(url, body, {
        'Authorization': 'bearer ' + token, 'Content-Type': 'application/json', 'User-Agent': 'contribution-garden'})
    with urllib.request.urlopen(req, timeout=60) as res:
        reply = json.load(res)
    if reply.get('errors') or not (reply.get('data') or {}).get('user'):
        raise SystemExit('GitHub said: %s' % json.dumps(reply)[:500])
    return reply['data']['user']['contributionsCollection']['contributionCalendar']


def fence(c, y, h):
    """A bamboo fence along the back of the bed."""
    for x in range(14, W - 12, 6):
        tall = (x // 6) % 2
        c.rect(x, y + 1 - tall, 3, h - 1 + tall, 'G')
        c.rect(x, y + 1 - tall, 2, h - 1 + tall, 'F')
        c.rect(x, y + 1 - tall, 1, h - 1 + tall, 'E')
        c.rect(x, y + 1 - tall, 3, 1, 'E')
        for j in range(5 + x % 5, h, 9):
            c.rect(x, y + j, 3, 1, 'G')
    for yy in (y + 5, y + h - 8):
        c.rect(11, yy, W - 22, 3, 'G')
        c.rect(11, yy, W - 22, 1, 'E')
        c.rect(11, yy + 1, W - 22, 1, 'F')
        for x in range(14, W - 12, 12):
            c.rect(x + 1, yy, 1, 3, 'j')


def stone_lantern(c, x, y):
    """Toro, standing at the back; y is its foot."""
    c.sprite(x - 9, y - 33, [
        '........j..........', '.......jgj.........', '.......jhj.........', '......jgghj........', '....jjgggghhjj.....', '..jjggggggghhhhjj..', '.jggggggggghhhhhhj.',
        'jjjjjjjjjjjjjjjjjjj', '...jjjjjjjjjjjjj...', '....jgYYYjYYYhj....', '....jgYTYjYTYhj....', '....jgYYYjYYYhj....', '....jgZZZjZZZhj....', '....jgZZZjZZZhj....', '...jjjjjjjjjjjjj...',
        '..jggggggggghhhhj..', '..jjjjjjjjjjjjjjj..', '.....jjgggghjj.....'] + ['......jgggghj......'] * 13 + ['....jjgggghhhjj....', '....jjjjjjjjjjj....'])


def bed(c, weeks):
    x0, y0 = BED
    w, h = len(weeks) * PITCH + 3, 7 * PITCH + 3
    c.rect(x0 - 6, y0 - 4, w + 8, h + 8, 'x')
    c.rect(x0 - 5, y0 - 3, w + 6, h + 5, '(')
    c.rect(x0 - 5, y0 + h, w + 6, 2, ')')
    for x in range(x0 - 5, x0 + w + 2, 10):       # edging stones
        c.rect(x, y0 - 4, 1, 3, 'x')
        c.rect(x, y0 + h - 1, 1, 4, 'x')
    for y in range(y0 + 5, y0 + h, 10):
        c.rect(x0 - 5, y, 3, 1, 'x')
        c.rect(x0 + w - 1, y, 3, 1, 'x')
    c.rect(x0 - 3, y0 - 2, w + 2, h + 2, 'x')
    for i, week in enumerate(weeks):              # the lawn is mown in monthly stripes
        month = int(week['contributionDays'][0]['date'][5:7])
        c.rect(x0 - 2 + i * PITCH + (i > 0), y0 - 1, PITCH + 3 * (i == len(weeks) - 1) + (i == 0), h, '{}'[month % 2])


def compose(calendar, night):
    weeks = calendar['weeks']
    c = Art(W, H)
    x0, y0 = BED
    rng = Rng(17)
    for x, size in ((104, .56), (44, .82), (322, .6), (374, .78), (262, .46)):
        tree(c, x, 50, size, rng, .04, rise=-max(0, int(88 * size) - 48))
    fence(c, 27, 24)
    stone_lantern(c, 206, 50)
    bed(c, weeks)

    plants = []
    for rows in PLANTS:
        art = Art(9, 9)
        art.sprite(0, 0, rows)
        plants.append(art)
    uses, last = [], None
    for i, week in enumerate(weeks):
        x = x0 + i * PITCH
        cells = ''.join('<use href="#p%d" y="%d"/>' % (LEVELS.index(d['contributionLevel']), y0 - 1 + d['weekday'] * PITCH) for d in sorted(week['contributionDays'], key=lambda d: d['contributionLevel'] == LEVELS[4]))
        uses.append('<g transform="translate(%d)"><g class="w" style="animation-delay:%sms">%s</g></g>' % (x - 1, i * 70 - 9000, cells))
        first = datetime.date.fromisoformat(week['contributionDays'][0]['date'])
        if first.month != last and i < len(weeks) - 2:  # a label where each month starts
            if last or first.day <= 14:
                line(c, MONTHS[first.month - 1], 'body', x, y0 + 65, 'B', 'left')
            last = first.month

    total = '{:,} contributions in the last year'.format(calendar['totalContributions'])
    line(c, total, 'body', x0 - 4, y0 + 81, 'A', 'left')
    right = x0 + len(weeks) * PITCH
    line(c, 'more', 'body', right - width('more', 'body'), y0 + 81, 'B', 'left')
    lx = right - width('more', 'body') - 4 - 5 * 11
    for k, art in enumerate(plants):
        c.paste(art, lx + k * 11, y0 + 73)
    line(c, 'less', 'body', lx - 5 - width('less', 'body'), y0 + 81, 'B', 'left')

    frames = []
    for rows in CAT:
        art = Art(W, H)
        art.sprite(0, 40, rows)
        frames.append(art)
    cat = ''.join('<g class="f%s" style="animation-name:s%d;animation-duration:.6s">%s</g>' % (' z' if k else '', k, a.paths(night)) for k, a in enumerate(frames))
    for x, y, seconds, delay in ((60, 52, 9, 0), (128, 40, 11, 4), (180, 60, 10, 7), (246, 34, 12, 2), (296, 58, 13, 9), (350, 46, 9, 5)):
        c.petal(PETALS[x % 5], x, y, seconds, delay)

    defs = '<defs>%s</defs>' % ''.join('<g id="p%d">%s</g>' % (k, a.paths(night)) for k, a in enumerate(plants))
    css = ('.w{animation:w 9s step-end infinite}@keyframes w{0%{transform:none}2%{transform:translate(1px)}6%{transform:none}8%{transform:translate(1px)}10%{transform:none}}'
           '@keyframes s0{0%{opacity:1}50%{opacity:0}}@keyframes s1{0%{opacity:0}50%{opacity:1}}'
           '.c{transform:translate(74px);animation:c 46s steps(460) -10s infinite}@keyframes c{0%{transform:translate(-24px)}100%{transform:translate(436px)}}')
    return svg.document(c, total, night, 3, defs + '<g class="c">%s</g>' % cat + ''.join(uses), css)


def main():
    login, day, night = sys.argv[1:]
    calendar = fetch(login, os.environ['GITHUB_TOKEN'])
    for path, dark in ((day, False), (night, True)):
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        with open(path, 'w', encoding='utf-8') as fh:
            fh.write(compose(calendar, dark))


if __name__ == '__main__':
    main()
