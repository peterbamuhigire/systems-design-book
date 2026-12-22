"""15: four people carry cards between five boxes because a fifth box has joined."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'The rule for sorting counts the boxes. Add a fifth box and most cards must change places, just as most saved records do when a fifth server joins.'

c = Canvas('A fifth box, and nearly every card must move',
           'Four people around a long table carry bundles of cards between five equal boxes. Four boxes are plain and full. The fifth, brightly coloured, has just been set down and is nearly empty.')
H = 740

# a plain hall
WALL = mix(CREAM, PAPER, .3)
c.path([rect(-5, -5, 1510, 640)], WALL)
c.path([rect(-5, 430, 1510, 205)], mix(DUST, WALL, .5))
c.path([rect(-5, 630, 1510, 380)], mix(SAND, PAPER, .35))
c.ribbon([(-5, 430), (750, 430), (1505, 430)], 1.8, LINE)
c.ribbon([(-5, 632), (750, 632), (1505, 632)], 2.2, LINE)
for x in (90, 610, 1130):
    c.shape(rect(x, 40, 280, 200), WOOD, 2, ink=LINE)
    for i in range(2):
        c.shape(rect(x + 14 + i * 129, 54, 122, 172), mix(PALE, WHITE, .3), 1.8, ink=LINE)
        c.ribbon([(x + 14 + i * 129, 140), (x + 75 + i * 129, 140), (x + 136 + i * 129, 140)], 1.8, LINE)
for y in (690, 780, 900):
    c.ribbon([(-5, y), (750, y), (1505, y)], 1.6, LINE, .35)

TOP = 706  # front edge of the table top
XS = (285, 520, 755, 990, 1225)
TINT = (NAVY, MAROON, OLIVE, GREY)


def cards(x, y, n=4, a=0, tint=NAVY, s=1.25):
    """A bundle of record cards, each with a small portrait and lines; (x, y) = its middle."""
    k, z = math.cos(math.radians(a)), math.sin(math.radians(a))
    Q = lambda u, v: (x + (u * k - v * z) * s, y + (u * z + v * k) * s)
    for i in range(n - 1, -1, -1):
        d = i * 5
        c.shape(sharp([Q(-34 + d, -23 - d), Q(34 + d, -23 - d), Q(34 + d, 23 - d), Q(-34 + d, 23 - d)]), (WHITE, CREAM)[i % 2], 3)
    c.path([sharp([Q(-27, -14), Q(-9, -14), Q(-9, 13), Q(-27, 13)])], tint)
    for v in (-10, 0, 10):
        c.ribbon([Q(0, v), Q(13, v), Q(27, v)], 3, GREY)


def box(x, n, col, k):
    """An open box on the table with n cards standing in it."""
    w, y0, y1 = 92, TOP - 22, TOP - 120
    c.shape(sharp([(x - w + 16, y1 - 28), (x + w - 16, y1 - 28), (x + w, y1), (x - w, y1)]), dark(col, .45), 4)
    for i in range(n):
        X, t = x - 66 + i * 15, (i * 7 + k) % 5 * 4
        c.shape(sharp([(X - 14, y1 + 4), (X - 12, y1 - 40 - t), (X + 40, y1 - 43 - t), (X + 38, y1 + 4)]), (WHITE, CREAM, PALE)[(i + k) % 3], 2.6)
    c.shape(sharp([(x - w, y1), (x + w, y1), (x + w - 6, y0), (x - w + 6, y0)]), col, 4.6)
    c.shape(rect(x - 34, y1 + 32, 68, 32), PAPER, 3)


# two people behind the table
a = Person(c, 395, 925, H, view='tq', face='right', who=4, sex='f', hat='wrap', hat_col=NAVY, skin=2, top='blouse', top_col=MAROON, bottom='skirt', bottom_col=GREY,
           mood='concentrating', look=(600, 520), near=at(464, 530, 'pinch', angle=80), far=at(590, 470, 'pinch', angle=10))
b = Person(c, 880, 925, H, view='tq', face='left', who=10, sex='m', hair='cropped', skin=3, glasses=True, top='shirt', top_col=PALE, bottom_col=GREY,
           mood='puzzled', look=(760, 540), far=at(765, 530, 'pinch', angle=110), near=at(1050, 480, 'pinch', angle=20))
a.body()
b.body()

# the table and its five boxes
c.path([oval(755, 1000, 690, 18)], mix(SHADOW, PAPER, .1))
for x in (170, 1320):
    c.shape(rect(x - 14, TOP + 40, 28, 254), WOOD, 4)
c.shape(sharp([(175, TOP - 66), (1315, TOP - 66), (1362, TOP), (128, TOP)]), mix(WOOD, WHITE, .12), 4.5)
c.shape(rect(128, TOP, 1234, 20), WOOD, 4.5)
c.shape(rect(150, TOP + 20, 1190, 44), dark(WOOD, .12), 4)
for i, x in enumerate(XS):
    box(x, (6, 5, 6, 5, 1)[i], ORANGE if i == 4 else TAN, i)

# cards on their way from box to box
cards(640, 462, 4, 6, MAROON)
a._arm('far')
cards(468, 558, 1, 92, NAVY)
a._arm('near')
cards(1100, 474, 4, -5, OLIVE)
b._arm('near')
cards(766, 556, 1, 92, GREY)
b._arm('far')

# one at each end, one of them seen from behind
d = Person(c, 92, 985, H * 1.03, view='profile', face='right', who=2, sex='m', age='old', hair='balding', beard='goatee', skin=1, top='shirt', top_col=OLIVE, bottom_col=NAVY,
           mood='concentrating', look=(520, 540), lean=5, near=at(300, 540, 'pinch', angle=20), far=at(196, 640, 'relax', angle=60))
d.far()
d.body()
cards(342, 560, 4, 14, GREY)
d.near()
e = Person(c, 1420, 990, H * 1.04, view='back_tq', face='left', who=13, sex='f', hair='braids', skin=3, top='tshirt', top_col=DUST, bottom='trousers', bottom_col=GREY,
           look=(1225, 560), far=at(1262, 520, 'pinch', angle=170), near=at(1446, 640, 'relax'))
e.far()
cards(1212, 524, 3, 5, NAVY)
e.far()
e.body()
e.near()
c.save(HERE / 'out' / '15.svg')
