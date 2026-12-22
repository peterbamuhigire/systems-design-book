"""10: a dispatcher counts motorcycles through a gate while one late rider is still on the hill."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'Close the count now and it misses the rider still on the hill. Wait for that rider and the count comes late.'

c = Canvas('One rider still on the hill',
           'A dispatcher sits at an open book beside a road, pen in hand, with a clock on the table. Three motorcycles pass a raised gate close together. '
           'The dispatcher looks up at one more rider, far behind the rest, who is only now coming over a hill.')
H = 920

hills(c, 300, 150, 9)
for x, h in ((120, 60), (330, 44)):
    mango(c, x, 372, h)
house(c, 520, 380, 92, W=8)
ground(c, 372)
# the near hill, with the road over its crest
hill = curve([(560, 478), (680, 432), (810, 356), (960, 268), (1130, 222), (1290, 214), (1420, 238), (1520, 290)])
c.path([hill + [(1520, 560), (560, 560)]], mix(OLIVE, PAPER, .55))
c.ribbon(hill, 2.4, LINE)
E1 = mix(EARTH, PAPER, .25)
L = curve([(1530, 262), (1420, 236), (1290, 232), (1190, 244), (1160, 276), (1210, 312), (1310, 350), (1360, 410), (1350, 480)])
R = curve([(1530, 292), (1420, 262), (1300, 256), (1232, 262), (1222, 276), (1262, 298), (1380, 332), (1462, 400), (1500, 480)])
c.path([L + R[::-1]], E1)
c.ribbon(L, 2, LINE)
c.ribbon(R, 2, LINE)
matoke(c, 1000, 430, 84)
matoke(c, 1090, 452, 96)
mango(c, 860, 404, 62)
grass(c, 700, 1200, 470, 16, 12, 3)
c.path([[(-5, 476), (1320, 476), (1505, 470), (1505, 618), (-5, 618)]], E1)
c.ribbon([(-5, 476), (650, 477), (1318, 476)], 2, LINE)
c.ribbon([(-5, 618), (750, 619), (1505, 618)], 2, LINE)
for x, y in ((90, 505), (700, 600), (1010, 602), (1400, 600)):
    c.ribbon([(x, y), (x + 60, y + 1)], 1.6, LINE)

# the gate: a hut-side post and its lifted barrier
c.shape(rect(753, 330, 34, 146), STONE, 3)
c.shape(rect(745, 318, 50, 16), mix(STONE, WHITE, .4), 3)

# the late rider, in orange on the crest
boda(c, 1290, 250, 178, 'left', ORANGE, rider=dict(who=9, top='shirt', top_col=ORANGE, skin=3, bottom_col=DARK))

for x, y, col, tc, who, sk, bt in ((1312, 566, OLIVE, CREAM, 3, 2, GREY), (976, 566, MAROON, PALE, 4, 4, NAVY), (560, 566, NAVY, SAND, 6, 1, BROWN)):
    boda(c, x, y, 285, 'left', col, rider=dict(who=who, top='shirt', top_col=tc, skin=sk, bottom_col=bt))

c.shape(rect(749, 480, 42, 176), STONE, 4)
c.shape(rect(739, 466, 62, 18), mix(STONE, WHITE, .4), 4)
A = aff(770, 492, -87)
c.shape(rect(-70, -11, 510, 22), WHITE, 4, A)
for i in range(5):
    c.path([sharp([A(p) for p in rect(20 + i * 88, -10, 44, 20)])], NAVY)
c.shape(rect(-96, -20, 46, 40), DARK, 4, A)
c.shape(oval(770, 492, 11), STEEL, 3)

# the dispatcher at the table
D = Person(c, 300, 1075, H, view='profile', face='right', pose='sit', who=16, sex='f', age='adult', hair='puff', glasses=True, skin=1, mood='puzzled', top='blouse', top_col=PALE,
           bottom='skirt', bottom_col=NAVY, look=(1290, 150), near=at(628, 680, 'pen', angle=22), far=at(545, 694, 'flat', angle=8))
chair(c, 300, 1075, H, yaw=90, kind='wood')
D.far()
D.body()
T = table(c, 860, 1090, H, W=1.6, D=.62, kind='table')
ledger(c, *T.P(-.3, .74, .06), H * 1.1, col=NAVY)
x, y = T.P(.5, .74, .02)
c.path([oval(x, y + 3, 78, 10)], mix(WOOD, BROWN, .35))
for e in (-1, 1):
    c.shape([(x + e * 30, y - 24), (x + e * 52, y + 3), (x + e * 36, y + 3), (x + e * 12, y - 18)], DARK, 3)
clock(c, x, y - 78, H, 9, 58, r=.145)
D._arm('far')
D.near()
c.save(HERE / 'out' / '10.svg')
