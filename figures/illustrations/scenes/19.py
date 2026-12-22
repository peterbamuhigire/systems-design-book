"""Chapter 19: a teller hands a member a receipt while a courier rides away with a copy of the ledger."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'The member has the receipt, but the first copy of the ledger is only now leaving. If the branch burns first, what proves the deposit?'

c = Canvas('A receipt now, a copy of the ledger later',
           'At the window of a small branch office a teller, with an open ledger beside her, hands a receipt to a member on the veranda. '
           'On the road in front a courier in a helmet rides away with a closed orange ledger strapped behind him.')

# the branch: a painted wall with a service window, under an iron-sheet roof
WALL = mix(CREAM, PAPER, .3)
c.fill(rect(-5, -5, 1510, 700), mix(PALE, WHITE, .35))
hills(c, 560, 150, 8)
mango(c, 1330, 600, 110)
shops(c, 1090, 1560, 610, 120, 3, 5)
ground(c, 610, mix(EARTH, PAPER, .45))
c.fill(rect(-5, 60, 1065, 610), WALL)
c.fill(rect(-5, 520, 1065, 150), mix(NAVY, PAPER, .62))
c.ribbon([(1060, 60), (1060, 360), (1060, 670)], 2.6, LINE)
c.ribbon([(-5, 520), (500, 520), (1060, 520)], 1.8, LINE)
c.shape(rect(-20, 670, 1130, 34), mix(STONE, PAPER, .3), 2.6, ink=LINE)  # veranda step
c.fill(rect(-20, 640, 1105, 30), mix(STONE, PAPER, .55))
c.ribbon([(-5, 640), (500, 640), (1085, 640)], 1.6, LINE)

# door, half open, to the right of the window
c.shape(rect(836, 190, 164, 450), mix(NAVY, PAPER, .3), 3, ink=LINE)
for y in (214, 430):
    c.shape(rect(858, y, 120, 190), mix(NAVY, PAPER, .42), 2, ink=LINE)
c.shape(oval(980, 420, 6), STONE, 2, ink=LINE)

# window opening with the room behind
c.shape(rect(96, 150, 480, 330), mix(SHADOW, PAPER, .45), 4)
with c.clip(rect(98, 152, 476, 330)):
    for y in (246, 344, 442):  # older ledgers on the shelf
        for i in range(7):
            w, h = 15 + (i * 5 + y) % 7, 58 + (i * 13 + y) % 16
            c.shape(rect(104 + i * 21, y - h, w, h), mix((NAVY, MAROON, STEEL, SAND, OLIVE)[(i * 2 + y // 98) % 5], PAPER, .45), 1.8, ink=LINE)
        c.shape(rect(96, y, 164, 9), mix(WOOD, PAPER, .35), 2, ink=LINE)
    teller = Person(c, 330, 812, 660, view=60, face='right', who=21, sex='f', skin=2, hair='braids', earring=CREAM, top='blouse', top_col=PALE, bottom_col=NAVY, mood='pleased', look=(700, 270),
                    near=at(300, 458, 'flat', angle=30), far=at(572, 392, 'pinch', 'slip', WHITE, item_scale=1.7))
    teller.far()
    teller.body()
c.ribbon([(96, 480), (96, 150), (576, 150), (576, 480)], 11, INK, 1)
c.ribbon([(96, 480), (96, 150), (576, 150), (576, 480)], 6, WOOD, 1)
c.shape(sharp([(76, 466), (596, 466), (616, 494), (56, 494)]), mix(WOOD, WHITE, .2), 3.6)
c.shape(rect(56, 494, 560, 18), WOOD, 3.6)
ledger(c, 232, 484, 560, col=NAVY)
teller._arm('near')
teller._arm('far')

# the member on the veranda
c.path([oval(722, 672, 90, 10, 14)], mix(STONE, SHADOW, .7))
person(c, 722, 670, 590, view='profile', face='left', who=22, sex='m', age='old', skin=3, hair='balding', beard='full', top='jacket', top_col=GREY, inner=WHITE, bottom_col=DARK, mood='pleased',
       look=(430, 260), near=at(626, 384, 'open', angle=165), far=at(716, 400))

# plants and a bench by the wall
for x, h in ((112, 420), (1010, 380)):
    pot(c, x, 664, h, col=mix(EARTH, PAPER, .1))
table(c, 330, 662, 420, W=1.5, D=.3, H=.42, kind='bench', col=mix(WOOD, PAPER, .15))

# roof on posts, over the veranda
c.fill(rect(-5, -5, 1115, 70), mix(STEEL, PAPER, .5))
iron(c, -40, 1112, -40, 66, 0, 2.4)
c.ribbon([(-5, 82), (500, 82), (1106, 82)], 12, mix(WOOD, PAPER, .2), .95)
c.shape(rect(1080, 86, 20, 600), mix(WOOD, PAPER, .2), 2.6, ink=LINE)
c.shape(rect(22, 86, 20, 600), mix(WOOD, PAPER, .2), 2.6, ink=LINE)

grass(c, 20, 640, 752, 12, 15, 4)
# the road and the courier, riding away to the right on the lane by the building
c.fill(rect(-5, 796, 1510, 210), mix(GREY, PAPER, .6))
c.ribbon([(-5, 796), (750, 793), (1505, 796)], 3, LINE)
for x in range(20, 1500, 210):
    c.fill(sharp([(x, 976), (x + 110, 976), (x + 104, 988), (x - 8, 988)]), WHITE)
BX, BY, BH = 1130, 950, 600
m = BH / 1.7
boda(c, BX, BY, BH, 'right', NAVY, rider=dict(who=23, sex='m', skin=1, top='jacket', top_col=OLIVE, bottom_col=DARK, hat_col=CREAM, mood='neutral', look=(1500, 560)))
P = lambda X, Y: (BX + X * m, BY - Y * m)
x0, y0 = P(-.97, .81)
x1, y1 = P(-.46, 1.2)
c.shape(rect(x0 - 10, y0 - 3, x1 - x0 + 20, 9), DARK, 3)  # carrier
for x in (x0 + 26, x1 - 40):
    c.ribbon([(x, y0 + 4), (x + 4, y0 + 18)], 6, DARK, .95)
# the ledger: back cover, thick block of pages, front cover with a spine
c.shape(sharp([(x0 + 26, y1 - 30), (x1 + 24, y1 - 30), (x1 + 24, y0 - 24), (x1, y0 - 3), (x0, y0 - 3), (x0, y1)]), dark(ORANGE, .3), 3.6)
c.shape(sharp([(x0 + 4, y1), (x0 + 26, y1 - 24), (x1 + 16, y1 - 24), (x1 + 16, y0 - 22), (x1 - 4, y0 - 4), (x1 - 4, y1)]), CREAM, 2.4)
for i in (6, 12, 18):
    c.ribbon([(x0 + 6 + i, y1 - i), (x1 - 4 + i * .9, y1 - i), (x1 - 4 + i * .9, y0 - 6 - i * .8)], 1.4, GREY, .9)
c.shape(sharp([(x0, y1), (x1, y1), (x1, y0 - 3), (x0, y0 - 3)]), ORANGE, 4)
c.shape(rect(x0, y1, 28, y0 - y1 - 3), dark(ORANGE, .3), 3)
for y in (y1 + 22, (y0 + y1) / 2, y0 - 26):
    c.ribbon([(x0 + 2, y), (x0 + 26, y)], 4, dark(ORANGE, .55), .95)
for y, e in ((y1, 1), (y0 - 3, -1)):
    c.shape(sharp([(x1 - 26, y), (x1, y), (x1, y + e * 26)]), dark(ORANGE, .3), 2.4)
c.shape(rect(x0 + 62, y1 + 26, 78, 34), CREAM, 2.6)
xm = (x0 + x1) / 2 + 12
for q in ([(x0 - 8, y0 + 2), (xm, (y0 + y1) / 2 + 20), (x1 + 2, y1 - 1), (x1 + 18, y1 - 26)], [(x1 + 6, y0 + 2), (xm, (y0 + y1) / 2 + 20), (x0 + 2, y1 - 1), (x0 + 24, y1 - 28)]):  # cord
    c.ribbon(q, 5.5, INK, .95)
c.save(HERE / 'out' / '19.svg')
