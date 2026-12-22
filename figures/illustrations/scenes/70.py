"""70: a risk manager questions an analyst across a table that holds three piles of cards."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'The analyst brings one score. The risk manager has three questions, and each pile of cards needs its own answer.'

c = Canvas('One score, three questions',
           'An older woman in a jacket leans over an office table and points at the first of three piles of cards. '
           'Behind the table a young analyst holds a single slip and looks at the piles, unsure.')
room(c, 640)
window(c, 760, 420, 420, 260)
cabinet(c, 1390, 690, 620, drawers=4, col=mix(STONE, PAPER, .3))
pot(c, 1390, 306, 560)
noticeboard(c, 250, 210, 520, W=1.0, H=.62, papers=5)

man = Person(c, 1070, 1000, 860, view='tq', face='left', who=6, age='young', skin=3, hair='afro', mood='worried', top='shirt', top_col=PALE, bottom_col=GREY, look=(640, 560),
             far=at(868, 470, 'pinch', 'slip', angle=185, item_scale=2.2), near=at(1185, 660, 'relax'))
man._leg(1)
man.body()
T = Cam(c, 800, 1010, 860, 0, eye=3.2, dist=8)
for X in (-.98, .9):
    T.box(X, X + .08, 0, .7, .3, .38, dark(WOOD, .1), .8)
T.box(-1.0, 1.0, .62, .7, .36, .4, WOOD, .8)
T.box(-1.05, 1.05, .7, .75, -.45, .45, mix(WOOD, WHITE, .1), 1)
for X, n in ((-.45, 25), (.1, 14), (.65, 36)):
    y = .75
    for i in range(n):
        d = (i * 7 % 5 - 2) * .006
        T.box(X - .15 + d, X + .15 + d, y, y + .007, -.1 - d, .1 - d, ORANGE, .26, mix(ORANGE, CREAM, .12))
        y += .007
    q = [T.P(X + a, y, b) for a, b in ((-.1, -.05), (.08, -.05))]
    c.ink(q, 4, col=CREAM)
    for b in (-.015, .02, .055):
        c.ink([T.P(X - .02, y, b), T.P(X + .11, y, b)], 3, col=CREAM)
    c.shape(sharp([T.P(X + a, y, b) for a, b in ((-.11, -.015), (-.05, -.015), (-.05, .06), (-.11, .06))]), CREAM, 2)
man._arm('far')
chair(c, 130, 960, 800, yaw=60, kind='office')
person(c, 330, 985, 880, view='profile', face='right', pose='lean', lean=12, who=10, sex='f', age='old', hair='bun', hair_col=GREYHAIR, glasses=True, skin=1, mood='speaking', top='jacket',
       top_col=NAVY, inner=CREAM, bottom='skirt', bottom_col=NAVY, look=(1040, 260), near=at(578, 548, 'point', angle=25), far=at(345, 612, 'relax'))
c.save(HERE / 'out' / '70.svg')
