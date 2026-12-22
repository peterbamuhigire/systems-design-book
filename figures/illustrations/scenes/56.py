"""56: a family watches a film at dusk while film reels are carried from a van to a local shop."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = "Film reels reach the shop at night, ready for tomorrow's viewers. A film service also fills its local servers overnight."

NIGHT = '#8FA3B8'
c = Canvas('Tonight\'s films, delivered early',
           'Night in a small town. On the left a family of four, seen from behind, watches a film on a small television in a lit room. On the right a man carries three film reels from the open back of a van '
           'to a shop, where the shopkeeper waits at the lit door.', bg=NIGHT)

# evening sky and street
c.path([rect(0, 0, 1500, 330)], NIGHT)
c.path([[(0, 210), (400, 190), (900, 215), (1500, 195), (1500, 420), (0, 420)]], mix(NIGHT, SAND, .45))
c.shape(oval(905, 92, 27, 27, 14), PAPER, 2, ink=LINE)
c.path([oval(917, 85, 23, 24, 14)], NIGHT)
paint = c.path
c.path = lambda subs, fill: paint(subs, mix(fill, '#5E7288', .42))  # things in the dusk are darker and bluer
hills(c, 360, 110, 3)
shops(c, 700, 1130, 420, 150, 2, 4, False)
mango(c, 860, 440, 60)
ground(c, 420)
c.path = paint
c.path([rect(0, 420, 1500, 590)], mix(EARTH, '#5E7288', .36))

# the shop, lit from inside
LIT = '#F6E3B4'
c.shape(rect(1130, 130, 400, 520), mix(CREAM, '#5E7288', .3), 3)
c.shape([(1096, 150, 1), (1130, 70, 1), (1530, 70, 1), (1530, 150, 1)], mix(STEEL, '#40546A', .4), 3)
for i in range(12):
    c.ink([(1130 + i * 34, 74), (1104 + i * 36, 148)], 1.6)
c.shape(rect(1205, 250, 190, 400), LIT, 3.4)
with c.clip(rect(1207, 252, 186, 396)):
    shelf(c, 1310, 560, 420, W=.8, H=1.1, rows=4, ink=LINE, seed=5, col=mix(WOOD, LIT, .5))
c.path([[(1205, 650), (1395, 650), (1440, 760), (1120, 760)]], mix(LIT, EARTH, .35))
c.shape(rect(1122, 646, 420, 16), mix(STONE, '#5E7288', .3), 2.6)

# the van, back doors open
V = mix(WHITE, '#5E7288', .2)
vehicle(c, 875, 690, 330, 'van', 180, V)
c.path([oval(875, 752, 190, 10)], mix(BROWN, '#5E7288', .5))
for x in (750, 1000):  # rear tyres below the body
    c.shape([(x - 28, 704, 1), (x + 28, 704, 1), (x + 27, 742), (x + 20, 752), (x - 20, 752), (x - 27, 742)], DARK, 4)
c.shape(rrect(722, 268, 306, 400, 10), dark(NAVY, .35), 4)  # the load space, with more cans of film on a rack
VI = dark(NAVY, .35)
for q, k in (([(728, 274), (764, 312), (764, 628), (728, 662)], .24), ([(1022, 274), (986, 312), (986, 628), (1022, 662)], .24),
             ([(728, 274), (1022, 274), (986, 312), (764, 312)], .12), ([(728, 662), (1022, 662), (986, 628), (764, 628)], .4)):   # side walls, roof and floor run back
    c.shape(sharp(q), mix(VI, STEEL, k), 2.6)
for x in (735, 1015):                                                  # tail lights
    c.shape(rrect(x - 9, 674, 18, 24, 5), MAROON, 2.6)
for y in (420, 524, 628):
    c.shape(rect(764, y, 222, 9), GREY, 2.4)
    for i in range(4):
        c.shape(rrect(772 + i * 53, y - 58, 46, 57, 6), mix(STEEL, '#40546A', .15 * (i % 3)), 2.6)
for a, b in ((722, 680), (1028, 1070)):  # the two doors, swung out
    c.shape([(a, 268, 1), (b, 246, 1), (b, 704, 1), (a, 668, 1)], V, 4)
person(c, 1345, 655, 330, view='tq', face='left', who=18, sex='f', hat='hijab', hat_col=NAVY, skin=1, mood='pleased', top='blouse', top_col=PALE, bottom_col=MAROON, look=(1130, 560),
       far=at(1268, 498, 'open', angle=170), near=at(1372, 520, 'relax'))


def reel(k, x, y, r, col):
    """Film reel facing us: rim, hub and five round windows."""
    k.shape(oval(x, y, r, r, 18), col, 4)
    for i in range(5):
        a = math.radians(i * 72 - 90)
        k.shape(oval(x + r * .58 * math.cos(a), y + r * .58 * math.sin(a), r * .23, r * .23, 9), mix(ORANGE, WHITE, .78), 2.6)
    k.shape(oval(x, y, r * .13, r * .13, 8), DARK, 2)


c.path([oval(1070, 928, 110, 16)], mix(BROWN, EARTH, .3))
m = Person(c, 1060, 925, 520, view='profile', face='right', pose='walk', step=.7, who=14, skin=3, hat='cap', hat_col=OLIVE, mood='concentrating', top='shirt', top_col=CREAM, bottom_col=NAVY, look=(1330, 420),
           near=at(1172, 655, 'grip', angle=10), far=at(1200, 646, 'grip', angle=10))
m.far()
m.body()
reel(c, 1236, 575, 60, dark(ORANGE, .2))
reel(c, 1210, 583, 60, dark(ORANGE, .08))
reel(c, 1182, 592, 62, ORANGE)
m._arm('near')

# the family's room: we look in from behind them
W = rect(0, 60, 660, 950)
c.shape([(-20, 60, 1), (660, 60, 1), (660, 1020, 1), (-20, 1020, 1)], mix(LIT, PAPER, .35), 5)
with c.clip(rect(0, 63, 657, 940)):
    c.path([rect(0, 600, 660, 410)], mix(WOOD, PAPER, .45))
    c.ribbon([(0, 600), (330, 600), (660, 600)], 2.4, LINE)
    c.shape(rect(40, 190, 110, 150), PAPER, 2.4, ink=LINE)  # a family picture on the wall
    c.shape(rect(54, 206, 82, 118), mix(PALE, PAPER, .3), 1.8, ink=LINE)
    c.fill([(60, 322, 1), (72, 280), (95, 268), (118, 282), (130, 322, 1)], mix(NAVY, PAPER, .4))
    c.fill(oval(95, 248, 15, 18), mix(BROWN, PAPER, .3))
    T = table(c, 355, 690, 560, W=.95, D=.5, H=.6, col=WOOD)
    x, y = T.P(0, .6, 0)
    c.ink([(x - 20, y - 214), (x - 70, y - 300)], 4)
    c.ink([(x + 10, y - 214), (x + 64, y - 304)], 4)
    c.shape(rrect(x - 132, y - 214, 264, 212, 18), DARK, 4)
    c.shape(rrect(x - 116, y - 198, 196, 178, 16), PALE, 3)
    with c.clip(rect(x - 113, y - 195, 190, 172)):
        c.fill([(x - 120, y - 80), (x - 60, y - 110), (x + 10, y - 86), (x + 90, y - 112), (x + 90, y, 1), (x - 120, y, 1)], OLIVE)
        person(c, x - 58, y + 60, 200, view='profile', who=23, skin=2, top='kanzu', top_col=WHITE, mood='speaking')
        person(c, x + 26, y + 62, 200, view='tq', face='left', who=24, sex='f', hat='wrap', hat_col=MAROON, skin=3, top='gomesi', top_col=MAROON, mood='laughing')
    for i in range(3):
        c.shape(oval(x + 106, y - 176 + i * 34, 9), STEEL, 2)
    c.hatch(x + 96, y - 70, 0, 11, 4, 20, 0, 2.4, col=STEEL)
    F = 760
    for x, k in ((95, dict(near=at(60, 1010), far=at(130, 1010), who=25, view='back', age='adult', build='heavy', skin=3, top='shirt', top_col=NAVY, bottom_col=GREY)),
                 (268, dict(near=at(290, 1010), far=at(240, 1010), who=26, view=160, face='right', age='child', skin=2, top='tshirt', top_col=WHITE, bottom_col=NAVY)),
                 (420, dict(near=at(395, 990), far=at(445, 990), who=27, view='back', age='child', sex='f', hair='puff', skin=3, top='blouse', top_col=PALE, bottom_col=MAROON)),
                 (578, dict(near=at(548, 1010), far=at(613, 995), who=28, view=160, face='left', sex='f', hair='braids', skin=2, top='blouse', top_col=OLIVE, bottom_col=NAVY))):
        person(c, x, 1180, F, pose='sit', **k)
    c.shape(rect(-10, 880, 690, 34), WOOD, 4)  # the back of the bench
    c.shape(rect(-10, 914, 690, 100), dark(WOOD, .12), 4)
c.ribbon([(660, 55), (660, 500), (660, 1005)], 24, INK, .95)
c.ribbon([(660, 55), (660, 500), (660, 1005)], 16, mix(STONE, PAPER, .2), .95)
c.shape([(-20, 66, 1), (-20, 20, 1), (690, 20, 1), (706, 66, 1)], mix(STEEL, '#40546A', .4), 4)
c.save(HERE / 'out' / '56.svg')
