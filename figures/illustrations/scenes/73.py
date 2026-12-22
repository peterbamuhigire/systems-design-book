"""73: a trader tosses a coin beside two piles of beans that are nearly the same size."""
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'The piles stand for the scores of two models. One looks slightly bigger, but with so small a gap, a coin would choose equally well.'

c = Canvas('Two piles and a coin',
           'At an open-air market an old trader on a stool tosses a coin and watches it in the air. Two almost equal heaps of beans lie on a mat in front of him. '
           'A shopper with a basket watches the coin too.')
hills(c, 300, 130, 9)
mango(c, 1440, 420, 200)
mango(c, 30, 420, 170)
ground(c, 420)
stall(c, 260, 480, 240, W=2.2, goods=OLIVE, ink=LINE, seed=3, under=lambda: person(c, 260, 478, 240, **someone(9, view="front")))
stall(c, 1290, 500, 290, W=2.2, goods=MAROON, ink=LINE, seed=8, under=lambda: person(c, 1290, 498, 290, **someone(14, view="tq")))
person(c, 790, 500, 230, **someone(21, view='profile', face='left', pose='walk', near=at(812, 400, 'relax')))

person(c, 1010, 806, 660, view='tq', face='left', who=5, sex='f', hair='puff', skin=1, mood='pleased', top='gomesi', top_col=PALE, belt=NAVY, look=(660, 150),
       near=at(1080, 520, 'grip', 'basket'))
c.shape(sharp([(610, 800), (1400, 800), (1480, 960), (560, 960)]), mix(TAN, WHITE, .25), 4)
for i in range(5):
    c.ink([(603 - i * 9, 826 + i * 27), (1412 + i * 14, 826 + i * 27)], 1.6, col=mix(TAN, BROWN, .4))
R = random.Random(73)


def heap(x, y, r, h):
    """a heap of beans, base middle at (x, y)"""
    c.fill(oval(x + 8, y + 4, r * 1.1, 24), mix(TAN, BROWN, .35))
    prof = [(x - r, y), (x - r * .82, y - h * .22), (x - r * .5, y - h * .66), (x - r * .18, y - h * .95), (x + r * .1, y - h), (x + r * .42, y - h * .76), (x + r * .8, y - h * .26), (x + r, y), (x + r * .6, y + 20), (x, y + 28), (x - r * .6, y + 20)]
    c.shape(prof, dark(MAROON, .45), 4)
    got = []
    for _ in range(9000):
        u, v = R.uniform(-1, 1), R.random()
        px, py = x + u * r * .97, y + 22 - v * (h + 10)
        if abs(u) < 1.02 - v * .98 and all(((px - a) / 21) ** 2 + ((py - b) / 13) ** 2 > 1 for a, b in got):
            got.append((px, py))
    A = []
    for a, b in got:
        T = aff(a, b, R.uniform(-60, 60))
        A.append([T(p) for p in oval(0, 0, 10, 6.4, 6)])
    c.path([curve([(p[0], p[1] + 1.8) for p in q], loop=True, step=9) for q in A], INK)
    c.path([curve(q, loop=True, step=9) for q in A], mix(MAROON, SAND, .5))


heap(812, 895, 165, 172)
heap(1218, 895, 170, 180)

c.fill(oval(350, 965, 210, 20), mix(EARTH, SHADOW, .4))
chair(c, 300, 960, 800, yaw=90, kind='stool')
person(c, 300, 960, 830, view='profile', face='right', pose='sit', who=4, age='old', skin=3, hat='kufi', beard='full', hair_col=GREYHAIR, mood='pleased', top='kanzu', top_col=WHITE, bottom_col=WHITE,
       look=(655, 140), near=at(585, 470, 'open', angle=-12), far=at(490, 672, 'flat'))
c.shape(oval(655, 140, 44, 40), ORANGE, 5)
c.ink(oval(655, 140, 31, 28), 3, col=CREAM, closed=True)
c.fill(sharp([(655, 122), (669, 140), (655, 158), (641, 140)]), CREAM)
for dx, a, b in ((-24, 200, 375), (0, 212, 400), (24, 200, 375)):
    c.ink([(655 + dx, a), (650 + dx * .8, (a + b) / 2), (640 + dx * .6, b)], 3, col=GREY)
c.save(HERE / 'out' / '73.svg')
