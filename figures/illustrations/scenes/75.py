"""75: a guard keeps watch at a closed front gate while someone walks in by a new path through the hedge behind him."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'The guard stands for the fraud check. The gate is quiet, so all seems well, but a new path goes round it and nobody watches.'

c = Canvas('A new way in',
           'A guard stands beside the closed front gate of a compound and looks away to the left. '
           'Behind him, on the right, a man with a bag walks in along a new path through a gap in the hedge.')
rnd = random.Random(5)
hills(c, 330, 130, 6)
mast(c, 180, 300, 150)
mango(c, 1400, 415, 200)
school(c, 640, 425, 112, 6)
matoke(c, 1230, 440, 130)
mango(c, 120, 420, 180)
ground(c, 400, mix(OLIVE, PAPER, .62))

HEDGE = mix(OLIVE, PAPER, .12)


def hedge(x0, x1, y0, y1):
    """A clipped hedge: bumpy top, round ends, leaf marks."""
    n = max(3, round((x1 - x0) / 46))
    top = [(x0 + (x1 - x0) * i / n, y0 + rnd.uniform(-9, 9) + (12 if i % 2 else 0)) for i in range(n + 1)]
    c.shape([(x0 - 6, y1, 1), (x0 - 14, (y0 + y1) / 2)] + top + [(x1 + 14, (y0 + y1) / 2), (x1 + 6, y1, 1)], HEDGE, 3)
    for _ in range(int((x1 - x0) / 11)):
        x, y = rnd.uniform(x0 + 8, x1 - 18), rnd.uniform(y0 + 26, y1 - 14)
        c.ink([(x, y), (x + 7, y - 6), (x + 14, y)], 1.7, col=dark(OLIVE, .3))


# drive behind the gate, then the new path: the focal object
c.path([[(350, 610), (640, 610), (560, 432), (500, 432)]], mix(EARTH, PAPER, .35))
hedge(-40, 318, 392, 606)
hedge(690, 1010, 392, 606)
hedge(1262, 1560, 392, 606)
c.path([[(1262, 600), (1560, 600), (1560, 612), (1240, 612)], [(690, 600), (1016, 600), (1030, 612), (690, 612)]], dark(OLIVE, .25))

# road along the front
c.path([rect(-5, 612, 1510, 393)], mix(EARTH, PAPER, .5))
c.ribbon([(-5, 612), (750, 612), (1505, 612)], 1.6, LINE)
c.shape([(700, 1010, 1), (800, 880), (985, 740), (1060, 640), (1082, 560), (1088, 490), (1100, 424, 1), (1132, 424, 1), (1160, 490), (1195, 560), (1225, 640), (1210, 760), (1130, 890), (1090, 1010, 1)], ORANGE, 3)
for x, y in ((70, 700), (120, 900), (640, 720), (640, 900), (1290, 820), (1330, 950), (1360, 700)):
    c.hatch(x, y, 13, 0, 5, 9, -3, 1.6, col=LINE)
grass(c, 1250, 1500, 640, 9, 16, 3)
grass(c, 700, 990, 640, 8, 16, 4)

# gate posts and closed gates
for x in (342, 640):
    c.shape(rect(x - 27, 350, 54, 270), mix(STONE, PAPER, .15), 3.4)
    c.shape(rect(x - 36, 334, 72, 24), STONE, 3.4)
for a, b in ((372, 488), (494, 610)):
    c.shape(rect(a, 398, b - a, 200), mix(NAVY, PAPER, .22), 3.2)
    for i in range(1, 5):
        x = a + (b - a) * i / 5
        c.ribbon([(x, 402), (x, 594)], 2.4, NAVY, .95)
    c.ribbon([(a, 492), (b, 492)], 6, NAVY, .95)
c.shape(rrect(474, 478, 34, 26, 5), STEEL, 2.6)

c.path([oval(252, 966, 112, 16, 16)], mix(BROWN, EARTH, .55))
c.path([oval(1118, 742, 66, 9, 16)], dark(ORANGE, .3))
person(c, 1115, 740, 385, view='back_tq', face='left', pose='walk', who=27, skin=2, top='tshirt', top_col=CREAM, bottom_col=NAVY, look=(1000, 470),
       near=at(1168, 562, 'carry', 'bag', DARK, item_scale=1.15), far=at(1062, 560, 'relax'))
person(c, 250, 962, 620, view='tq', face='left', who=11, age='old', hair='cropped', hair_col=GREYHAIR, skin=4, hat='cap', hat_col=NAVY, top='shirt', top_col=PALE,
       bottom_col=NAVY, belt=DARK, mood='neutral', look=(20, 420), far=at(188, 696, 'relax'), near=at(276, 590, 'flat', angle=170))
c.save(HERE / 'out' / '75.svg')
