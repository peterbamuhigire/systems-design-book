"""71: an investigator opens a cupboard full of identical boxes, none of them labelled."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'The boxes stand for models. One was running on the day of the fraud, but they all look alike and nobody wrote down which.'

c = Canvas('A cupboard of boxes with no labels',
           'An investigator in a headscarf stands at the open doors of a tall cupboard filled with boxes of one shape and rests a hand on one of them, coloured orange. '
           'A man from the team stands on the other side with a hand to his head, unable to help.')
room(c, 760)
window(c, 175, 470, 200, 260)
T0 = table(c, 1350, 800, 560, W=.95, D=.55, kind='desk')
q = T0.P(.08, .74, .02)
screen(c, q[0], q[1], 560, kind='laptop', view='back')

X0, X1, Y0, Y1 = 520, 990, 90, 850
c.fill(oval(760, 862, 350, 20), mix(SHADOW, PAPER, .2))
c.shape(rect(X0 - 24, Y0 - 24, X1 - X0 + 48, Y1 - Y0 + 48), mix(STEEL, WHITE, .1), 5)
c.shape(rect(X0, Y0, X1 - X0, Y1 - Y0), DARK, 3)
c.shape(sharp([(X0 - 24, Y0 - 24), (X0 - 100, Y0 - 62), (X0 - 100, Y1 + 78), (X0 - 24, Y1 + 24)]), STEEL, 5)
c.shape(sharp([(X1 + 24, Y0 - 24), (X1 + 100, Y0 - 62), (X1 + 100, Y1 + 78), (X1 + 24, Y1 + 24)]), STEEL, 5)
c.ribbon([(X1 + 84, 420), (X1 + 84, 490)], 8, GREY, 1)


def box(x, y, col, s=1.0):
    """plain lidded box, front at the bottom middle (x, y)"""
    w, h = 50 * s, 78 * s
    c.shape(rect(x - w, y - h, 2 * w, h), col, 3)
    c.shape(rect(x - w - 3, y - h - 6, 2 * w + 6, 24 * s), mix(col, WHITE, .2), 3)
    c.shape(rrect(x - 14 * s, y - 38 * s, 28 * s, 11 * s, 5 * s), dark(col, .5), 1.5)


for r in range(6):
    y = 200 + r * 126
    c.fill(rect(X0, y, X1 - X0, 14), mix(STEEL, WHITE, .3))
    c.ink([(X0, y), (X1, y)], 2.5)
    for k in range(4):
        if (r, k) != (2, 0):
            box(X0 + 60 + k * 117, y, TAN)
c.fill(rect(X0, Y1 - 6, X1 - X0, 6), STEEL)
p = Person(c, 295, 965, 830, view='profile', face='right', who=12, sex='f', hat='hijab', hat_col=NAVY, skin=1, mood='concentrating', top='sweater', top_col=GREY, bottom='skirt', bottom_col=NAVY,
           look=(590, 420), near=at(545, 440, 'flat', angle=0), far=at(424, 545, 'grip'))
p.far()
box(X0 + 66, 460, ORANGE, 1.1)
p.body()
p.near()
c.shape([(285, 250), (302, 262), (306, 322, 1), (258, 322, 1), (276, 292)], NAVY, 3.5)  # the scarf covers the back of the neck
c.fill(sharp([(296, 256), (312, 262), (312, 318), (296, 318)]), NAVY)
person(c, 1290, 965, 830, view='tq', face='left', who=8, skin=3, hair='cropped', beard='full', mood='worried', top='tshirt', top_col=OLIVE, bottom_col=GREY, look=(420, 300),
       far=at(1136, 600, 'open'), near=at(1338, 212, 'flat', angle=-130))
c.save(HERE / 'out' / '71.svg')
