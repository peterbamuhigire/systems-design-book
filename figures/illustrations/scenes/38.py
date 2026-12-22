"""38: a pharmacist taps a laptop; five medicine boxes stand on the counter in front of a customer, the likeliest first."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'A few letters are typed and five likely medicines are offered. The one that most people want this season comes first.'

c = Canvas('Five boxes after a few letters',
           'A pharmacist in a white coat holds one finger over a laptop keyboard. Five medicine boxes with labels but no words stand in a row on the counter, and the first is orange. '
           'A customer on the near side looks at them.')
H = 1120

room(c, 760)
shelf(c, 330, 800, 620, W=1.75, H=1.95, rows=5, ink=LINE, seed=6, col=mix(WOOD, PAPER, .45))
shelf(c, 1010, 800, 620, W=1.75, H=1.95, rows=5, ink=LINE, seed=11, col=mix(WOOD, PAPER, .45))

ph = Person(c, 610, 1270, H, view=24, face='left', who=6, sex='f', hair='braids', glasses=True, skin=2, mood='concentrating', top='coat', top_col=WHITE, inner=PALE, bottom_col=NAVY,
            lean=5, look=(330, 660), far=at(400, 716, 'tap', angle=115, flip=True), near=at(770, 652, 'flat', angle=60))
ph.far().body()
c.shape(sharp([(-20, 640), (1520, 640), (1520, 800), (-20, 800)]), mix(WOOD, WHITE, .14), 4)
c.shape(sharp([(-20, 800), (1520, 800), (1520, 838), (-20, 838)]), WOOD, 4)
c.shape(sharp([(-20, 838), (1520, 838), (1520, 1010), (-20, 1010)]), dark(WOOD, .1), 4)
for x in (230, 560, 890, 1220):
    c.ink([(x, 850), (x, 1005)], 2)

# the laptop, turned towards the pharmacist so that we see its keys
L = Cam(c, 372, 748, 1150, 48, eye=2.2)
L.box(-.18, .18, 0, .018, -.12, .13, STEEL, .8)
for i in range(4):
    for j in range(9):
        a, b = -.155 + j * .0345, -.075 + i * .034
        L.quad([(a, .019, b), (a + .027, .019, b), (a + .027, .019, b + .025), (a, .019, b + .025)], DARK, 0)
L.quad([(-.05, .019, .075), (.05, .019, .075), (.05, .019, .118), (-.05, .019, .118)], mix(STEEL, WHITE, .4), .4)
L.quad([(-.18, .015, -.12), (.18, .015, -.12), (.18, .25, -.185), (-.18, .25, -.185)], GREY, 1)
scr = lambda u, v: L.P(-.168 + .336 * u, .03 + .208 * v, -.122 - .057 * v)
c.path([[scr(0, 0), scr(1, 0), scr(1, 1), scr(0, 1)]], WHITE)
c.path([[scr(.05, .84), scr(.95, .84), scr(.95, .95), scr(.05, .95)]], PALE)
for i in range(5):
    v = .7 - i * .15
    c.path([[scr(.05, v), scr(.13, v), scr(.13, v + .08), scr(.05, v + .08)]], NAVY)
    c.path([[scr(.18, v), scr(.85 - .13 * (i % 3), v), scr(.85 - .13 * (i % 3), v + .06), scr(.18, v + .06)]], STONE)
ph._arm('far')
ph._arm('near')

# five boxes; the first is the likeliest
for i in range(5):
    x, col = 592 + i * 118, (ORANGE, NAVY, OLIVE, MAROON, STEEL)[i]
    h = (.2, .17, .185, .16, .175)[i]
    c.fill(oval(x + 10, 786, 58, 8), dark(WOOD, .2))
    B = Cam(c, x, 780, 1060, -14, eye=1.6)
    B.box(-.064, .064, 0, h, -.03, .03, col, .9)
    B.quad([(-.054, .035, .031), (.054, .035, .031), (.054, h * .62, .031), (-.054, h * .62, .031)], WHITE, .4)
    B.line([(-.038, h * .5, .032), (.03, h * .5, .032)], .7, GREY)
    B.line([(-.038, h * .38, .032), (.012, h * .38, .032)], .7, GREY)

person(c, 1290, 1420, 1240, view=128, face='left', who=3, hair='cropped', skin=3, top='shirt', top_col=OLIVE, bottom_col=GREY, look=(610, 700))
c.save(HERE / 'out' / '38.svg')
