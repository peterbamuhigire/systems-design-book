"""14: a booking clerk uses slips pinned by the window; the full cabinet is at the far end of the room."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'The fares people ask for most are pinned beside the window. For any other fare, the clerk must walk to the far cabinet.'

c = Canvas('A few slips close by, a cabinet far away',
           'A long booking office. At the near end a clerk, standing inside, touches one of five bright slips pinned beside a window. A traveller outside holds out the fare. '
           'At the far end of the empty room, small with distance, stands a full filing cabinet.')

# the room in depth: everything runs to one point; s = 1 is the near end, s = FAR the far wall
VX, VY, FAR = 1200, 360, .25
LEFT, RIGHT, FLOOR, TOP = -430, 520, 577, -518


def D(x, y, s):
    return VX + x * s, VY + y * s


def side(X, s0, s1, y0, y1):
    """A flat panel on a side wall between two depths."""
    return sharp([D(X, y0, s0), D(X, y0, s1), D(X, y1, s1), D(X, y1, s0)])


FL = mix(SAND, PAPER, .3)
c.path([sharp([D(LEFT, TOP, 1.1), D(RIGHT, TOP, 1.1), D(RIGHT, TOP, FAR), D(LEFT, TOP, FAR)])], mix(PALE, PAPER, .72))
c.path([sharp([D(LEFT, FLOOR, 1.2), D(RIGHT, FLOOR, 1.2), D(RIGHT, FLOOR, FAR), D(LEFT, FLOOR, FAR)])], FL)
c.path([side(LEFT, 1.2, FAR, TOP, FLOOR)], mix(CREAM, PAPER, .3))
c.path([side(RIGHT, 1.2, FAR, TOP, FLOOR)], mix(DUST, PAPER, .66))
c.path([side(RIGHT, 1.2, FAR, 200, FLOOR)], mix(DUST, PAPER, .42))
c.path([side(LEFT, 1.2, FAR, 200, FLOOR)], mix(DUST, PAPER, .55))
a, b = D(LEFT, TOP, FAR), D(RIGHT, FLOOR, FAR)
c.path([rect(a[0], a[1], b[0] - a[0], b[1] - a[1])], mix(CREAM, WHITE, .35))
for X in (LEFT, -240, -50, 140, 330, RIGHT):  # floor boards
    c.ribbon([D(X, FLOOR, 1.2), D(X, FLOOR, .5), D(X, FLOOR, FAR)], 1.8, LINE, .8 if X in (LEFT, RIGHT) else .45)
for s in (.31, .4, .53, .72, .98):
    c.ribbon([D(LEFT, FLOOR, s), D(0, FLOOR, s), D(RIGHT, FLOOR, s)], 1.6, LINE, .4)
for X in (LEFT, RIGHT):
    c.ribbon([D(X, TOP, 1.1), D(X, TOP, .5), D(X, TOP, FAR)], 2, LINE)
c.ribbon([(a[0], a[1]), (b[0], a[1]), (b[0], b[1]), (a[0], b[1]), (a[0], a[1])], 1.8, LINE)
for s0, s1 in ((.96, .7), (.58, .47), (.41, .345)):  # windows along the outer wall, with light on the floor
    c.shape(side(RIGHT, s0, s1, -260, 110), mix(PALE, WHITE, .35), 2, ink=LINE)
    m = (s0 * s1) ** .5
    c.ribbon([D(RIGHT, -260, m), D(RIGHT, -70, m), D(RIGHT, 110, m)], 2, LINE)
    c.path([sharp([D(430, FLOOR, s0), D(430, FLOOR, s1), D(60, FLOOR, s1 * .97), D(60, FLOOR, s0 * .97)])], mix(FL, WHITE, .5))
for s in (.8, .45, .31):  # lamps
    x, y = D(45, TOP, s)
    c.ribbon([(x, y), (x, y + 60 * s), (x, y + 120 * s)], 1.8, LINE)
    c.shape([(x - 60 * s, y + 165 * s), (x - 20 * s, y + 118 * s), (x + 20 * s, y + 118 * s), (x + 60 * s, y + 165 * s)], GREY, 2.2, ink=LINE)

# the full cabinet at the far end
x, y = D(60, FLOOR, .275)
K = cabinet(c, x, y, 176, -8, 4, STEEL, 3)
for i in range(7):
    p, q = K.P(-.16 + i * .05, 1.24, .36 + .03 * (i % 3)), K.P(-.16 + i * .05, 1.42 + .03 * (i % 2), .36 + .03 * (i % 3))
    c.shape(sharp([(p[0] - 3, p[1]), (q[0] - 3, q[1]), (q[0] + 6, q[1] + 1), (p[0] + 6, p[1])]), (WHITE, CREAM)[i % 2], 1.2)

# the near partition with its ticket window
c.path([[(-5, 930), (780, 930), (700, 1005), (-5, 1005)]], FL)
W0 = mix(CREAM, PAPER, .25)
EDGE = D(LEFT, 0, 1)[0]
c.shape(sharp([(-20, -20), (EDGE, -20), (EDGE, 937), (-20, 937)]), W0, 4)
c.path([rect(-5, 640, EDGE + 3, 296)], mix(DUST, W0, .35))
c.ribbon([(-5, 640), (400, 640), (EDGE - 2, 640)], 2, LINE)
c.shape(sharp([(EDGE, -20), (EDGE + 34, -20), (EDGE + 34, 902), (EDGE, 937)]), dark(W0, .12), 3.4)
c.shape(rect(28, 150, 322, 440), WOOD, 4)
c.shape(rect(48, 170, 282, 420), PALE, 3)
with c.clip(rect(50, 172, 278, 416)):
    c.path([rect(40, 172, 300, 250)], mix(PALE, WHITE, .35))
    hills(c, 420, 60, 4)
    c.path([rect(40, 418, 300, 180)], mix(EARTH, PAPER, .4))
    mango(c, 285, 440, 105)
    iron(c, 40, 340, 160, 216)
    man = Person(c, 168, 930, 640, view='tq', face='right', who=5, sex='m', age='old', hair='cropped', hair_col=GREYHAIR, skin=2, top='shirt', top_col=OLIVE, mood='neutral',
           look=(640, 330), far=at(404, 548, 'pinch', 'notes', angle=8), near=at(96, 660, 'relax'))
    man.body()
    man._arm('near')
c.shape(rect(14, 588, 540, 24), WOOD, 4)
c.shape(rect(26, 612, 516, 14), dark(WOOD, .2), 3)

man._arm('far')

# the pinned slips
c.shape(rect(382, 176, 196, 296), mix(TAN, PAPER, .4), 4.5)
for sx, sy, a in ((432, 236, -4), (524, 232, 3), (436, 334, 3), (528, 330, -3), (480, 424, 2)):
    k, z = math.cos(math.radians(a)), math.sin(math.radians(a))
    q = [(sx + u * k - v * z, sy + u * z + v * k) for u, v in ((-34, -40), (34, -40), (34, 40), (-34, 40))]
    c.shape(sharp(q), ORANGE, 3.4)
    for v, u in ((-12, 22), (4, 22), (20, 8)):
        c.ribbon([(sx - 22, sy + v), (sx, sy + v + a * .1), (sx + u, sy + v)], 3, PAPER)
    c.shape(oval(sx, sy - 31, 5), NAVY, 2)

# the clerk
c.path([oval(690, 966, 130, 13)], mix(SHADOW, PAPER, .1))
person(c, 690, 965, 640, view='profile', face='left', who=9, sex='f', hair='bun', skin=1, earring='stud', top='blouse', top_col=WHITE, bottom='skirt', bottom_col=NAVY,
       mood='pleased', look=(500, 430), near=at(510, 438, 'point', angle=180), far=at(512, 588, 'flat', angle=172))
c.save(HERE / 'out' / '14.svg')
