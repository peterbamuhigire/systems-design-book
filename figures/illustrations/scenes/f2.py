"""F2: from inside the school office: the bursar waits on a stuck screen while parents queue outside the window with phones."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'Hundreds of parents try to pay in the same hour, and the page is slow. Nobody ever agreed how fast "quick" had to be.'

c = Canvas('A queue at the bursar\'s window',
           'Inside a school office a bursar sits at her desk and looks at a screen that has stopped halfway, with an hourglass on it. '
           'Through the wide window behind the desk a line of parents waits outside, each holding up a phone.')
WX0, WX1, WY0, WY1 = 70, 1440, 70, 640
room(c, 900)

# outside, seen through one wide window
with c.clip(rect(WX0, WY0, WX1 - WX0, WY1 - WY0)):
    c.path([rect(0, 0, 1500, 700)], mix(PALE, WHITE, .5))
    hills(c, 300, 110, 6)
    ground(c, 300)
    school(c, 330, 330, 150, 3)
    mango(c, 1330, 340, 230)
    grass(c, 80, 1400, 330, 12, 11, 3)
    HOR = 215
    q = [(1300, 860, 'tq', dict(who=11, sex='f', hair='braids', skin=2, age='adult', top='dress', top_col=OLIVE, mood='worried'), 95),
         (1112, 640, 'tq', dict(who=4, sex='m', skin=3, hair='cropped', top='shirt', top_col=CREAM, bottom_col=GREY, beard='goatee', mood='puzzled'), 70),
         (925, 490, 'tq', dict(who=9, sex='f', hat='wrap', hat_col=MAROON, skin=1, top='blouse', top_col=PALE, mood='tired'), 55),
         (805, 390, 'tq', dict(who=14, sex='m', age='old', hair='balding', skin=2, top='jacket', top_col=GREY, mood='neutral'), 44),
         (712, 318, 'tq', dict(who=21, sex='f', hair='puff', skin=4, top='tshirt', top_col=SAND, mood='neutral'), 36),
         (640, 264, 'tq', dict(who=16, sex='m', skin=2, top='tshirt', top_col=NAVY, mood='neutral'), 30),
         (582, 222, 'tq', dict(who=23, sex='f', hat='hijab', hat_col=DUST, skin=1, top='dress', top_col=MAROON, mood='neutral'), 25),
         (534, 190, 'tq', dict(who=18, sex='m', skin=3, top='shirt', top_col=WHITE, mood='neutral'), 21)]
    for x, h, v, kw, d in reversed(q):
        y = HOR + .93 * h
        px, py = (x - .19 * h, HOR + .2 * h) if h > 700 else (x - .155 * h, HOR + .11 * h)
        person(c, x, y, h, view=v, face='left', look=(px, py), far=at(px, py, 'phone_back', col=NAVY, angle=-75), **kw)

for a, b, n in ((130, 300, 150), (165, 300, 100), (1385, 560, 60)):  # light on the glass
    c.ribbon([(a, b), (a + n, b - n)], 5, WHITE)
# window frame, glass bars, sill
for x in (WX0, 470, 968, WX1):
    c.shape(rect(x - 9, WY0, 18, WY1 - WY0), mix(WOOD, PAPER, .35), 2, ink=LINE)
c.shape(rect(WX0 - 24, WY0 - 20, WX1 - WX0 + 48, 24), mix(WOOD, PAPER, .35), 2, ink=LINE)
c.shape(rect(WX0 - 34, WY1, WX1 - WX0 + 68, 24), mix(WOOD, PAPER, .5), 2, ink=LINE)

H = 1130
b = Person(c, 330, 1330, H, view=92, face='right', pose='sit', who=8, sex='f', hair='bun', skin=3, top='blouse', top_col=MAROON,
           bottom_col=GREY, mood='worried', look=(760, 520), near=at(575, 800, 'flat', angle=0), far=at(632, 786, 'flat', angle=0))
chair(c, 372, 1330, H, yaw=105, kind='office', col=GREY)
b.far()
b.body()
T = table(c, 960, 1290, H, W=1.62, D=.62, kind='desk')
# the monitor, turned towards her
M = Cam(c, 835, 770, 1560, yaw=-24, eye=.9, dist=9)
M.box(-.12, .12, 0, .012, -.1, .1, GREY)
M.box(-.025, .025, .012, .16, -.05, -.02, GREY)
M.box(-.27, .27, .11, .475, -.03, 0, ORANGE)
S = lambda u, v: M.P(-.245 + .49 * u, .45 - .31 * v, .002)
R = lambda x0, y0, x1, y1, col: c.path([[S(x0, y0), S(x1, y0), S(x1, y1), S(x0, y1)]], col)
R(0, 0, 1, 1, WHITE)
R(0, 0, 1, .12, NAVY)
for i in range(2):  # two rows arrived, the rest did not
    R(.05, .2 + i * .13, .16, .28 + i * .13, PALE)
    R(.22, .215 + i * .13, .9 - .12 * i, .265 + i * .13, STONE)
for i in range(3):
    R(.05, .46 + i * .16, .95, .47 + i * .16, STONE)
hg = lambda q: [S(.5 + .13 * a, .7 + .22 * b_) for a, b_ in q]
c.shape(sharp(hg([(-.8, -1), (.8, -1), (.12, 0), (.8, 1), (-.8, 1), (-.12, 0)])), WHITE, 5)
c.path([hg([(-.42, -.5), (.42, -.5), (.06, -.05), (-.06, -.05)])], NAVY)
c.path([hg([(-.6, .9), (.6, .9), (.1, .5), (-.1, .5)])], NAVY)
for v in (-1, 1):
    c.ribbon(hg([(-1, v), (0, v), (1, v)]), 9, INK, .95)
# keyboard, papers
c.shape(sharp([(540, 790), (700, 790), (716, 822), (536, 822)]), STONE, 3)
for i in range(2):
    c.ink([(552, 800 + i * 10), (700, 800 + i * 10)], 2, col=GREY)
folder(c, 1190, 800, 1000, SAND, 3)
b._arm('far')
b.near()
c.save(HERE / 'out' / 'f2.svg')
