"""3: a free motorcycle taxi rider and a waiting passenger in Mbarara; behind them the cut cable lies in its trench."""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'A free rider and a waiting passenger. With the cable cut, the app must either refuse the ride or accept it without being sure.'

c = Canvas('A cut cable between a rider and a ride',
           'On a Mbarara roadside a woman frowns at her phone while a helmeted motorcycle taxi rider waits near her. '
           'Behind them an open trench holds a thick cable that has been cut in two, its thin strands showing at both ends.')

hills(c, 330, 250, 9)
mango(c, 890, 326, 80)
matoke(c, 652, 328, 96)
shops(c, -70, 600, 330, 128, 4, 5)
shops(c, 985, 1570, 330, 128, 4, 11)
stall(c, 800, 340, 100, W=2.0, goods=OLIVE, ink=LINE, seed=3)
ground(c, 330)
road(c, 372, 470, None)

# spoil heap and spade on the road side of the trench
c.shape([(560, 560), (640, 505), (735, 474), (800, 492), (880, 480), (985, 520), (1060, 562)], mix(EARTH, BROWN, .28), 3, ink=LINE)
for x, y in ((650, 528), (735, 506), (820, 520), (905, 512), (960, 540)):
    c.hatch(x, y, 12, 3, 4, 8, -5, 1.6, col=LINE)
for w, col in ((14, INK), (8, WOOD)):  # spade left standing in the soil
    c.ribbon([(738, 492), (752, 425), (766, 358)], w, col, .95)
    c.ribbon([(742, 354), (766, 358), (790, 363)], w, col, .95)

# trench: far wall, floor, near lip
WALL, FLOOR = mix(EARTH, BROWN, .55), mix(BROWN, DARK, .35)
c.shape([(-20, 566, 1), (300, 560), (760, 556), (1200, 562), (1520, 558, 1), (1520, 700, 1), (1100, 706), (700, 700), (300, 708), (-20, 702, 1)], WALL, 3.4)
c.fill([(-20, 652, 1), (300, 648), (760, 652), (1200, 646), (1520, 650, 1), (1520, 698, 1), (1100, 704), (700, 698), (300, 706), (-20, 700, 1)], FLOOR)
for i, x in enumerate(range(20, 1500, 74)):
    c.hatch(x, 580 + (i * 37) % 44, 9, 2, 3, 3, 16, 1.6, col=dark(WALL, .3))

# the one cable, cut: it lies on the trench floor and the two ends spring up out of the dark
def cable(x0, x1, y0, y1, d, r=17):
    """Even thickness: level from x0, then rising to the cut end at (x1, y1)."""
    mid, up, low = [], [], []
    for i in range(41):
        t = i / 40
        k = max(0, (t - .45) / .55)
        mid.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * k * k * (1.6 - .6 * k) + 3 * math.sin(t * 9)))
    for i, (x, y) in enumerate(mid):
        p, q = mid[max(0, i - 1)], mid[min(40, i + 1)]
        n = math.hypot(q[0] - p[0], q[1] - p[1])
        nx, ny = -(q[1] - p[1]) / n * r, (q[0] - p[0]) / n * r
        up.append((x - nx, y - ny))
        low.append((x + nx, y + ny))
    tip = mid[-1]
    for k, (dx, dy) in enumerate(((36, -58), (50, -42), (56, -22), (50, -2))):  # bare strands fan out
        s0 = (tip[0] - d * 4, tip[1] - 9 + k * 6)
        p = [s0, (tip[0] + d * dx * .55, tip[1] + dy * .62), (tip[0] + d * dx, tip[1] + dy)]
        c.ribbon(p, 11, INK, .95)
        c.ribbon(p, 6, WHITE if k % 2 else PALE, .95)
    c.shape([(*up[0], 1)] + up[1:-1] + [(*up[-1], 1), (*low[-1], 1)] + low[-2:0:-1] + [(*low[0], 1)], ORANGE, 4)


cable(-40, 556, 668, 594, 1)
cable(1540, 712, 666, 600, -1)
c.shape([(-20, 700, 1), (300, 706), (700, 698), (1100, 704), (1520, 698, 1), (1520, 1010, 1), (-20, 1010, 1)], mix(EARTH, PAPER, .45), 3.4)
grass(c, 420, 760, 716, 5, 22, 3)
grass(c, 1330, 1500, 720, 3, 22, 8)
for x, y in ((470, 800), (640, 900), (520, 960), (1390, 940)):
    c.hatch(x, y, 11, 0, 6, 7, -2, 1.4, col=LINE)

c.path([oval(270, 958, 130, 17, 18)], mix(SHADOW, PAPER, .25))
c.path([oval(1090, 908, 330, 17, 18)], mix(SHADOW, PAPER, .25))
boda(c, 1090, 905, 570, 'left', NAVY,
     rider=dict(who=8, skin=3, top='jacket', top_col=OLIVE, inner=CREAM, bottom_col=GREY, hat_col=CREAM, mood='neutral', look=(330, 470)))
person(c, 262, 955, 640, view='tq', face='right', who=13, sex='f', hair='braids', skin=2, top='blouse', top_col=CREAM, bottom='skirt', bottom_col=MAROON,
       mood='worried', far=at(412, 560, 'phone', col=DARK, angle=-40), look=(412, 545), near=at(180, 690, 'grip', 'bag', NAVY))
c.save(HERE / 'out' / '3.svg')
