"""46: with no network a shopkeeper writes receipts by hand, and so does every other shop down the street."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'With no network, each shop fills its own receipt book. Nobody can ask the others which numbers they have used.'

c = Canvas('Every shop writes its own receipts',
           'A shopkeeper sits at a table on her shop veranda and writes in a receipt book by hand. The till beside her shows a crossed-out signal. '
           'Across the street three more shopkeepers sit outside their shops and write in books of their own.')

hills(c, 330, 150, 3)
c.path([rect(300, 325, 260, 135)], mix('#A9B48E', PAPER, .5))
for x, y in ((380, 372), (450, 402), (420, 436)):
    c.hatch(x, y, 11, 0, 5, 7, -2, 1.4, col=LINE)
mast(c, 1010, 160, 120)
shops(c, 520, 1560, 455, 300, 3, 5)
ground(c, 455)
c.path([rect(0, 455, 1500, 40)], mix(STONE, PAPER, .3))
c.ribbon([(-5, 455), (750, 455), (1505, 455)], 1.8, LINE)
c.ribbon([(-5, 495), (750, 495), (1505, 495)], 1.8, LINE)
for x, y in ((700, 600), (1050, 575), (1330, 640), (1180, 700)):
    c.hatch(x, y, 11, 0, 5, 7, -2, 1.4, col=LINE)

# the other shops: one keeper each, writing
for i, (x, f, kw) in enumerate(((625, 'right', dict(sex='m', hair='cropped', top_col=OLIVE, skin=2)), (890, 'right', dict(sex='f', hat='wrap', hat_col=NAVY, top='blouse', top_col=CREAM, skin=3)),
                                (1392, 'left', dict(sex='m', hat='kufi', top_col=PALE, skin=1)))):
    s = 1 if f == 'right' else -1
    p = Person(c, x, 545, 300, view='profile', face=f, pose='sit', who=40 + i, look=(x + s * 74, 420), near=at(x + s * 78, 412, 'pen'), far=at(x + s * 88, 420, 'flat'), **kw)
    chair(c, x, 545, 300, yaw=90 * s, kind='wood')
    p.far()
    p.body()
    T = table(c, x + s * 98, 548, 300, W=.72, D=.45, H=.7)
    a, b = T.P(0, .71, 0)
    c.shape([(a - 32, b + 7, 1), (a - 26, b - 8, 1), (a + 26, b - 8, 1), (a + 32, b + 7, 1)], WHITE, 1.8)
    p._arm('far')
    p.near()

# our shop: floor, back wall with goods, veranda post and roof edge
c.path([rect(0, 800, 1500, 205)], mix(STONE, PAPER, .15))
c.ribbon([(-5, 800), (750, 800), (1505, 800)], 3, INK, .95)
c.path([rect(0, 0, 330, 800)], mix(PALE, PAPER, .4))
c.ribbon([(330, 0), (330, 400), (330, 800)], 4, INK, .95)
shelf(c, 128, 800, 640, W=.95, H=1.75, rows=5, ink=LINE, seed=6, col=mix(WOOD, PAPER, .45))
iron(c, -40, 1540, -50, 40, 0, 2)
c.ribbon([(-5, 56), (750, 56), (1505, 56)], 11, mix(WOOD, PAPER, .2), .95)
c.shape(rect(1458, 60, 32, 760), mix(WOOD, PAPER, .2), 3.6)

H = 860
k = Person(c, 430, 965, H, view='profile', face='right', pose='sit', who=7, sex='f', hair='bun', glasses=True, skin=1, top='blouse', top_col=MAROON, bottom_col=GREY, mood='concentrating',
           look=(750, 640), lean=11, near=at(752, 612, 'pen'), far=at(700, 586, 'flat', angle=14))
chair(c, 430, 965, H, yaw=90, kind='wood')
k.far()
k.body()
T = table(c, 890, 985, H, W=1.35, D=.62, H=.74)
# receipt book, a bound pad with a carbon copy turned over the top
P = T.P
c.shape(sharp([P(-.5, .745, .27), P(-.43, .745, -.2), P(.02, .745, -.2), P(.02, .745, .27)]), dark(ORANGE, .25), 4)
c.shape(sharp([P(-.49, .775, .255), P(-.425, .775, -.19), P(.01, .775, -.19), P(.01, .775, .255)]), ORANGE, 3.6)
c.path([[P(-.475, .777, .19), P(-.413, .777, -.175), P(-.37, .777, -.175), P(-.425, .777, .19)]], WHITE)   # the stub side
for i, z in enumerate((-.13, -.05, .03, .11, .19)):
    c.ribbon([P(-.35 - z * .14, .777, z), P((-.05, -.12, -.03, -.16, -.2)[i], .777, z)], 4.5, WHITE, .95)
c.shape(sharp([P(-.5, .76, .275), P(.02, .76, .275), P(.01, .775, .255), P(-.49, .775, .255)]), dark(ORANGE, .4), 2)
k._arm('far')
k.near()

# goods on the floor
c.path([[(1262, 962), (1450, 962), (1470, 984), (1250, 984)]], mix(STONE, SHADOW, .5))
sack(c, 1352, 975, 640)

# the till, with a crossed-out signal
c.shape(sharp([P(.2, .745, .2), P(.6, .745, .2), P(.56, .745, -.2), P(.24, .745, -.2)]), dark(STEEL, .25), 3.6)
x0, y0 = P(.4, .745, -.1)
c.shape([(x0 - 18, y0, 1), (x0 - 14, y0 - 44, 1), (x0 + 14, y0 - 44, 1), (x0 + 18, y0, 1)], DARK, 3.4)
c.shape(rrect(x0 - 92, y0 - 172, 184, 136, 12), DARK, 4)
c.path([rect(x0 - 80, y0 - 160, 160, 112)], mix(STEEL, INK, .45))
for r in (20, 38, 56):
    c.ribbon([(x0 + r * math.sin(a / 10), y0 - 72 - r * math.cos(a / 10)) for a in range(-8, 9)], 8, PALE, .95)
c.fill(oval(x0, y0 - 72, 7), PALE)
for w, col in ((14, mix(STEEL, INK, .45)), (7.5, WHITE)):
    c.ribbon([(x0 - 50, y0 - 146), (x0, y0 - 104), (x0 + 50, y0 - 62)], w, col, .95)
c.save(HERE / 'out' / '46.svg')
