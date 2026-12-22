"""Chapter 17: a farmer stands between a shelf of cards tied by strings and a shelf of full folders."""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = "On the left, the cooperative's card is written once and strings lead to it. On the right, every folder carries its own copy."

c = Canvas('Cards on strings, folders on shelves',
           'A farmer stands between two tall shelves with a basket of maize and an open sack of coffee. On the left shelf one large card is tied by strings to '
           'three smaller cards, and those to eight more. The right shelf is packed with thick folders, all with the same blue label.')
H = 830
room(c, 770)
iron(c, -40, 1540, -40, 40, 0, 2)
c.ribbon([(-5, 56), (750, 56), (1505, 56)], 9, mix(WOOD, PAPER, .35), .95)


def frame(x, w, y, h, boards):
    """An open bookcase seen from the front."""
    c.path([oval(x + w / 2, y + h + 6, w * .54, 16, 16)], mix(SHADOW, PAPER, .1))
    c.shape(rect(x, y, w, h), mix(WOOD, DARK, .2), 4)
    c.fill(rect(x + 18, y + 18, w - 36, h - 36), mix(WOOD, PAPER, .55))
    for b in boards:
        c.shape(rect(x + 14, b, w - 28, 16), WOOD, 3)
    c.shape(rect(x, y, 18, h), WOOD, 3.4)
    c.shape(rect(x + w - 18, y, 18, h), WOOD, 3.4)
    c.shape(rect(x - 8, y - 6, w + 16, 24), WOOD, 3.6)
    c.shape(rect(x, y + h - 26, w, 26), WOOD, 3.4)


def card(x, y, w, h, bar=None, n=2):
    """A card standing on a board; y is its foot. A hole at the top takes the string."""
    c.shape(rect(x - w / 2, y - h, w, h), WHITE, 3)
    if bar:
        c.fill(rect(x - w * .38, y - h * .72, w * .76, h * .26), bar)
    for i in range(n):
        yy = y - h * (.34 - i * .17) if bar else y - h * (.56 - i * .2)
        c.ribbon([(x - w * .36, yy), (x, yy), (x + w * (.34 - .16 * i), yy)], 4, mix(GREY, WHITE, .45), .9)


# the shelf of cards: one cooperative, three farmers, eight listings
X, W = 50, 500
frame(X, W, 120, 690, (320, 540))
coop, farmers, lots = (300, 320), [(140, 540), (300, 540), (460, 540)], [(x, 784) for x in (102, 159, 216, 273, 330, 387, 444, 501)]
card(*coop, 190, 128, NAVY)
for p in farmers:
    card(*p, 92, 88)
for p in lots:
    card(*p, 46, 78)


def string(a, b, sag):
    c.ribbon(curve([a, ((a[0] + b[0]) / 2 + sag, (a[1] + b[1]) / 2 + 12), b]), 9, INK, .95)
    c.ribbon(curve([a, ((a[0] + b[0]) / 2 + sag, (a[1] + b[1]) / 2 + 12), b]), 5.5, ORANGE, .95)
    for q in (a, b):
        c.shape(oval(*q, 7), ORANGE, 2.4)


for i, p in enumerate(farmers):
    string((240 + i * 60, 308), (p[0], p[1] - 76), (-14, 4, 14)[i])
for i, p in enumerate(lots):
    f = (0, 0, 0, 1, 1, 2, 2, 2)[i]
    n = (0, 1, 2, 0, 1, 0, 1, 2)[i]
    string((farmers[f][0] + (n - (.5 if f == 1 else 1)) * 28, 528), (p[0], p[1] - 68), (-5, 3, 6, -5, 5, -6, -3, 5)[i])

# the shelf of folders: each one thick with its own copy of everything
X = 950
frame(X, W, 120, 690, (320, 540))
cols = (SAND, TAN, CREAM)
for r, y in enumerate((320, 540, 784)):
    x = X + 26
    for i in range(6):
        w, h = 68 + (i * 5 + r * 3) % 9, 132 + (i * 17 + r * 29) % 18
        for k in range(3):  # sheets swelling out of the top
            u = (k * 7 + i * 5) % 6
            c.shape(sharp([(x + 7 + k * 3, y - h + 14), (x + 6 + k * 3, y - h - 17 + k * 5 - u), (x + w - 14 + k * 3, y - h - 19 + k * 5 + u), (x + w - 12 + k * 3, y - h + 14)]), WHITE, 2)
        c.shape([(x + 2, y, 1), (x, y - h * .5), (x + 3, y - h + 12, 1), (x + 5, y - h, 1), (x + w * .42, y - h, 1), (x + w * .5, y - h + 12, 1), (x + w - 3, y - h + 12, 1),
                 (x + w, y - h * .5), (x + w - 2, y, 1)], cols[(i + r) % 3], 3.2)
        c.shape(rect(x + 10, y - h * .78, w - 20, h * .46), WHITE, 2.4)
        c.fill(rect(x + 16, y - h * .72, w - 32, h * .17), NAVY)
        c.ribbon([(x + 17, y - h * .43), (x + w / 2, y - h * .43), (x + w - 20, y - h * .43)], 3.4, mix(GREY, WHITE, .45), .9)
        x += w + 1.5

# the farmer, with the produce
c.path([oval(748, 962, 130, 18, 16)], mix(SHADOW, PAPER, .1))
person(c, 748, 958, H, view='tq', face='left', who=14, sex='m', age='adult', skin=3, hair='cropped', beard='goatee', top='shirt', top_col=OLIVE, bottom_col=GREY, mood='puzzled',
       look=(430, 380), far=at(474, 410, 'point', flip=True), near=at(822, 634, 'relax'))


def cob(x, y, deg):
    T = aff(x, y, deg, 1.25)
    c.shape([(-10, -34), (0, -42), (10, -34), (13, -4), (9, 26), (-9, 26), (-13, -4)], '#E3C46A', 2.8, T)
    for a in (-6, 0, 6):
        c.ink([(a, -34), (a * 1.25, 14)], 1.4, T, mix(BROWN, WHITE, .2), end=.9)
    for a in (-24, -14, -4, 6):
        c.ink([(-10, a), (10, a)], 1.2, T, mix(BROWN, WHITE, .2), end=.9)
    c.shape([(-14, 4), (-4, 22), (0, 14), (5, 23), (15, 2), (13, 30), (0, 42), (-12, 31)], OLIVE, 2.6, T)


c.path([oval(600, 966, 108, 14, 16)], mix(SHADOW, PAPER, .1))
for x, y, d in ((545, 872, -28), (578, 860, -9), (612, 858, 8), (648, 866, 26), (562, 884, -14), (598, 880, 3), (634, 884, 15)):
    cob(x, y, d)
c.shape([(508, 888, 1), (692, 888, 1), (676, 950), (658, 966, 1), (542, 966, 1), (524, 950)], TAN, 4)
for i in range(8):
    c.ink([(524 + i * 22, 896), (536 + i * 18.5, 960)], 2, end=.9)
for y in (912, 936):
    c.ink([(514 + (y - 888) * .25, y), (600, y + 4), (686 - (y - 888) * .25, y)], 2, end=.9)
c.shape(rrect(500, 880, 200, 16, 7), mix(TAN, WHITE, .2), 3.4)

c.path([oval(912, 972, 104, 13, 16)], mix(SHADOW, PAPER, .1))
c.shape([(836, 846, 1), (988, 846, 1), (1000, 900), (992, 962), (968, 974), (912, 976), (856, 974), (832, 960), (824, 900)], SAND, 4)
c.shape(oval(912, 846, 78, 25, 16), mix(SAND, DARK, .3), 3.6)
for i in range(34):  # dried coffee, heaped
    a, r = i * 2.4, (i / 34) ** .5
    x, y = 912 + math.cos(a) * r * 62, 838 + math.sin(a) * r * 16 - (1 - r) * 14
    c.shape(oval(x, y, 9, 6.5, 8), mix(OLIVE, CREAM, .45), 1.8)
    c.ink([(x - 5, y), (x + 5, y)], 1.2, end=.9)
c.shape([(832, 842), (838, 862), (870, 878), (912, 882), (956, 878), (988, 862), (992, 842), (984, 850), (952, 868), (912, 872), (872, 868), (840, 850)], mix(SAND, WHITE, .3), 3)
for y in (906, 936):
    c.hatch(846, y, 12, 0, 3, 5, 16, 1.6)
c.save(HERE / 'out' / '17.svg')
