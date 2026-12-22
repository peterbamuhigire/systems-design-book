"""35: a health worker gives a seated villager a short slip; a very long strip hangs from the other hand and trails away."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'A long web address could fill the message. A short code leaves room for the words and still leads to the same page.'

c = Canvas('The short slip and the long strip',
           'Outside a village clinic a health worker hands a short orange slip to an older woman seated on a bench. From the health worker\'s other hand hangs a paper strip so long '
           'that it trails away in waves along the ground.')
H = 700

hills(c, 330, 120, 5)
mango(c, 1330, 385, 190)
house(c, 520, 392, 175, 8, CREAM)
matoke(c, 1010, 390, 120)
ground(c, 390)
c.ribbon([(-5, 390), (750, 392), (1505, 389)], 1.8, LINE)
grass(c, 0, 1500, 440, 12, 12, 3)
for x, y in ((120, 520), (900, 500), (1380, 610)):
    c.hatch(x, y, 12, 0, 6, 7, -2, 1.3, col=LINE)


def strip(q, wd):
    """Paper band along q; wd(i) = half width vector at each point."""
    q = curve(q)
    n = len(q)
    A = [(x - wd(i / n)[0], y - wd(i / n)[1]) for i, (x, y) in enumerate(q)]
    B = [(x + wd(i / n)[0], y + wd(i / n)[1]) for i, (x, y) in enumerate(q)]
    c.path([A + B[::-1]], WHITE)
    for k in (A, B):
        c.ribbon(k, 3, INK, .9)
    for e in (0, -1):
        c.ribbon([A[e], q[e], B[e]], 3, INK, .9)
    for i in range(6, n - 6, 5):
        (x, y), (u, v) = q[i], wd(i / n)
        c.ribbon([(x - u * .6, y - v * .6), (x, y), (x + u * (.6 if i % 3 else .2), y + v * (.6 if i % 3 else .2))], 2, GREY)


for x, y, r in ((560, 905, 150), (1090, 895, 230)):
    c.path([oval(x, y, r, 17, 20)], mix(SHADOW, PAPER, .25))

# the strip on the ground, then the part that hangs
strip([(318, 936), (420, 948), (560, 962), (720, 940), (860, 938), (980, 960), (1130, 972), (1290, 950), (1400, 930), (1530, 938)], lambda t: (3, 18))
bench = table(c, 1100, 900, H, 1.5, .42, .45, 0, kind='bench')
old = Person(c, 1070, 900, H, view='profile', face='left', pose='sit', who=7, sex='f', age='old', hat='wrap', hat_col=MAROON, skin=3, mood='pleased',
             top='blouse', top_col=CREAM, bottom_col=NAVY, look=(770, 505), near=at(848, 575, 'open', angle=190), far=at(930, 660, 'flat', angle=170))
old.draw()
worker = Person(c, 575, 905, H, view=52, face='right', who=4, sex='f', hair='bun', skin=1, mood='speaking', top='shirt', top_col=PALE, bottom_col=GREY,
                look=(1010, 440), near=at(372, 560, 'pinch', angle=150), far=at(768, 548, 'pinch', 'slip', ORANGE, angle=5, item_scale=2.3))
worker.far().body()
strip([(364, 548), (354, 620), (358, 700), (344, 790), (350, 870), (342, 936)], lambda t: (22, 2))
worker.near()
c.save(HERE / 'out' / '35.svg')
