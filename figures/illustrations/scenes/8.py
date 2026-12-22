"""8: five people pass one parcel along a corridor, each looking only at their own hands."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'Each of the five says their own part was quick. Nobody is watching the parcel all the way from the first hand to the last.'

c = Canvas('Five pairs of hands, one parcel',
           'Five people stand along an office corridor and pass one small parcel from hand to hand. '
           'The third holds it now. Each person looks only at their own hands, and nobody looks along the line.')
room(c, 700, wall=CREAM)
for x, col in ((150, STEEL), (750, OLIVE), (1350, STEEL)):   # a row of closed doors
    c.shape(rect(x - 125, 125, 250, 575), mix(WOOD, PAPER, .3), 2.6, ink=LINE)
    c.shape(rect(x - 100, 150, 200, 550), mix(col, PAPER, .55), 2, ink=LINE)
    c.shape(oval(x + 76, 440, 9, 9), LINE, 1.5, ink=LINE)
window(c, 450, 420, 260, 250, shutters=False)
noticeboard(c, 1050, 420, 500, W=.9, H=.75, papers=5)
c.fill(sharp([(0, 800), (1500, 800), (1500, 850), (0, 850)]), mix(TAN, PAPER, .45))
for x, y in ((150, 905), (440, 950), (750, 925), (1055, 965), (1350, 910)):
    c.fill(oval(x, y, 100, 15), mix(TAN, BROWN, .15))


def parcel(x, y):
    """A small wrapped box tied with string."""
    c.shape(rect(x - 52, y - 36, 104, 72), ORANGE, 4.5)
    c.ink([(x, y - 36), (x, y + 36)], 3.4)
    c.ink([(x - 52, y), (x + 52, y)], 3.4)


H = 690
person(c, 150, 905, H, view='tq', face='right', who=3, sex='m', age='old', hair='balding', hair_col=GREYHAIR, glasses=True, skin=2, top='jacket', top_col=GREY, inner=PAPER,
       bottom_col=DARK, mood='pleased', look=(262, 580), far=at(262, 565, 'open'), near=at(205, 595, 'open'))
person(c, 440, 950, H, view='profile', face='right', who=17, sex='f', hair='bun', skin=3, top='dress', top_col=MAROON, mood='neutral',
       look=(600, 640), near=at(568, 632, 'open'), far=at(595, 592, 'open'))
p = Person(c, 750, 925, H, view='front', who=29, sex='m', hat='kufi', hat_col=CREAM, skin=4, top='kanzu', top_col=PAPER, mood='neutral',
           look=(752, 640), near=at(700, 585, 'grip', angle=20), far=at(800, 585, 'grip', angle=160))
p.far()
p.body()
parcel(750, 585)
p._arm('far')
p._arm('near')
for s in (-1, 1):  # tidy the collar where it meets the neck
    c.ribbon([(750 + s * 33.5, 353.2), (750 + s * 27, 353.2)], 2.4, mix(OLIVE, PAPER, .55), 1)
    c.ribbon([(750 + s * 24, 353.2), (750 + s * 19, 353.2)], 2.4, SKIN[4], 1)
    c.ribbon([(750 + s * 25.6, 346), (750 + s * 27.2, 357)], 3, INK, 1)
person(c, 1055, 965, H, view='tq', face='left', who=36, sex='f', hat='hijab', hat_col=NAVY, skin=1, top='dress', top_col=PALE, mood='neutral',
       look=(925, 640), far=at(925, 640, 'open', elbow=-1), near=at(985, 665, 'open', elbow=-1))
person(c, 1350, 910, H, view='profile', face='left', who=52, sex='m', age='young', skin=2, top='shirt', top_col=OLIVE, bottom_col=NAVY, mood='tired',
       look=(1215, 570), near=at(1215, 545, 'open'), far=at(1348, 625))
c.save(HERE / 'out' / '8.svg')
