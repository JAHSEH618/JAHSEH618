"""The stack: a string of festival lanterns, each with one tool as its crest."""
import math

from lettering import pixels, width
from pixel import Art, dither, ellipse

W, H = 207, 84

# 15x15 crests: '#' ink, '+' second ink, everything else is lantern paper.
CRESTS = {
    'Python': [
        '....#####......', '...#.#####.....', '...#######.....', '.......###.....', '.#########.+++.',
        '##########.++++', '##########.++++', '####......+++++', '###.+++++++++++', '###.++++++++++.',
        '.##.+++++++++..', '....+++........', '....+++++++....', '....+++++.+....', '.....+++++.....'],
    'TypeScript': [
        '.#############.', '###############', '###############', '###############', '###############',
        '#......##....##', '#......#..##..#', '###..###..#####', '###..####....##', '###..#######..#',
        '###..###..##..#', '###..####....##', '###############', '###############', '.#############.'],
    'FastAPI': [
        '....#######....', '..###########..', '.#########.###.', '.########.####.', '########..#####',
        '#######..######', '######...######', '#####......####', '####......#####', '######...######',
        '######..#######', '.####..#######.', '.####.########.', '..###########..', '....#######....'],
    'LangGraph': [
        '..###..........', '.#####.........', '.#####+........', '.#####.++......', '..###....++....',
        '...+......###..', '...+.....#####.', '...+.....#####.', '...+.....#####.', '...+......###..',
        '..###....++....', '.#####.++......', '.#####+........', '.#####.........', '..###..........'],
    'MLX': [
        '...+..+.+..+...', '...+..+.+..+...', '.#############.', '+#############+', '.#############.',
        '.#.#.#.###.#.#.', '+#...#.###.#.#+', '.#...#.####.##.', '+#.#.#.###.#.#+', '.#.#.#...#.#.#.',
        '.#############.', '+#############+', '.#############.', '...+..+.+..+...', '...+..+.+..+...'],
    'PyTorch': [
        '........##.....', '.......###.....', '......####.....', '.....####..++..', '....####...++..',
        '...####........', '..####......##.', '.####.......###', '.###.........##', '.###.........##',
        '.###........###', '.####......###.', '..####...#####.', '...##########..', '.....######....'],
    'Postgres': [
        '....#######....', '..###########..', '.#############.', '###.#######.###', '##.#.#####.#.##',
        '##.#.#####.#.##', '##..#######..##', '###.#######.###', '.##..#####..##.', '.....#####.....',
        '......####.....', '......####.....', '......####..##.', '.......######..', '........####...'],
    'Flutter': [
        '.........#####.', '........#####..', '.......#####...', '......#####....', '.....#####.....',
        '....#####......', '...#####.#####.', '....###.#####..', '.....#.#####...', '......#####....',
        '.......+++++...', '........+++++..', '.........+++++.', '..........++++.', '...............'],
}

TOOLS = [['Python', 'TypeScript', 'FastAPI', 'LangGraph'], ['MLX', 'PyTorch', 'Postgres', 'Flutter']]
AT = (25, 77, 129, 180)
# paper, lit side, shaded side, rib, crest ink, second ink
CREAM = ('Y', 'w', 'Z', 'Z', '1', 'r')
RED = ('r', 'u', 'q', 'q', 'w', 'Z')


def lantern(c, cx, y, crest, kind):
    """Chochin: a ribbed paper barrel between two lacquered caps."""
    body, lit, shade, rib, ink, second = kind
    h, half = 37, 17
    m = {}
    for j in range(h):
        t = abs(2 * (j + .5) / h - 1)
        m[j] = min(half - .6, half * (1 - t ** 3.2 * .42))
    for j, r in m.items():
        for x in range(math.ceil(cx - r), math.floor(cx + r) + 1):
            u = (x - cx) / half
            bow = j + 1.6 * u * u                      # ribs curve with the paper
            ch = body
            if u > .62 or (u > .45 and dither(x, j) < .5):
                ch = shade
            elif -.86 < u < -.62 and 4 < j < h - 6:
                ch = lit
            if int(bow + .5) % 5 == 4:
                ch = rib if ch != shade or kind is CREAM else 's'
            if abs(x - cx) > r - 1:
                ch = 'o' if kind is CREAM else 's'
            c.fill({(x, y + j)}, ch)
    mark = CRESTS[crest]
    for j, row in enumerate(mark):
        for i, k in enumerate(row):
            if k != '.':
                c.fill({(cx - 7 + i, y + 11 + j)}, ink if k == '#' else second)
            elif 0 < i < 14 and int(j + 11.5) % 5 == 4:  # no rib through the holes
                c.fill({(cx - 7 + i, y + 11 + j)}, body)
    for yy, w in ((y - 3, 17), (y - 2, 21), (y - 1, 21), (y + h, 21), (y + h + 1, 21), (y + h + 2, 17)):
        c.rect(cx - w // 2, yy, w, 1, 'j')
    c.rect(cx - 9, y - 2, 19, 1, 'i')
    c.rect(cx - 9, y + h, 19, 1, 'i')
    c.rect(cx - 1, y - 6, 1, 3, 'j')
    c.rect(cx + 1, y - 6, 1, 3, 'j')
    c.rect(cx, y - 7, 1, 1, 'j')
    c.rect(cx, y + h + 3, 1, 2, 'o')                    # tassel
    c.rect(cx - 1, y + h + 5, 3, 4, 'r' if kind is CREAM else 'o')
    c.rect(cx - 1, y + h + 5, 1, 4, 'q' if kind is CREAM else 'O')


FLOWER = ['...PP....', '..PwwP...', 'PPPwpPPP.', 'PwwpkpwwP', 'PwpkokpwP', '.PPpkpPPk', '..PwPwpk.', '.PwpKPpk.', '.kPk.kkk.']


def sag(x):
    return 4 + 9 * (1 - ((x - W / 2) / (W / 2)) ** 2)


def halo(c, cx, cy, r):
    for x, y in ellipse(cx, cy, r):
        d = math.hypot(x - cx, y - cy) / r
        if (x, y) not in c and dither(x, y) < (1 - d) * 5:
            c.fill({(x, y)}, '+' if dither(x, y) < (.86 - d) * 5 else '*')


def compose(k):
    c = Art(W, H)
    for i, cx in enumerate(AT):
        halo(c, cx, int(sag(cx)) + 26, 31)
    c.fill({(x, int(round(sag(x)))) for x in range(W)}, 'i')
    c.fill({(x, int(round(sag(x))) + 1) for x in range(W)}, 'j')
    for a, b in zip((-26,) + AT, AT + (232,)):       # a flower tied on between each pair
        x = (a + b) // 2
        c.sprite(x - 4, int(round(sag(x))) - 3, FLOWER)
    for i, cx in enumerate(AT):
        y = int(round(sag(cx))) + 8
        name = TOOLS[k][i]
        lantern(c, cx, y, name, (CREAM, RED)[(i + k) % 2])
        c.fill(pixels(name, 'body', cx - width(name, 'body') // 2, 80), 'A')
    return c
