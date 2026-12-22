"""53: farmers and an extension officer look at the yellow lower leaf of a maize plant."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'Everyone has an answer for the yellow leaf. A good forum puts the best-tested answer first, not the one that was lucky with one vote.'

c = Canvas('Why is the lower leaf yellow?',
           'Three farmers stand round a tall maize plant in a field. An extension officer with a notebook points at one of its lowest leaves, which has turned deep yellow while the upper leaves are green.')


def leaf(x, y, dx, dy, tip, wd, col, w=3, ink=INK):
    """Long arching maize leaf from the stalk at (x, y): rises by dy, reaches dx, then droops by tip."""
    T = [i / 8 for i in range(9)] if w > 2 else [0, .3, .6, 1]
    P = [(x + dx * t, y - dy * math.sin(math.pi * min(1, t * .95)) + tip * t * t) for t in T]
    up, dn = [], []
    for i, (a, b) in enumerate(P):
        q, o = P[min(len(P) - 1, i + 1)], P[max(0, i - 1)]
        n = math.dist(q, o)
        k = wd * ((.45, .8, 1, 1, .92, .78, .56, .3, .02) if w > 2 else (.5, 1, .85, .02))[i]
        up.append((a - (q[1] - o[1]) / n * k, b + (q[0] - o[0]) / n * k))
        dn.append((a + (q[1] - o[1]) / n * k, b - (q[0] - o[0]) / n * k))
    if w > 2:
        c.shape(up + dn[::-1], col, w, ink=ink)
        c.ink(P, w * .7, col=ink)
    else:
        q = curve(up + dn[::-1], loop=True, step=3)
        c.path([q], col)
        c.ribbon(q, w, ink, loop=True)


def maize(x, y, s, col, ink=LINE, w=1.6, lower=None):
    """Maize plant about 700 s high with a tassel; lower = colour of the one low leaf on the right."""
    c.ribbon([(x, y), (x + 3 * s, y - 300 * s), (x, y - 610 * s)], 27 * s + w * 2, ink, .7)
    c.ribbon([(x, y), (x + 3 * s, y - 300 * s), (x, y - 610 * s)], 27 * s, mix(col, SAND, .35), .7)
    for i in range(5 if w > 2 else 0):
        c.ink([(x - 9 * s, y - (90 + i * 95) * s), (x + 12 * s, y - (92 + i * 95) * s)], w, col=ink)
    for a in (-60, -32, 0, 30, 58):
        c.ink([(x, y - 600 * s), (x + a * .5 * s, y - 665 * s), (x + a * s, y - (712 - abs(a) * .5) * s)], 6 * s + w * .6, col=mix(TAN, ink, .25))
    L = [(560, 120, 70, 40, 14), (515, -165, 90, 70, 18), (455, 200, 100, 90, 21), (385, -215, 100, 110, 23), (330, 200, 90, 70, 22), (270, -205, 70, 110, 21)]
    for u, dx, dy, tip, wd in L[::-1]:
        leaf(x + (4 if dx > 0 else -4) * s, y - u * s, dx * s, dy * s, tip * s, wd * s, mix(col, WHITE, .06 if dx > 0 else 0), w, ink)
    if lower:
        leaf(x + 5 * s, y - 215 * s, 235 * s, 48 * s, 70 * s, 22 * s, lower, w, ink)
    else:
        leaf(x + 5 * s, y - 200 * s, 170 * s, 40 * s, 90 * s, 17 * s, col, w, ink)


GREEN = '#6F8450'
hills(c, 330, 150, 12)
mango(c, 1330, 345, 62)
house(c, 1080, 345, 58, 7)
ground(c, 345, mix(EARTH, BROWN, .12))
for r, (y, s, n) in enumerate(((430, .27, 11), (540, .42, 9))):
    k = mix(GREEN, PAPER, .55 - r * .1)
    for i in range(n):
        maize((i - .3 + r * .4) * 1560 / n, y, s, k)
for y in (640, 730, 860, 985):  # ridges of earth
    c.ribbon([(-5, y + 6), (500, y - 6), (1000, y + 5), (1505, y - 4)], 2, mix(BROWN, EARTH, .4), .8)

H = 640
for x, y in ((165, 905), (420, 965), (1108, 960), (1420, 890)):
    c.path([oval(x, y, 105, 15)], mix(SHADOW, EARTH, .3))
person(c, 165, 900, H, view='tq', face='right', who=22, age='old', hair='balding', beard='full', skin=3, mood='concentrating', top='shirt', top_col=CREAM, bottom_col=BROWN,
       look=(880, 700), far=at(262, 640, 'relax'), near=at(118, 640, 'relax'))
person(c, 1415, 885, H, view='tq', face='left', who=19, sex='f', hat='wrap', hat_col=MAROON, skin=2, mood='puzzled', top='blouse', top_col=PALE, bottom_col=MAROON,
       look=(900, 700), far=at(1348, 612, 'relax'), near=at(1440, 630, 'relax'))
maize(740, 935, 1.13, GREEN, INK, 3.4, '#E6B422')
c.path([[(660, 940), (690, 920), (740, 912), (795, 922), (825, 942), (740, 952)]], mix(BROWN, EARTH, .3))
person(c, 420, 960, H, view='profile', who=31, sex='f', hair='bun', skin=1, mood='speaking', top='dress', top_col=OLIVE, look=(880, 700),
       near=at(575, 625, 'open', angle=10), far=at(420, 640))
person(c, 1108, 955, H, view='profile', face='left', who=12, skin=2, mood='speaking', top='shirt', top_col=WHITE, bottom_col=NAVY, belt=DARK, lean=20, look=(960, 700),
       near=at(964, 668, 'point', angle=170), far=at(1020, 575, 'grip', 'book', NAVY))
c.save(HERE / 'out' / '53.svg')
