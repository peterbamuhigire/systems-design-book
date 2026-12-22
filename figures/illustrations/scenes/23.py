"""Chapter 23: a university porter gives everyone the same public list, and keeps one sealed envelope apart."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'The porter gives everyone the same public list. A sealed envelope belongs to one student, so he takes each one inside separately.'

c = Canvas('One list for all, one envelope for one',
           'At a university gate a porter hands a printed list to a student. Two other students already read the same list, and more copies lie on a small table. '
           'In his other hand the porter keeps a sealed orange envelope, on the side of the open gate.')
H = 800
c.fill(rect(-5, -5, 1510, 480), mix(PALE, WHITE, .5))
hills(c, 424, 120, 4)
mango(c, 150, 430, 96)
mango(c, 1440, 440, 90)
ground(c, 420, mix(OLIVE, PAPER, .55))


def block(x, y, w, n, h):
    """Two-storey faculty building with an iron roof, a porch and rows of windows."""
    c.shape(rect(x, y - h, w, h), CREAM, 2.4)
    c.shape(sharp([(x - 16, y - h), (x + 22, y - h - 46), (x + w - 22, y - h - 46), (x + w + 16, y - h)]), mix(MAROON, SAND, .45), 2.4)
    c.ribbon([(x, y - h / 2), (x + w / 2, y - h / 2), (x + w, y - h / 2)], 2, LINE)
    for i in range(n):
        for j in (0, 1):
            if j == 0 and i == n // 2:
                continue
            a = x + (i + .5) * w / n
            c.shape(rect(a - 14, y - h / 2 * (j + .8), 28, 34), mix(STEEL, WHITE, .3), 1.6)
    c.shape(rect(x + w / 2 - 17, y - h * .42, 34, h * .42), WOOD, 2)


block(840, 470, 560, 9, 190)
c.fill(sharp([(1098, 470), (1142, 470), (1400, 1005), (560, 1005)]), mix(EARTH, PAPER, .35))
c.fill(sharp([(-5, 760), (1505, 760), (1505, 1005), (-5, 1005)]), mix(EARTH, PAPER, .35))

# boundary wall, two pillars and an iron gate standing open
c.shape(rect(-10, 470, 760, 290), mix(TAN, PAPER, .35), 3)
c.shape(rect(-10, 452, 766, 24), STONE, 3)
c.shape(rect(1380, 470, 130, 290), mix(TAN, PAPER, .35), 3)
c.shape(rect(1376, 452, 140, 24), STONE, 3)


def leaf(x0, x1, y0, y1, n):
    """One gate leaf in perspective, from its hinge x0 to its free edge x1."""
    top = lambda t: 330 + (y0 - 330) * t
    bot = lambda t: 756 + (y1 - 756) * t
    X = lambda t: x0 + (x1 - x0) * t
    for i in range(1, n):
        t = i / n
        c.ribbon([(X(t), top(t)), (X(t), (top(t) + bot(t)) / 2), (X(t), bot(t))], 5, NAVY)
    for f in (0, .5, 1):
        c.ribbon([(X(t), top(t) + (bot(t) - top(t)) * f) for t in (0, .5, 1)], 8, NAVY)
    c.ribbon([(x1, y0), (x1, (y0 + y1) / 2), (x1, y1)], 8, NAVY)


leaf(804, 880, 372, 668, 5)
leaf(1372, 1290, 372, 668, 5)
for x in (700, 1364):
    c.shape(rect(x, 270, 104, 498), mix(EARTH, CREAM, .3), 3.4)
    for j in range(1, 10):
        c.ribbon([(x + 4, 270 + j * 50), (x + 52, 270 + j * 50), (x + 100, 270 + j * 50)], 1.5, mix(EARTH, BROWN, .4))
    c.shape(rect(x - 12, 246, 128, 28), STONE, 3.4)

for x, r in ((132, 100), (412, 100), (610, 100), (1010, 120), (1366, 125)):
    c.path([oval(x, 958, r, 15, 16)], mix(EARTH, SHADOW, .55))

SH = lambda x, y, deg=0: sheet(c, x, y, H, W=.21, H=.297, deg=deg, show='table')

# two students who already have the list
a = Person(c, 122, 944, H * .97, view='tq', face='right', pose='stand', who=61, sex='m', skin=3, top='polo', top_col=mix(STEEL, WHITE, .35), bottom_col=DARK, mood='neutral', look=(196, 540),
           near=at(152, 540, 'grip', angle=-20), far=at(248, 548, 'grip', angle=185))
a.far(); a.body(); SH(196, 588, 4); a.near(); a._arm('far')
b = Person(c, 412, 972, H * .92, view='front', pose='stand', who=62, sex='f', skin=4, hair='braids', top='blouse', top_col=OLIVE, bottom='skirt', bottom_col=NAVY, mood='pleased', look=(412, 620),
           near=at(366, 560, 'grip', angle=-60), far=at(458, 560, 'grip', angle=-120))
b.far(); b.body(); SH(412, 606, 0); b.near(); b._arm('far')

# the student who takes a copy now, and the porter
P = Person(c, 1010, 955, H * 1.02, view='tq', face='left', pose='stand', who=63, sex='m', age='old', skin=3, hat='cap', hat_col=NAVY, top='shirt', top_col=PALE, bottom_col=NAVY, mood='pleased', look=(640, 330),
           near=at(1190, 590, 'grip', angle=40), far=at(800, 560, 'grip', angle=180))
g = Person(c, 606, 962, H * .93, view='tq', face='right', pose='stand', who=64, sex='f', skin=2, hat='wrap', hat_col=MAROON, top='blouse', top_col=WHITE, bottom='skirt', bottom_col=TAN, mood='pleased', look=(1000, 260),
           near=at(722, 584, 'grip', angle=0))
g.far(); g.body()
P.far(); P.body()
SH(766, 620, 0)
P._arm('far')
g.near()
envelope(c, 1222, 670, H * 1.25, col=ORANGE, deg=6)
P.near()

T = table(c, 1372, 988, H, W=.5, D=.36, H=.62, yaw=0)
for i in range(9):
    q = T.P(0, .62, 0)
    sheet(c, q[0] + (i % 3) * 2, q[1] + 24 - i * 5, H * 1.05, flat=True, show='table' if i == 8 else 'blank')
c.save(HERE / 'out' / '23.svg')
