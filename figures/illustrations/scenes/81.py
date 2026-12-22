"""81: under a mango tree a savings group's treasurer rubs out a line in the ledger while members count the cash box."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'The treasurer removes a wrong line instead of correcting it. At month end the money does not add up, and nothing in the book says why.'

c = Canvas('A line rubbed out',
           'Under a mango tree a savings group gathers at a long table. The treasurer rubs out one line in an open ledger, leaving only an orange smudge among the written lines. '
           'At the other end three members look at the cash box, and one of them counts the notes.')
rnd = random.Random(8)

c.path([rect(0, 0, 1500, 560)], mix(PALE, PAPER, .3))
hills(c, 470, 110, seed=4)
ground(c, 470, mix(EARTH, PAPER, .55))
house(c, 1330, 520, 150, W=5)
house(c, 150, 500, 120, W=4, col=SAND)
matoke(c, 1120, 520, 190, seed=2)
grass(c, 20, 1480, 540, n=16, size=13, seed=5)
mango(c, 640, 600, 330)


def rubber(c, T, w, col):
    """A pencil rubber."""
    c.shape(rrect(-9, -8, 40, 22, 5), col, w, T)
    c.shape(rect(8, -8, 23, 22), NAVY, w * .8, T)


# people behind the table, back row first
standing = person(c, 800, 1010, 860, view='tq', face='right', who=61, hair='cropped', skin=3, top='polo', top_col=STEEL, bottom_col=DARK, mood='neutral', look=(1120, 660),
                  near=at(760, 640, 'relax'))
elder = person(c, 1300, 1010, 860, view='tq', face='left', who=62, age='old', hat='kofia', hat_col=CREAM, beard='goatee', skin=2, top='kanzu', top_col=WHITE, mood='puzzled', look=(1120, 660),
               near=at(1330, 650, 'relax'))
treasurer = Person(c, 435, 960, 900, view=14, face='right', pose='sit', who=63, sex='m', hair='short', glasses=True, skin=2, top='shirt', top_col=PALE, bottom_col=NAVY, mood='concentrating',
                   look=(420, 715), near=at(284, 712, 'pinch', rubber, WHITE, angle=38, item_angle=-20), far=at(610, 742, 'flat', angle=120))
counter = Person(c, 1060, 960, 900, view=14, face='right', pose='sit', who=64, sex='f', hat='wrap', hat_col=MAROON, skin=4, top='blouse', top_col=OLIVE, bottom_col=GREY, mood='concentrating',
                 look=(1020, 680), near=at(955, 690, 'pinch', 'notes', PALE), far=at(1180, 640, 'flat', angle=100))
for x in (290, 560, 900, 1200):  # bench legs
    c.shape(rect(x, 700, 22, 240), dark(WOOD, .25), 2.4)
for p in (treasurer, counter):
    p.far()
    p.body()

# the table, seen from a little above
top = [(190, 606), (1390, 606), (1470, 800), (110, 800)]
for x in (150, 1400):
    c.shape(rect(x, 830, 32, 180), dark(WOOD, .1), 3)
c.shape(sharp([(110, 800), (1470, 800), (1470, 842), (110, 842)]), mix(WOOD, BROWN, .2), 3)
c.shape(sharp(top), mix(WOOD, PAPER, .35), 3.4)
for u in (.3, .62):
    y = 606 + 194 * u
    c.ribbon([(190 - 80 * u + 6, y), (780, y), (1390 + 80 * u - 6, y)], 1.6, mix(WOOD, INK, .25))


def P(u, v):
    """Ledger page point: u -1..1 across the opening, v 0 (far) .. 1 (near)."""
    return 470 + u * (205 + 40 * v), 640 + 138 * v - 9 * math.sin(min(1, abs(u)) * math.pi)


c.path([[(P(-1, 0)[0] - 8, 646), (P(1, 0)[0] + 8, 646), (728, 792), (212, 792)]], dark(WOOD, .2))
c.shape(sharp([(P(-1, 0)[0] - 8, 634), (P(1, 0)[0] + 8, 634), (P(1, 1)[0] + 9, 786), (P(-1, 1)[0] - 9, 786)]), NAVY, 3)
for s in (-1, 1):
    e = [P(s * i / 8, 0) for i in range(9)] + [P(s * i / 8, 1) for i in range(8, -1, -1)]
    c.shape(sharp(e), WHITE, 2.6)
    for k in range(7):
        v = .13 + k * .123
        if (s, k) == (-1, 4):
            continue
        for a, b in ((.1, .2), (.27, .3 + rnd.uniform(.22, .33)), (.72, .92)):
            c.ribbon([P(s * a if s > 0 else -1 + a, v), P(s * (a + b) / 2 if s > 0 else -1 + (a + b) / 2, v), P(s * b if s > 0 else -1 + b, v)], 4.2, mix(NAVY, PAPER, .25), .9)
# the rubbed-out line: a smudge and nothing else
v = .13 + 4 * .123
X0, X1, Y = P(-.8, v)[0], P(-.08, v)[0], P(-.5, v)[1]
c.path([curve([(X0 + 14, Y - 9), (X0 + 60, Y - 13), (X1 - 40, Y - 12), (X1 - 4, Y - 7), (X1 + 2, Y + 3), (X1 - 30, Y + 12), (X0 + 70, Y + 13), (X0 + 10, Y + 10), (X0, Y)], loop=True)], mix(ORANGE, WHITE, .3))
for i in range(9):  # strokes of the rubber
    x = X0 + 14 + i * (X1 - X0 - 40) / 8
    c.ribbon([(x - 8, Y + 7 - i % 3), (x + 10, Y - 1), (x + 30, Y - 8 + i % 2 * 3)], 6, ORANGE, .3)
for x, y in ((40, 25), (78, 22), (120, 26)):
    c.path([oval(X0 + x, Y + y, 4, 2.2, 7)], ORANGE)

# cash box and money
c.path([[(1068, 706), (1290, 706), (1300, 722), (1060, 722)]], dark(WOOD, .2))
c.shape(sharp([(1086, 560), (1274, 560), (1274, 634), (1086, 634)]), mix(STEEL, PAPER, .1), 3)
c.shape(sharp([(1080, 634), (1280, 634), (1290, 664), (1070, 664)]), dark(STEEL, .45), 3)
for i in range(3):
    c.shape(sharp([(1092 + i * 62, 640), (1144 + i * 62, 640), (1146 + i * 62, 666), (1090 + i * 62, 666)]), (PALE, SAND, mix(OLIVE, PAPER, .4))[i], 2)
money(c, 1000, 760, 900, notes=3, coins=5)

for p in (treasurer, counter):
    p._arm('far')
    p._arm('near')
# the front of the box covers the fingertips
c.shape(sharp([(1070, 660), (1290, 660), (1290, 712), (1070, 712)]), STEEL, 3)
c.shape(rect(1168, 676, 24, 20), dark(STEEL, .4), 2)
c.save(HERE / 'out' / '81.svg')
