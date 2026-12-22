"""31: two gate attendants send two waiting minibuses to the same empty bay."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'Two attendants send two minibuses to the same empty bay. Each is sure that the bay is free.'

c = Canvas('One empty bay, two attendants',
           'A taxi park seen from the gate. Four minibuses are parked and one bay between them is empty. A driver waits on each side while two attendants, '
           'who do not look at each other, both point at the same empty bay.')

hills(c, 300, 170, 4)
mast(c, 1010, 205, 170)
for x, h in ((640, 34), (860, 28), (1400, 36)):
    mango(c, x, 215, h)
matoke(c, 330, 225, 60)
shops(c, -60, 760, 300, 92, 5, 2)
shops(c, 790, 1560, 300, 92, 5, 7)
ground(c, 300)
c.ribbon([(-5, 300), (750, 300), (1505, 300)], 1.8, LINE)

# the row of bays; the empty one is the focal object
for a, b in ((-60, 230), (230, 560), (940, 1270), (1270, 1560)):
    d = 40 if b < 700 else -40
    c.path([[(a + d, 372), (b + d * .8, 372), (b, 520), (a, 520)]], mix(STONE, PAPER, .45))
c.shape([(618, 372, 1), (882, 372, 1), (950, 520, 1), (550, 520, 1)], ORANGE, 3)
for e in (-1, 1):
    c.path([[(750 + e * 132, 372), (750 + e * 144, 372), (750 + e * 217, 520), (750 + e * 198, 520)]], WHITE)
c.path([[(690, 376), (810, 376), (812, 388), (688, 388)]], WHITE)

for x, a, col in ((165, 14, CREAM), (420, 9, PALE), (1080, -9, CREAM), (1335, -14, DUST)):
    vehicle(c, x, 470, 118, 'minibus', a, col, w=.9)

# the two waiting minibuses, driver's side and passenger's side
vehicle(c, 120, 720, 190, 'minibus', 62, WHITE, driver=dict(who=6, top_col=OLIVE, skin=3, look=(700, 450)))
vehicle(c, 1400, 720, 190, 'minibus', -52, WHITE, driver=dict(who=9, top_col=MAROON, skin=1, look=(800, 450)))
for x, y in ((640, 640), (860, 700), (700, 800), (930, 900), (560, 930)):
    c.hatch(x, y, 11, 0, 6, 7, -2, 1.3, col=LINE)

# attendants
for x, y in ((505, 962), (1005, 975)):
    c.path([oval(x, y, 95, 15, 16)], mix(SHADOW, PAPER, .3))
person(c, 500, 960, 500, view='back_tq', face='right', who=2, skin=3, top='shirt', top_col=PALE, bottom_col=NAVY, hat='cap', hat_col=GREY,
       near=at(660, 560, 'point'), far=at(420, 740, 'grip', 'book'))
person(c, 1010, 972, 500, view='tq', face='left', who=5, sex='f', hair='braids', skin=1, top='tshirt', top_col=NAVY, bottom_col=SAND, mood='speaking',
       look=(760, 470), far=at(850, 600, 'point'), near=at(1035, 745, 'relax'))
c.save(HERE / 'out' / '31.svg')
