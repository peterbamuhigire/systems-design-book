"""5: a guard holds one narrow gate while one school's children pour through and another school waits."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'One school pours through the narrow gate at once. The others are held at the side, though the gate was meant to be shared fairly.'

c = Canvas('One school fills the narrow gate',
           'A guard stands at a narrow gate in a wall. Children in pale blue uniforms crowd through the gap, '
           'while three children from another school, in maroon, wait at the side behind the raised hand of the guard.')
GX0, GX1, WALL = 610, 880, 700  # the gap in the wall, and where the wall meets the ground


def tall(y):
    """Standing-adult height for feet at y: one eye level for the whole scene."""
    return (y - 229) * .875


hills(c, 300, 190, 6)
for x, h in ((260, 92), (1220, 84)):
    mango(c, x, 300, h)
matoke(c, 690, 312, 60)
ground(c, 300)
PATH = mix(STONE, PAPER, .35)
c.fill([(735, 300, 1), (752, 300, 1), (GX1, WALL, 1), (GX0, WALL, 1)], PATH)
c.fill([(GX0, WALL, 1), (GX1, WALL, 1), (1130, 1010, 1), (60, 1010, 1)], PATH)


def blue(i, x, y, view='back_tq', face='right', **kw):
    f = i % 2
    if view == 'back_tq':  # arms swing at the sides, one forward and one back
        t, d = tall(y), 1 if face == 'right' else -1
        kw = dict(near=at(x + d * .085 * t, y - .35 * t), far=at(x - d * .14 * t, y - .34 * t), **kw)
    person(c, x, y, tall(y), view=view, face=face, pose='walk', age='child', who=i, sex='mf'[f], hair=('cropped', 'braids', 'cropped', 'puff')[i % 4],
           skin=(2, 1, 3, 2, 4)[i % 5], top='school', top_col=PALE, bottom=('shorts', 'skirt')[f], bottom_col=NAVY, **kw)


for i, x, y, v, d in ((1, 742, 382, 'back', 'right'), (2, 700, 432, 'back_tq', 'left'), (3, 772, 470, 'back_tq', 'right'), (4, 664, 455, 'back_tq', 'right')):
    blue(i, x, y, v, d)

# the wall, with a coping, and the gate frame
for x0, x1 in ((-20, GX0), (GX1, 1520)):
    c.shape(rect(x0, 236, x1 - x0, WALL - 236), CREAM, 3, ink=LINE)
    c.fill(rect(x0 + 2, 622, x1 - x0 - 4, 77), mix(EARTH, BROWN, .3))
    c.shape(rect(x0 - 8, 216, x1 - x0 + 16, 26), mix(STEEL, PAPER, .3), 3, ink=LINE)
for x, y in ((90, 330), (330, 480), (1080, 300), (1350, 420), (210, 560)):
    c.hatch(x, y, 12, 0, 4, 9, 0, 1.6, col=LINE)
blue(5, 788, 690, 'back_tq', 'left')
for x in (GX0 - 34, GX1 - 14):
    c.shape(rect(x, 150, 48, WALL - 144), ORANGE, 5)
c.shape(rect(GX0 - 52, 112, GX1 - GX0 + 104, 46), ORANGE, 5)

blue(6, 690, 742, 'back', mood='pleased')

# the guard turns his back on the stream and stops the second school
guard = Person(c, 985, 800, tall(800), view='tq', face='right', who=17, skin=3, build='medium', beard='full', top='shirt', top_col=SAND, bottom_col=DARK, belt=BROWN, hat='cap', hat_col=GREY,
               mood='speaking', look=(1190, 520), far=at(1098, 505, 'raise', angle=-75))
guard.draw()

RED = dict(top_col=MAROON, bottom_col=GREY)
person(c, 1190, 860, tall(860), view='profile', face='left', age='child', who=22, sex='m', skin=1, top='sweater', bottom='shorts', mood='worried', look=(745, 500), **RED)
person(c, 1308, 940, tall(940), view='back_tq', face='left', age='child', who=23, sex='f', hair='bun', skin=3, top='sweater', bottom='skirt', look=(985, 400), **RED)
person(c, 1432, 885, tall(885), view='tq', face='left', age='child', who=24, sex='m', skin=4, top='sweater', bottom='shorts', mood='tired', look=(760, 560), **RED)

blue(7, 560, 800, 'back_tq', 'right')
blue(8, 425, 850, 'profile', 'right', mood='laughing', look=(740, 480))
blue(9, 248, 908, 'back_tq', 'right')
c.save(HERE / 'out' / '5.svg')
