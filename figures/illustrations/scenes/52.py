"""52: a house painter and an employer at her gate raise a hand to each other across the street."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'The painter wants the work and the employer wants the painter. Both say yes at the same moment, and the service must record one match.'

c = Canvas('Two hands, one agreement',
           'A house painter in the foreground, seen from behind with a brush and a tin of paint, raises a hand. Across the street a woman at the open gate of her house raises her hand in reply.')


def wave(x, y, r, a0, a1):
    """Two short curved strokes beside each side of a waving hand: the focal pair."""
    for s in (a0, a1):
        for k in (1.05, 1.5):
            c.ribbon([(x + r * k * math.cos(math.radians(s + d)), y + r * k * math.sin(math.radians(s + d))) for d in range(-24, 25, 6)], r * .23, ORANGE, .5)


hills(c, 300, 180, 9)
mango(c, 130, 380, 75)
mango(c, 1440, 400, 90)
ground(c, 380)
house(c, 985, 400, 150, 7)
# compound wall with an open gate
for x0, x1 in ((-20, 800), (1175, 1520)):
    c.shape(rect(x0, 210, x1 - x0, 270), mix(SAND, PAPER, .35), 2.4, ink=LINE)
    c.shape(rect(x0 - 4, 198, x1 - x0 + 8, 18), mix(STONE, PAPER, .2), 2.4, ink=LINE)
for x in (800, 1130):
    c.shape(rect(x, 172, 46, 308), mix(STONE, PAPER, .1), 2.8, ink=LINE)
    c.shape(rect(x - 8, 160, 62, 18), STONE, 2.8, ink=LINE)
for a, b in ((846, 800), (1130, 1176)):  # the two leaves folded inwards
    d = 34 if a < 1000 else -34
    c.shape([(a, 205, 1), (a + d, 222, 1), (a + d, 452, 1), (a, 480, 1)], mix(NAVY, PAPER, .35), 2.4, ink=LINE)
c.path([[(846, 480), (1130, 480), (1180, 540), (800, 540)]], mix(EARTH, PAPER, .2))
road(c, 545, 770)
grass(c, 20, 780, 492, 9, 14, 4)
grass(c, 1200, 1490, 492, 5, 14, 6)

c.path([oval(1010, 508, 74, 10)], mix(SHADOW, EARTH, .4))
e = person(c, 1010, 506, 400, view='tq', face='left', who=15, sex='f', hair='puff', skin=2, mood='pleased', top='blouse', top_col=CREAM, bottom_col=MAROON, look=(480, 420),
           far=at(888, 176, 'raise', angle=-95, flip=True), near=at(1052, 330, 'relax'))
wave(886, 168, 38, 180, 0)

c.path([oval(470, 975, 150, 22)], mix(SHADOW, EARTH, .4))
p = person(c, 460, 972, 700, view='back_tq', face='right', who=4, skin=3, top='tshirt', top_col=WHITE, bottom_col=GREY, hat='cap', hat_col=NAVY, look=(1000, 200),
           far=at(630, 385, 'raise', angle=-85, flip=True), near=at(372, 645, 'grip', 'brush', PALE, angle=100, item_angle=150, item_scale=1.5))
wave(616, 374, 62, 180, 0)
for x, y, r in ((500, 545, 7), (500, 590, 5), (505, 470, 6), (478, 850, 6), (512, 780, 8), (450, 565, 4)):  # splashes of paint on the clothes
    c.fill(oval(x, y, r, r * .8), mix(PALE, NAVY, .25))
# stepladder
for a, b in (((262, 948), (200, 420)), ((150, 958), (222, 420)), ((330, 935), (262, 420))):
    c.ribbon([a, lerp(a, b, .5), b], 19, INK, .95)
    c.ribbon([a, lerp(a, b, .5), b], 12, TAN, .95)
for i in range(6):
    t = (i + .6) / 6.4
    a, b = lerp((62, 975), (190, 420), t), lerp((150, 958), (222, 420), t)
    c.shape([(a[0], a[1], 1), (b[0], b[1], 1), (b[0], b[1] + 13, 1), (a[0], a[1] + 13, 1)], WOOD, 3)
c.ribbon([(62, 980), (126, 700), (190, 420)], 19, INK, .95)
c.ribbon([(62, 980), (126, 700), (190, 420)], 12, TAN, .95)
c.shape([(176, 404, 1), (268, 404, 1), (276, 424, 1), (170, 424, 1)], WOOD, 3.4)
# tin of paint with its wire handle
x, y = 730, 965
c.path([oval(x + 8, y + 2, 86, 16)], mix(SHADOW, EARTH, .4))
c.ink([(x - 58, y - 108), (x - 40, y - 170), (x + 10, y - 186), (x + 48, y - 160), (x + 58, y - 108)], 4)
c.shape([(x - 60, y - 112, 1), (x + 60, y - 112, 1), (x + 55, y, 1), (x, y + 12), (x - 55, y, 1)], STEEL, 4)
c.shape(oval(x, y - 112, 60, 15), PALE, 4)
c.fill([(x - 44, y - 104, 1), (x - 20, y - 100, 1), (x - 22, y - 60), (x - 32, y - 52), (x - 40, y - 66)], PALE)
c.save(HERE / 'out' / '52.svg')
