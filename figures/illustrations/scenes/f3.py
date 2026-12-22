"""F3: two cashiers reach into one till drawer together, both reading the same total on the display."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'Both cashiers read the same total, and each adds one sale to it. The drawer gains two sales, but the display will remember only one.'

c = Canvas('Two cashiers, one total',
           'Behind a shop counter a woman and a man reach into the same open till drawer at the same moment. '
           'Both look up at the one display above it, and the man taps its edge.')
H = 1150
room(c, 880)
shelf(c, 330, 880, 640, W=1.72, H=2.05, rows=5, ink=LINE, seed=9, col=mix(WOOD, PAPER, .45))
shelf(c, 1290, 880, 640, W=1.2, H=2.05, rows=5, ink=LINE, seed=12, col=mix(WOOD, PAPER, .45))
doorway(c, 840, 880, 300, 740, h=300)

T = table(c, 750, 1330, H, W=1.95, D=.7, H=.95, kind='counter')
# till: base, open drawer, display on its post
c.shape(sharp([(590, 566), (910, 566), (936, 604), (564, 604)]), mix(STONE, WHITE, .3), 4.5)
c.shape(rect(564, 604, 372, 96), STONE, 4.5)
c.shape(sharp([(580, 694), (920, 694), (962, 838), (538, 838)]), DARK, 4.5)
P = lambda u, v: (750 + (u - .5) * (324 + 72 * v), 700 + 128 * v)
for i in range(4):
    a, b = i / 4 + .012, (i + 1) / 4 - .012
    c.shape(sharp([P(a, .02), P(b, .02), P(b, .6), P(a, .6)]), GREY, 2)
    c.shape(sharp([P(a + .02, .08), P(b - .02, .08), P(b - .02, .56), P(a + .02, .56)]), [PALE, SAND, CREAM, DUST][i], 2.4)
    c.ink(oval(*P((a + b) / 2, .32), 17, 14), 2, closed=True)
    c.shape(sharp([P(a, .66), P(b, .66), P(b, .98), P(a, .98)]), GREY, 2)
    for k in range(4):
        c.shape(oval(*P(a + .05 + .042 * k, .78 + .08 * (k % 2)), 13, 9), TAN, 2)
c.shape(rect(536, 838, 428, 66), STONE, 4.5)
c.shape(rrect(700, 862, 100, 16, 8), GREY, 3)
M = Cam(c, 750, 590, 1300, yaw=0, eye=.6, dist=9)
M.box(-.03, .03, 0, .3, -.02, .02, GREY)
M.box(-.25, .25, .22, .56, -.05, 0, ORANGE)
S = lambda u, v: M.P(-.225 + .45 * u, .535 - .29 * v, .002)
R = lambda x0, y0, x1, y1, col: c.path([[S(x0, y0), S(x1, y0), S(x1, y1), S(x0, y1)]], col)
R(0, 0, 1, 1, WHITE)
for i in range(3):
    R(.06, .1 + i * .15, .5 - .08 * (i % 2), .17 + i * .15, STONE)
    R(.72, .1 + i * .15, .94, .17 + i * .15, PALE)
R(.06, .62, .94, .9, NAVY)
R(.5, .7, .88, .82, WHITE)

person(c, 268, 1480, 1240, view=95, face='right', who=7, sex='f', hair='braids', skin=1, top='blouse', top_col=PALE, bottom_col=NAVY, apron=None,
       mood='concentrating', lean=7, look=(690, 300), near=at(655, 752, 'pinch', 'notes', CREAM), far=at(455, 688, 'flat', angle=10))
person(c, 1212, 1340, 1090, view=78, face='left', who=12, skin=3, build='heavy', beard='goatee', top='tshirt', top_col=OLIVE, bottom_col=GREY,
       mood='speaking', lean=11, look=(850, 300), near=at(872, 786, 'pinch', 'coin'), far=at(934, 372, 'tap'))
c.save(HERE / 'out' / 'f3.svg')
