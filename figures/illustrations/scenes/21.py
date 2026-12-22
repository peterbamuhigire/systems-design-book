"""Chapter 21: a clerk sorts claim forms into district pigeonholes; two overflow and the rest are nearly empty."""
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'Each pigeonhole takes the claims of one district. Two districts hold almost half of the members, so two holes overflow while the others wait.'

c = Canvas('Two full pigeonholes',
           'A health-insurance clerk in a blue head wrap sorts claim forms into a wall cabinet of twenty pigeonholes. '
           'Two of them are packed with orange forms that spill out and down to the floor. The other eighteen hold a few white forms or none.')
H = 900
room(c, 800)
window(c, 130, 400, 180, 250)
R = random.Random(21)

# the cabinet on its cupboard
X, Y, CW, CH, G = 520, 70, 176, 132, 14
COLS, ROWS = 5, 4
W, HT = COLS * (CW + G) + G, ROWS * (CH + G) + G
c.path([oval(X + W / 2, 880, W * .53, 18, 20)], mix(SHADOW, PAPER, .1))
c.shape(rect(X, Y, W, HT), WOOD, 4)
FULL = {(1, 1), (3, 2)}  # column, row
few = {(0, 0): 2, (2, 0): 1, (3, 0): 3, (4, 0): 1, (0, 1): 1, (2, 1): 3, (4, 1): 2, (0, 2): 3, (1, 2): 1, (2, 2): 2, (4, 2): 0, (0, 3): 1, (1, 3): 2, (2, 3): 0, (3, 3): 1, (4, 3): 2, (3, 1): 1}
cell = lambda i, j: (X + G + i * (CW + G), Y + G + j * (CH + G))
for j in range(ROWS):
    for i in range(COLS):
        x, y = cell(i, j)
        c.shape(rect(x, y, CW, CH), mix(BROWN, DARK, .35), 3.4)
        c.fill(sharp([(x + 3, y + CH - 3), (x + 22, y + CH - 24), (x + CW - 22, y + CH - 24), (x + CW - 3, y + CH - 3)]), mix(BROWN, WOOD, .35))
        for k in range(few.get((i, j), 0)):
            a, b, u = R.randint(14, 34), R.randint(16, 40), y + CH - 6 - k * 7
            c.shape(sharp([(x + a, u), (x + a + 12, u - 13), (x + CW - b, u - 13), (x + CW - b + 8, u)]), WHITE, 2.4)
c.shape(rect(X + 16, Y + HT, W - 32, 880 - Y - HT), mix(WOOD, DARK, .1), 4)
for i in range(3):
    a = X + 30 + i * (W - 60) / 3
    c.shape(rect(a, Y + HT + 26, (W - 60) / 3 - 8, 880 - Y - HT - 52), WOOD, 3)
    c.shape(oval(a + (W - 60) / 3 - 34, Y + HT + 90, 8), STEEL, 2.6)
c.shape(rect(X - 14, Y + HT - 4, W + 28, 22), mix(WOOD, WHITE, .2), 3.6)
c.shape(rect(X - 14, Y - 14, W + 28, 24), mix(WOOD, WHITE, .2), 3.6)


def form(x, y, deg, s=1, col=ORANGE):
    """One claim form with blank lines and boxes."""
    T = aff(x, y, deg, s)
    c.shape(sharp([(-34, -46), (34, -46), (34, 46), (-34, 46)]), col, 3, T)
    ln = mix(col, WHITE, .72) if col == ORANGE else mix(GREY, WHITE, .45)
    c.fill(rect(-24, -36, 28, 9), ln, T)
    for v in (-16, -4, 8, 20):
        c.fill(rect(-24, v, 48 - (v % 3) * 7, 4.5), ln, T)


for i, j in FULL:
    x, y = cell(i, j)
    for k in range(17):  # packed to the top
        a, b, u = R.randint(4, 12), R.randint(4, 14), y + CH - 3 - k * 7.2
        c.shape(sharp([(x + a, u), (x + a + 1, u - 7), (x + CW - b, u - 7), (x + CW - b, u)]), ORANGE if k % 4 else mix(ORANGE, WHITE, .3), 2)
    for dx, dy, d in ((34, 60, -14), (128, 52, 11), (82, 86, 3), (140, 118, 21), (42, 124, -9)):  # sliding out over the edge
        form(x + dx, y + dy, d, .82)
fx, fy = cell(3, 2)
form(fx + 66, fy + 172, 6, .82)
form(fx + 128, fy + 186, -16, .82)


def lying(x, y, k, s=1, col=ORANGE):
    """A form flat on the floor."""
    c.shape(sharp([(x - 44 * s, y + 13 * s), (x - 24 * s + k, y - 14 * s), (x + 48 * s + k, y - 12 * s), (x + 36 * s, y + 16 * s)]), col, 3)
    for v in (-5, 2, 9):
        c.ribbon([(x - 24 * s + k * .5, y + v * s - 1), (x + 24 * s + k * .5, y + v * s)], 3, mix(col, WHITE, .72), .9)


for x, y, k in ((1060, 922, 8), (1180, 906, -6), (1262, 944, 10), (820, 916, -4), (905, 948, 6)):
    lying(x, y, k)

# the clerk
c.path([oval(372, 966, 130, 18, 16)], mix(SHADOW, PAPER, .05))
clerk = Person(c, 372, 962, H, view='profile', face='right', who=41, sex='f', skin=1, hat='wrap', hat_col=NAVY, earring=CREAM, build='heavy', top='blouse', top_col=PALE, bottom_col=GREY, mood='worried',
               look=(790, 290), far=at(690, 306, 'pinch', 'sheet', ORANGE, item_scale=.9), near=at(486, 556, 'pinch', 'sheet', WHITE, item_scale=1.1))
clerk.draw()

# a low table with the forms still to sort
T = table(c, 120, 930, H, W=.62, D=.5, H=.62)
x, y = T.P(0, .62, 0)
for k in range(12):
    a, b = R.randint(-6, 6), R.randint(-6, 6)
    c.shape(sharp([(x - 82 + a, y - k * 9), (x - 81 + a, y - 9 - k * 9), (x + 82 + b, y - 9 - k * 9), (x + 82 + b, y - k * 9)]), WHITE, 2.2)
c.shape(sharp([(x - 82, y - 108), (x - 60, y - 134), (x + 70, y - 134), (x + 84, y - 108)]), WHITE, 3)
for v in (0, 1, 2):
    c.ribbon([(x - 50, y - 127 + v * 7), (x, y - 127 + v * 7), (x + 46 - v * 12, y - 127 + v * 7)], 3, mix(GREY, WHITE, .45), .9)
c.save(HERE / 'out' / '21.svg')
