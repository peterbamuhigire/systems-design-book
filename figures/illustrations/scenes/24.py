"""Chapter 24: coffee buyers follow an online auction on their phones; a tray of green beans stands in front."""
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'The beans stay still while their price moves. A buyer who sees it two seconds late bids against a price that has already gone.'

c = Canvas('The price of these beans',
           "In a coffee exporter's room three buyers follow an online auction, two on phones and one on a laptop. One of them picks up a bean. A screen on the wall shows the price as bars. "
           'On the long table in front of them stands an orange tray of pale green, unroasted coffee beans. Full sacks of coffee lean against the wall.')
H = 1000
room(c, 640)
window(c, 1130, 420, 330, 270)
R = random.Random(24)

# the auction on a wall screen: the price bars that the buyers also have on their phones
c.shape(rrect(470, 60, 270, 190, 10), GREY, 3, ink=LINE)
c.fill(rect(484, 74, 242, 162), WHITE)
with_screen(c, aff(0, 0), 496, 84, 218, 142, 'chart', 1.6)

# a shelf of sample jars, and sacks by the wall
c.shape(rect(20, 142, 390, 16), WOOD, 3)
for i in range(6):
    x = 52 + i * 65
    c.shape(rrect(x - 22, 76, 44, 66, 8), mix(PALE, WHITE, .4), 2.6)
    c.fill(rect(x - 19, 102, 38, 37), mix(OLIVE, CREAM, .3 + .08 * (i % 3)))
    c.shape(rect(x - 20, 64, 40, 14), STEEL, 2.4)
for x, y in ((40, 700), (600, 690), (1020, 690)):
    sack(c, x, y, 420)

# the third buyer, at a side table with a laptop
chair(c, 1376, 850, 640, yaw=-90, part='under')
E3 = Person(c, 1376, 850, 640, view='profile', face='left', pose='sit', who=73, sex='m', age='old', skin=3, hair='balding', glasses=True, top='shirt', top_col=mix(STEEL, WHITE, .3), bottom_col=DARK, mood='concentrating', look=(1090, 520),
            near=at(1226, 566, 'flat', angle=170), far=at(1218, 562, 'flat', angle=170))
E3.far(); E3.body()
T3 = table(c, 1166, 850, 640, W=.72, D=.55)
screen(c, 1164, 572, 640, kind='laptop', view='side', face='right')
E3._arm('far'); E3.near()

# two buyers behind the long table
A = Person(c, 320, 1130, H, view='tq', face='right', pose='stand', who=71, sex='f', skin=2, hat='wrap', hat_col=NAVY, top='blouse', top_col=WHITE, bottom_col=TAN, mood='surprised', look=(520, 460),
           far=at(520, 520, 'phone_back', col=DARK, angle=-80, item_scale=1.2), near=at(376, 726, 'pinch', angle=62, flip=True))
A.far(); A.body()
A._arm('far')
B = Person(c, 868, 1120, H, view='tq', face='left', pose='stand', who=72, sex='m', skin=4, top='polo', top_col=OLIVE, bottom_col=DARK, mood='neutral', look=(676, 400),
           far=at(690, 450, 'phone_back', col=DARK, angle=-100, elbow=-1, item_scale=1.2))
B.far(); B.body(); B.near()
B._arm('far')

# the long table and the tray
c.shape(sharp([(70, 652), (1090, 652), (1200, 880), (-60, 880)]), WOOD, 4)
c.shape(sharp([(-60, 880), (1200, 880), (1200, 936), (-60, 936)]), mix(WOOD, BROWN, .25), 4)
c.shape(rect(40, 936, 70, 80), WOOD, 4)
c.shape(rect(1040, 936, 70, 80), WOOD, 4)
c.path([sharp([(290, 862), (930, 862), (915, 872), (310, 872)])], mix(WOOD, BROWN, .4))
c.shape(sharp([(350, 696), (870, 696), (936, 836), (284, 836)]), ORANGE, 4)
c.fill(sharp([(376, 712), (844, 712), (890, 818), (330, 818)]), mix(OLIVE, BROWN, .25))
G = [mix(OLIVE, CREAM, t) for t in (.18, .34, .48)]
for j in range(8):
    y = 720 + j * 13
    e = (y - 712) / 106
    lo, hi = 388 - 42 * e, 832 + 42 * e
    n = 17
    for i in range(n):
        x = lo + (hi - lo) * (i + .5 * (j % 2)) / (n - .5) + R.uniform(-3, 3)
        a = R.uniform(-50, 50)
        q = aff(x, y + R.uniform(-2, 2), a)
        c.shape(oval(0, 0, 16.5, 11, 10), G[R.randrange(3)], 1.8, q)
        c.ink([(-12, 0), (0, 2), (12, 0)], 1.6, q)
c.shape(sharp([(284, 836), (936, 836), (932, 866), (288, 866)]), ORANGE, 4)
A._arm('near')
c.save(HERE / 'out' / '24.svg')
