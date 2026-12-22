"""13: a small lorry under far too large a load, beside equal handcarts that are added one by one."""
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'One lorry can carry only so much. Small carts can join one at a time as the load grows, and so can servers.'

c = Canvas('One overloaded lorry, many small carts',
           'In a market yard an old lorry stands under a load of sacks far too high for it. Beside it is a line of equal handcarts, each with the same two sacks. '
           'A worker pushes one more cart up to the end of the line.')
H = 460
HC = 400  # the carts, small enough to leave a gap between one and the next

hills(c, 330, 150, 11)
mango(c, 1420, 372, 120)
shops(c, 740, 1560, 372, 118, 6, 8)
ground(c, 372)
c.ribbon([(-5, 372), (750, 372), (1505, 372)], 1.8, LINE)
for x, y in ((760, 420), (1080, 455), (1390, 430), (120, 650), (1330, 640), (760, 660)):
    c.hatch(x, y, 13, 0, 6, 9, -2, 1.5, col=LINE)

# the lorry, side on, squatting under its load
HL = 280
V = vehicle(c, 560, 575, HL, 'lorry', 90, ORANGE, cargo=None)
m = HL / 1.7
r = random.Random(5)
back, front, deck = 560 - 3.3 * m, 560 + 1.28 * m, 575 - 1.0 * m
c.shape(rect(back, deck, front - back, 26), ORANGE, 4)
n, y = 8, deck
while n > 2:  # rows of sacks, each a little narrower and more uneven
    w = (front - back) / 8
    x0 = (back + front) / 2 - n * w / 2 + r.uniform(-14, 14)
    for i in range(n):
        x, t = x0 + (i + .5) * w, r.uniform(-4, 4)
        col = (SAND, CREAM, mix(TAN, PAPER, .3))[r.randrange(3)]
        c.shape([(x - w * .52, y - 4 + t), (x - w * .5, y - 48 + t), (x, y - 56 + t), (x + w * .5, y - 47 + t), (x + w * .52, y - 5 + t), (x, y + 2 + t)], col, 3)
        c.hatch(x - 10, y - 40 + t, 9, 1, 3, 2, 14, 1.4)
    y -= 47
    n -= 1
for u in (.2, .5, .8):  # ropes over the load
    x = back + (front - back) * u
    c.ribbon([(x, deck + 8), (x + (.5 - u) * 30, deck - 130), ((back + front) / 2 + (u - .5) * 170, y + 2)], 5, BROWN, .9)


def cart(x, y, h):
    """A two-wheeled handcart with two sacks, handles to the right. Returns the handle point."""
    s = Cam(c, x, y, h, 0)
    k = s.m
    P = lambda a, b: (x + a * k, y - b * k)
    c.path([oval(x, y + 2, .75 * k, .06 * k, 14)], mix(SHADOW, PAPER, .05))
    for e in (-1, 1):
        a, b = P(e * .33, .62)
        c.shape([(a - .33 * k, b), (a - .31 * k, b - .42 * k), (a - .05 * k, b - .5 * k), (a + .08 * k, b - .5 * k), (a + .31 * k, b - .42 * k), (a + .33 * k, b)], (CREAM, SAND)[e > 0], 3.4)
        c.hatch(a - .06 * k, b - .43 * k, .06 * k, 0, 3, 1, .1 * k, 1.6)
    c.shape(sharp([P(-.66, .64), P(.66, .64), P(.66, .55), P(-.66, .55)]), WOOD, 3.6)
    c.shape(sharp([P(.56, .63), P(1.02, .9), P(1.04, .85), P(.58, .56)]), WOOD, 3.2)
    c.shape(sharp([P(.5, .56), P(.56, .56), P(.56, .08), P(.5, .08)]), dark(WOOD, .1), 3)
    o = [P(-.12 + .3 * math.cos(i * math.tau / 26), .3 + .3 * math.sin(i * math.tau / 26)) for i in range(26)]
    c.ribbon(o + [o[0]], .06 * k, DARK, loop=True)
    for i in range(6):
        a = i * math.tau / 6 + .2
        c.ribbon([P(-.12, .3), P(-.12 + .27 * math.cos(a), .3 + .27 * math.sin(a))], 3, WOOD, .9)
    c.shape(oval(*P(-.12, .3), .05 * k), WOOD, 2.6)
    return P(.99, .87)


# someone who looks up at the load
person(c, 1415, 640, 330, view='tq', face='left', who=8, sex='m', age='old', hair='balding', beard='goatee', skin=2, top='shirt', top_col=PALE, bottom_col=GREY, mood='worried',
       look=(560, 60), near=at(1438, 494, 'relax'), far=at(1366, 462, 'open', angle=-150))

# the line of carts, each the same, and the one being added
for x in (180, 605):
    cart(x, 945, HC)
gx, gy = (1030 + .99 * HC / 1.7, 945 - .87 * HC / 1.7)
w = Person(c, gx + 44, 950, H * 1.08, view='profile', face='left', pose='walk', step=.8, lean=9, who=11, sex='f', hat='wrap', hat_col=NAVY, skin=3, top='tshirt', top_col=OLIVE,
           bottom='trousers', bottom_col=NAVY, mood='pleased', look=(610, 800), near=at(gx, gy, 'grip', angle=165), far=at(gx - 14, gy + 8, 'grip', angle=165))
w.far()
w.body()
cart(1030, 945, HC)
w.near()
c.save(HERE / 'out' / '13.svg')
