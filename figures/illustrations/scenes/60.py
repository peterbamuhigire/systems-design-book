"""60: three officers write on one large plan; a fourth writes on a copy of it in a remote office."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'Three officers change the plan here and a fourth changes a copy far away. In the end, both must say the same thing.'

c = Canvas('One plan, two offices',
           'Two offices with the walls cut away and a path and trees between them. On the left three officers write on one large orange plan on a table. '
           'On the right, in a small office far off, a fourth officer writes on a copy of the same plan.')


def plan(q):
    """The plan on a table top: q(u, v) maps 0..1 across and up the sheet to the canvas."""
    b = lambda u0, v0, u1, v1, col: c.path([[q(u0, v0), q(u1, v0), q(u1, v1), q(u0, v1)]], col)
    c.shape(sharp([q(0, 0), q(1, 0), q(1, 1), q(0, 1)]), ORANGE, 4)
    b(.04, .76, .96, .92, WHITE)
    for i in range(3):
        b(.04 + i * .32, .08, .32 + i * .32, .66, CREAM)
        for j in range(4):
            c.ribbon([q(.07 + i * .32, .56 - j * .125), q(.28 + i * .32 - (i + j) % 3 * .05, .56 - j * .125)], 2.4, GREY, .9)
    c.ribbon([q(.08, .84), q(.6, .84)], 4, NAVY, .9)


# country between the two offices
hills(c, 560, 300, 7)
for x, y, h in ((945, 590, 60), (1010, 575, 48)):
    mango(c, x, y, h)
ground(c, 560)
c.path([[(960, 560), (978, 560), (966, 650), (1010, 760), (975, 1005), (880, 1005), (945, 765), (936, 650)]], mix(EARTH, BROWN, .18))
matoke(c, 985, 745, 150)
grass(c, 915, 1050, 860, 6, 14, 2)


def office(x0, x1, top, floor, wall, post=20):
    c.path([rect(x0, top, x1 - x0, floor - top)], wall)
    c.path([rect(x0, floor, x1 - x0, 1010 - floor)], SAND)
    c.ribbon([(x0, floor - 14), ((x0 + x1) / 2, floor - 14), (x1, floor - 14)], 1.6, LINE)
    c.ribbon([(x0, floor), ((x0 + x1) / 2, floor), (x1, floor)], 1.8, LINE)
    iron(c, x0 - 26, x1 + 26, top - 78, top, 0, 2)


office(-60, 885, 150, 700, '#ECF0EF')
office(1052, 1560, 250, 730, mix(SAND, WHITE, .5))
for x in (885, 1034):
    c.shape(rect(x, 150 if x < 900 else 250, 20, 855), mix(STONE, BROWN, .2), 3)
window(c, 235, 450, 190, 200)
noticeboard(c, 640, 420, 330, W=.62, H=.5)
window(c, 1370, 520, 140, 170)

H = 690
a = Person(c, 130, 935, H, view='profile', face='right', pose='lean', lean=17, who=2, age='old', hair='balding', glasses=True, skin=2, mood='concentrating', top='jacket', top_col=GREY,
           bottom_col=DARK, look=(330, 680), near=at(312, 668, 'pen', angle=40), far=at(246, 618, 'flat', angle=20))
b = Person(c, 455, 890, H, view='front', lean=14, who=7, sex='f', hair='bun', skin=1, mood='concentrating', top='blouse', top_col=PALE, bottom_col=NAVY,
           look=(505, 660), far=at(505, 636, 'pen', angle=100), near=at(372, 612, 'flat', angle=95))
d = Person(c, 802, 940, H, view='profile', face='left', pose='lean', lean=18, who=10, sex='m', beard='goatee', skin=3, mood='concentrating', top='shirt', top_col=OLIVE, bottom_col=NAVY,
           look=(620, 680), near=at(622, 672, 'pen', angle=140), far=at(690, 618, 'flat', angle=160))
b.draw()
a.far()
d.far()
T = Cam(c, 462, 955, H, eye=4.6, dist=9)
for X in (-.66, .6):
    for Z in (-.36, .3):
        T.box(X, X + .06, 0, .67, Z, Z + .06, dark(WOOD, .12))
T.box(-.72, .72, .67, .72, -.42, .42, WOOD)
plan(lambda u, v: T.P(-.58 + 1.16 * u, .72, .34 - .66 * v))
b._arm('near')
b._arm('far')
a._arm('far')
d._arm('far')
a.body()
a.near()
d.body()
d.near()

# the remote office
f = Person(c, 1145, 940, 560, view='profile', face='right', pose='sit', who=6, sex='f', hat='hijab', hat_col=NAVY, skin=2, mood='concentrating', top='blouse', top_col=CREAM, bottom_col=MAROON,
           sleeve='long', look=(1325, 690), near=at(1322, 692, 'pen', angle=35), far=at(1290, 684, 'flat', angle=10))
chair(c, 1145, 940, 560, yaw=90, kind='wood')
f.far()
f.body()
c.shape([(1144, 520), (1160, 530, 1), (1164, 600, 1), (1150, 612), (1132, 606), (1138, 560)], NAVY, 3)   # the scarf also covers the neck
c.fill([(1150, 520), (1175, 530), (1175, 602), (1158, 604)], NAVY)
K = Cam(c, 1338, 955, 560, eye=4.6, dist=9)
for X in (-.36, .3):
    for Z in (-.26, .2):
        K.box(X, X + .05, 0, .7, Z, Z + .05, dark(WOOD, .12))
K.box(-.42, .42, .7, .745, -.32, .32, WOOD)
plan(lambda u, v: K.P(-.33 + .66 * u, .745, .24 - .42 * v))
f._arm('far')
f.near()
c.save(HERE / 'out' / '60.svg')
