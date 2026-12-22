"""89: a pharmacist gets an empty search result while the wanted box stands in plain sight on the shelf behind."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'One letter is missing from the name, so the search finds nothing. The box is on the shelf behind him, in plain sight.'

c = Canvas('Not found, and in plain sight',
           'A pharmacist in a white coat stands at a counter and frowns at a laptop whose search page shows a cross and no result. '
           'Behind him tall shelves hold rows of medicine boxes with blank labels, and the one orange box stands just behind his shoulder.')
room(c, 800)
# tall shelves: rows of boxes and a few bottles, blank labels, one box in orange
r = random.Random(17)
SX0, SX1 = 640, 1530
c.shape(rect(SX0, 30, SX1 - SX0, 800), mix(WOOD, PAPER, .5), 2.6, ink=LINE)
c.path([rect(SX0 + 18, 48, SX1 - SX0, 770)], mix(BROWN, PAPER, .62))
ROWS = (190, 345, 500, 655, 808)
for j, y in enumerate(ROWS):
    x = SX0 + 32
    while x < SX1 - 20:
        w, h = r.randrange(48, 84), r.randrange(66, 112)
        n = r.choice((1, 2, 2, 3))
        col = mix(r.choice((PALE, SAND, STEEL, OLIVE, MAROON, CREAM, DUST)), PAPER, .5)
        for _ in range(n):
            if j == 2 and x < 1240 and x + w > 1060:
                x = 1240
                break
            c.shape(rect(x, y - h, w, h), col, 1.8, ink=LINE)
            c.path([rect(x + 7, y - h * .72, w - 14, h * .36)], mix(col, WHITE, .75))
            x += w + 3
        x += r.randrange(6, 18)
    c.shape(rect(SX0 + 4, y, SX1 - SX0, 14), mix(WOOD, PAPER, .45), 2, ink=LINE)
x, y, w, h = 1085, ROWS[2], 128, 122
c.shape(sharp([(x + w, y - h), (x + w + 22, y - h - 14), (x + w + 22, y - 10), (x + w, y)]), dark(ORANGE, .25), 3.4)
c.shape(sharp([(x, y - h), (x + 22, y - h - 14), (x + w + 22, y - h - 14), (x + w, y - h)]), mix(ORANGE, WHITE, .3), 3.4)
c.shape(rect(x, y - h, w, h), ORANGE, 4)
c.path([rect(x + 14, y - h * .74, w - 28, h * .4)], WHITE)
window(c, 270, 380, 270, 240)

H = 1180
p = Person(c, 735, 1360, H, view='profile', face='left', who=106, age='adult', hair='cropped', glasses=True, skin=3, mood='puzzled', top='coat', inner=PALE, top_col=WHITE, bottom_col=GREY, lean=5,
           look=(330, 590), near=at(452, 722, 'tap'), far=at(500, 700, 'flat', angle=178))
p.far()
p.body()
K = Cam(c, 330, 1240, H, 0, eye=3.4)
K.box(-1.2, .42, 0, .74, -.35, .35, WOOD)
bx, by = K.P(-.05, .74, .02)
L = Cam(c, bx, by, H, 28)
L.box(-.24, .24, 0, .018, -.06, .22, STEEL)
for z in (.0, .05, .1):
    L.quad([(-.2, .019, z), (.2, .019, z), (.2, .019, z + .032), (-.2, .019, z + .032)], STONE, .4)
A = lambda u, v: L.P(-.25 + u * .5, .02 + (1 - v) * .36, -.07 - (1 - v) * .07)
c.shape(sharp([A(0, 0), A(1, 0), A(1, 1), A(0, 1)]), DARK, 5)
S = lambda q: A(.035 + q[0] * .93, .045 + q[1] * .9)
Q = lambda a, b, d, e, col: c.path([sharp([S((a, b)), S((d, b)), S((d, e)), S((a, e))])], col)
Q(0, 0, 1, 1, WHITE)
Q(0, 0, 1, .1, NAVY)
c.shape(sharp([S((.07, .17)), S((.93, .17)), S((.93, .32)), S((.07, .32))]), PAPER, 3, ink=NAVY)
Q(.19, .22, .52, .27, STEEL)
c.ink([S((.12 + .025 * math.cos(k * .7), .235 + .035 * math.sin(k * .7))) for k in range(10)], 3, col=NAVY)
c.ribbon([S((.14, .262)), S((.165, .295))], 4, NAVY)
c.ink([S((.5 + .13 * math.cos(k * math.tau / 20), .62 + .19 * math.sin(k * math.tau / 20))) for k in range(21)], 7, col=STEEL)
for e in (-1, 1):
    c.ribbon([S((.5 - .055, .62 - e * .08)), S((.5, .62)), S((.5 + .055, .62 + e * .08))], 7, STEEL, .95)
p._arm('far')
p._arm('near')
c.save(HERE / 'out' / '89.svg')
