"""Everyone who lives in the rooms: the heroine an inch tall, the cats and a robot.

Rows of palette characters (see pixel.PALETTE); '.' is empty.
"""


def mirror(half):
    return [r + r[::-1] for r in half]


def patch(rows, changes):
    """Overwrite parts of a sprite: {(column, row): characters}."""
    rows = [list(r) for r in rows]
    for (x, y), chars in changes.items():
        for k, ch in enumerate(chars):
            rows[y][x + k] = ch
    return [''.join(r) for r in rows]


# the beret sits aslant, its slack hanging over one ear
BERET = [
    '........xx..........',
    '.....VVVwwVVV.......',
    '...VVwwwwwwwwVVV....',
    '..VwwwwwwwwwwwwwVV..',
    '.VwwwwwwwwwwwwwwwwV.',
    '.VwwwwwwwwwwwWWWwwvV',
    '.VvwwwWWWWWWWWWWWvvV',
    '..VvW111111111WWvvvV',
]
FACE = mirror([
    '..01111112',
    '..01111122',
    '..01111111',
    '..01111111',
    '..0111b11b',
    '..011bb1bb',
    '..011b00bb',
    '..011bw5bb',
    '..011b65bb',
    '.0111999bb',
    '.0411119bb',
    '.044.04ccc',
])
HEAD = BERET + patch(FACE, {
    (16, 0): 'vvV', (6, 0): '122332', (5, 1): '223', (13, 1): '22', (7, 4): '1b', (12, 4): '1b1', (14, 2): 'Pk', (14, 3): 'pP', (13, 3): 'k',
    (9, 10): 'dd', (12, 7): 'w5', (12, 8): '65', (6, 9): '9', (13, 9): '9', (7, 9): 'bbbbbb'})
CARDIGAN = [
    '....0shhhc',
    '...srrihhw',
    '...srrqhww',
    '...srrqwwW',
    '...sbrqwvw',
    '...sbqqwwv',
]
GIRL = HEAD + mirror(CARDIGAN + [
    '....0vwwwv',
    '....vwwvww',
    '.....vvwvv',
    '.......0b0',
    '.......0O0',
])
SHUT = {(6, 14): 'bb', (12, 14): 'bb', (6, 15): 'bb', (12, 15): 'bb', (6, 16): '00', (12, 16): '00'}
# holding a parcel in front of her
GIRL_PARCEL = patch(GIRL, {(5, 21): 'EEEEooEEEE', (5, 22): 'EEEEooEEEE', (5, 23): 'FFFFOOFFFF', (5, 24): 'FFFFOOFFFF', (5, 25): 'FFFFOOFFFF', (5, 26): 'FFFFOOFFFF', (4, 24): 'b', (15, 24): 'b'})
# a ginger cat in her arms
GIRL_CAT = patch(GIRL, {(5, 19): 'jj', (9, 19): 'jj', (5, 20): 'jEj.jEj'.replace('.', 'j'), (5, 21): 'jEEEEEjjj', (5, 22): 'j0EE0EjEEj', (5, 23): 'jEElEEjEEo', (5, 24): 'bjEEEEEEobb', (5, 25): 'rbbEEEobbbr'[:10], (6, 26): 'jEojEoj'})
# only what shows above a desk
GIRL_DESK = HEAD + mirror(CARDIGAN[:4] + ['...srrqwww'])
# from behind: hair, cardigan, skirt
GIRL_BACK = BERET[:7] + ['..VvWWWWWWWWWWWWvvvV'] + mirror([
    '..01111122', '..01111112', '..01111111', '..01111111', '..01111111', '..01111111', '..01111111', '..01111111', '..01111411', '..01411411', '..04144144', '...0440440',
    '....0shhhh', '...srrrqqq', '...srrrrrr', '...srrrrrr', '...sbrrrrr', '...sbqrrrr', '....0wwwww', '....vwwvww', '.....vvwvv', '.......0b0', '.......0O0'])

CAT_SIT = [
    '.j...j......', 'jwj.jwj.....', 'jwwjwwj.....', 'jwwwwwj.....', 'j1ww1wj.....', 'jwwKwwj.....', '.jwwwjj.....', '.jwwwwwj....',
    'jwwwwwwwj...', 'jwvwwvwwj...', 'jwvwwvwwjj..', 'jwvwwvwwvj..', '.jjjjjjjj...']
CAT_TAIL = CAT_SIT[:6] + ['.jwwwjj..jj.', '.jwwwwwj.jwj', 'jwwwwwwwjjwj', 'jwvwwvwwjwj.', 'jwvwwvwwjwj.', 'jwvwwvwwjj..', '.jjjjjjjj...']
CAT_LOAF = [
    '.j..j..........', 'jwjjwj...jjjj..', 'jwwwwj.jjwwwwj.', 'j1w1wwjwwwwwwwj', 'jwKwwwwwwwwwwvj', '.jwwwwwwwwwvvvj', '.jwwwwwwwwvvvvj', '..jjjjjjjjjjjj.']
CAT_LOAF_TAIL = ['.j..j......jj..', 'jwjjwj...jjwwj.', 'jwwwwj.jjwwjwj.'] + CAT_LOAF[3:]
# from behind, looking up
CAT_BACK = ['..j...j.', '.jwj.jwj', '.jwwjwwj', '.jwwwwwj', '.jwwwwwj', '..jwwwj.', '.jwwwwwj', '.jwwwwwj', 'jwwwwwwwj', 'jwwwwwwwj', 'jwvwwwvwj', '.jjjjjjj.']
# only the head and paws, for a cat in a box
CAT_PEEK = ['.j...j..', 'jwj.jwj.', 'jwwjwwj.', 'jwwwwwj.', 'j1ww1wj.', 'jwwKwwj.', 'jwjwjwj.']
WHITE = {}
BLACK = {'w': '1', 'v': '0', '1': 'o', 'K': 'e', 'V': 'j'}
GINGER = {'w': 'E', 'v': 'o', '1': '0', 'K': 'l', 'V': 'G'}

ROBOT = [
    '....jj....', '....KK....', '....jj....', '.jjjjjjjj.', 'jWWWWWWWVj', 'jW111111Vj', 'jW1U11U1Vj', 'jW111111Vj', 'jWWWWWWVVj', '.jjjjjjjj.', '..jVVVVj..', '.jgWWWWgj.', 'jgjWkWWjgj', 'jgjWWWWjgj', '.jjWWWVjj.', '..jggggj..', '..jj..jj..']
