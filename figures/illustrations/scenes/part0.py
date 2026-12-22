"""Part 0: a learner at a yard table follows a hand-drawn chain of simple shapes on a long sheet of paper."""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'Start at the first shape and follow the line. Each idea in this part needs only the ones before it.'

c = Canvas('The first shape in the chain',
           'A woman sits at a wooden table in a yard under a mango tree. Her finger rests on an orange circle, the first of a chain of simple shapes joined by arrows '
           'on a long sheet of paper. A laptop stands open beside the sheet.')
H = 850

# the yard
hills(c, 372, 120, 6)
house(c, 1130, 400, 150, W=6.2)
matoke(c, 760, 392, 120)
matoke(c, 830, 400, 95, seed=2)
ground(c, 372)
grass(c, 560, 1480, 430, 10, 11, 3)
c.path([[(-5, 560), (380, 520), (980, 505), (1505, 545), (1505, 1005), (-5, 1005)]], mix(EARTH, SHADOW, .35))  # the tree's shade

# the mango tree: a thick trunk behind the chair, its crown over the table
c.shape([(20, 700, 1), (62, 600), (70, 420), (30, 200), (0, 60, 1), (290, 60, 1), (215, 210), (178, 330), (182, 520), (205, 640), (262, 712, 1), (190, 690), (130, 706), (80, 690)], BROWN, 4)
for q in ([(98, 640), (108, 500), (92, 330)], [(140, 660), (146, 470), (150, 300)], [(166, 560), (160, 420), (180, 260)]):
    c.ribbon(curve(q), 2.6, dark(BROWN, .35))
top = [(-20, 232)]
for i, (x, y) in enumerate(((60, 262), (150, 236), (240, 268), (330, 238), (420, 262), (520, 222), (620, 246), (720, 200), (820, 220), (910, 170), (1000, 180), (1070, 120), (1150, 112), (1190, 50), (1250, -20))):
    top.append((x, y))
crown = [(-20, -20, 1)] + top[:-1] + [(1250, -20, 1)]
c.shape(crown, mix(OLIVE, PAPER, .12), 4)
for pts in ([(20, 60), (130, 20), (260, 50), (330, 110), (250, 160), (120, 150), (40, 130)], [(430, 40), (560, 10), (700, 40), (720, 110), (600, 160), (470, 130)], [(820, 20), (960, 5), (1050, 40), (980, 100), (860, 110)]):
    c.fill(pts, mix(OLIVE, PAPER, .24))
rng = random.Random(4)
for i in range(46):  # hanging leaves, long and narrow
    x = rng.uniform(10, 1120)
    y = rng.uniform(10, 225 - max(0, x - 600) * .24)
    a = rng.uniform(55, 125)
    T = aff(x, y, a, rng.uniform(.8, 1.15))
    c.shape([(0, 0, 1), (22, -8), (56, 0, 1), (22, 8)], mix(OLIVE, (PAPER, DARK)[i % 3 == 0], .22), 1.6, T, ink=dark(OLIVE, .4))
for x, y in ((420, 262), (640, 240), (905, 176)):
    c.ribbon([(x, y - 14), (x + 2, y + 8), (x + 1, y + 24)], 2.4, dark(OLIVE, .4))
    c.shape(oval(x + 2, y + 44, 15, 21), mix(OLIVE, TAN, .45), 3)

# the learner
she = Person(c, 250, 962, H, view='profile', face='right', pose='sit', who=14, sex='f', hair='puff', skin=3, mood='pleased', top='blouse', top_col=CREAM, bottom_col=NAVY,
             look=(560, 575), near=at(562, 578, 'point', angle=28), far=at(470, 590, 'flat', angle=10))
c.path([oval(260, 966, 190, 16, 16)], mix(EARTH, SHADOW, .8))
chair(c, 250, 962, H, yaw=90, kind='wood')
she.far()
she.body()

# the table, its top seen from above
wood = mix(WOOD, WHITE, .12)
for x0, y0 in ((500, 940), (1352, 940)):
    c.shape(rect(x0, 600, 30, y0 - 600), dark(WOOD, .25), 3.5)
for x0 in (430, 1420):
    c.shape(rect(x0, 660, 36, 322), dark(WOOD, .1), 4)
c.shape(rect(420, 670, 1050, 40), dark(WOOD, .12), 4)
c.shape(sharp([(470, 505), (1400, 505), (1490, 655), (396, 655)]), wood, 4)
c.shape(sharp([(396, 655), (1490, 655), (1490, 676), (396, 676)]), dark(WOOD, .04), 4)


def lay(x, y):
    """A point on the sheet: x along it (0 to 1), y from its near edge (0) to its far edge (1)."""
    v = 640 - 104 * y
    a, b = 446 + 42 * y, 1190 - 14 * y
    return a + (b - a) * x, v


c.shape(sharp([lay(0, 0), lay(1, 0), lay(1, 1), lay(0, 1)]), WHITE, 3.5)


def on(x0, pts):
    X, Y = lay(x0, .5)
    return [(X + p[0] * 96, Y - p[1] * 78, *p[2:]) for p in pts]


def arrow(x0, x1):
    c.ribbon([lay(x0, .5), lay((x0 + x1) / 2, .53), lay(x1, .5)], 5, INK, .85)
    c.ribbon([lay(x1 - .014, .66), lay(x1, .5), lay(x1 - .014, .34)], 5, INK, .85)


R = .36
c.shape(on(.13, oval(0, 0, R, .46, 12)), ORANGE, 5)
S = [(.375, [(-.36, -.42, 1), (.36, -.42, 1), (.36, .42, 1), (-.36, .42, 1)], PALE), (.62, [(-.42, -.42, 1), (.42, -.42, 1), (0, .5, 1)], CREAM),
     (.865, [(-.42, 0, 1), (0, -.5, 1), (.42, 0, 1), (0, .5, 1)], PALE)]
for x0, pts, col in S:
    c.shape(on(x0, pts), col, 5)
for i in range(3):
    arrow(.13 + .245 * i + .068, .13 + .245 * i + .182)
# the laptop, turned towards the learner
c.path([oval(1310, 606, 130, 20, 14)], dark(wood, .14))
L = Cam(c, 1312, 590, 1130, yaw=-48, eye=3.6)
L.box(-.19, .19, 0, .02, -.13, .13, STONE)
for i in range(3):
    L.line([(-.15, .021, -.07 + i * .05), (.15, .021, -.07 + i * .05)], 1.1, GREY)
L.quad([(-.19, .02, -.13), (.19, .02, -.13), (.19, .27, -.2), (-.19, .27, -.2)], GREY)
q = L.quad([(-.17, .045, -.135), (.17, .045, -.135), (.17, .25, -.192), (-.17, .25, -.192)], WHITE, .6)
sc = lambda p: (lerp(lerp(q[3], q[2], p[0]), lerp(q[0], q[1], p[0]), p[1]))
with_screen(c, sc, .06, .08, .88, .84, 'rows')
she._arm('far')
she.near()
c.save(HERE / 'out' / 'part0.svg')
