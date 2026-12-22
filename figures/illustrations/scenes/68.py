"""68: an analyst joins paper records on a table and lifts out the one page that was written later than the rest."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'He lifts out the one page written after the day it describes. A training set may hold only what was known that day.'

c = Canvas('The page that came too late',
           'A man stands behind a table covered with rows of joined paper records. He holds up one page of a darker shade, taken from a gap in the rows. '
           'Its mark is at the end of the row of small boxes; on every other page the mark is near the start.')

room(c, 560)
shelf(c, 1240, 575, 520, W=1.35, H=1.6, goods=False, ink=LINE, seed=2)
for y, xs in ((207, (1100, 1330)), (324, (1110, 1390)), (440, (1090, 1370))):  # files on the shelves
    for i, x in enumerate(xs):
        books(c, x, y, 420, n=5 + i, upright=True, cols=[mix(k, PAPER, .55) for k in (NAVY, SAND, MAROON, OLIVE, DUST)])
window(c, 210, 400, 230, 250)
person(c, 1235, 590, 470, view='back_tq', face='right', who=7, sex='f', hat='hijab', hat_col=DUST, skin=1, top='blouse', sleeve=1, top_col=CREAM, bottom='skirt', bottom_col=OLIVE,
       far=at(1324, 344, 'grip', 'book'))

T = Cam(c, 730, 1090, 1000, 0, eye=3.6, dist=7)


def page(X, Z, mark, col=WHITE, w=.21, d=.29):
    """one record lying on the table: lines of writing and a strip of six day boxes"""
    Y = .75
    T.quad([(X - w / 2, Y, Z - d / 2), (X + w / 2, Y, Z - d / 2), (X + w / 2, Y, Z + d / 2), (X - w / 2, Y, Z + d / 2)], col, .6)
    for i in range(6):
        a = X - w * .4 + i * w * .135
        T.quad([(a, Y, Z - d * .4), (a + w * .11, Y, Z - d * .4), (a + w * .11, Y, Z - d * .24), (a, Y, Z - d * .24)], NAVY if i == mark else PAPER, .3)
    for i in range(4):
        T.line([(X - w * .4, Y, Z - d * .1 + i * d * .14), (X + w * (.38 - .2 * (i % 2)), Y, Z - d * .1 + i * d * .14)], .35, GREY)


man = Person(c, 560, 1330, 1130, view='tq', face='right', who=4, skin=3, hair='cropped', glasses=True, mood='puzzled', top='sweater', top_col=NAVY, inner=WHITE, bottom_col=GREY,
             look=(850, 440), far=at(840, 520, 'pinch', angle=-20))
man.body()
T.box(-1.22, 1.22, 0, .7, .3, .42, mix(WOOD, BROWN, .15), 1)
for X in (-.62, 0, .62):
    T.line([(X, .0, .42), (X, .7, .42)], .6)
T.box(-1.3, 1.3, .7, .75, -.5, .5, WOOD, 1)
for j, Z in enumerate((-.31, .02, .35)):
    for g in range(3):
        for i in range(3):
            X = -1.0 + g * .8 + i * .215
            if (j, g, i) == (1, 1, 2):
                continue
            page(X, Z, (j + g) % 2, mix(PALE, WHITE, .35) if i == 1 else WHITE)
# the late page, upright in his hand
P = aff(822, 506, 5, 1.0)
c.shape(sharp([(-8, 84), (-8, -192), (196, -192), (196, 84)]), ORANGE, 4, P)
for i in range(6):
    c.shape(rect(12 + i * 28, -168, 23, 34), NAVY if i == 5 else CREAM, 2, P)
for i in range(6):
    c.ink([(24, -106 + i * 28), (178 - 46 * (i % 2), -106 + i * 28)], 4, P, CREAM)
man._arm('far')
c.save(HERE / 'out' / '68.svg')
