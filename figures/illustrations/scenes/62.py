"""62: a delivery rider stops at a fork; one road is jammed with cars and the other lane is clear."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import kit  # noqa: E402
from kit import *  # noqa: E402,F403

CAPTION = 'One road is jammed and the other is clear. A good route planner sees the jam in time and offers the faster way.'

c = Canvas('Two ways from the fork',
           'A helmeted motorcycle rider with a parcel box stops at a fork, one foot on the ground. The road straight ahead is jammed with cars in both directions. '
           'The rider looks at the other road, a clear orange lane that runs up to the hills.')

hills(c, 346, 190, 9)
for x, h in ((420, 90), (880, 80), (1010, 60), (1455, 120)):
    mango(c, x, 366, h)
ground(c, 345)
c.ribbon([(-5, 345), (750, 345), (1505, 345)], 1.8, LINE)
shops(c, -40, 520, 440, 150, 3, 5)
shops(c, 770, 1130, 425, 125, 3, 8)
house(c, 1475, 470, 120, 3.4, CREAM)


def edges(mid, wid):
    m, w = curve(mid), curve([(a, 0) for a in wid])
    n = len(m)
    return [(m[i][0] + e * w[min(i, len(w) - 1)][0] / 2, m[i][1]) for e in (1,) for i in range(n)], [(m[i][0] - w[min(i, len(w) - 1)][0] / 2, m[i][1]) for i in range(n)]


JAM = edges([(800, 860), (782, 700), (737, 540), (710, 430), (700, 345)], (600, 480, 300, 150, 44))
FREE = edges([(1000, 900), (1140, 720), (1240, 570), (1282, 450), (1290, 345)], (600, 400, 215, 100, 22))
TAR = mix(STONE, PAPER, .1)
stem = [(-10, 742), (560, 742), (1200, 742), (1300, 900), (1284, 950), (1235, 990), (1150, 1010), (-10, 1010)]
for a, b in (JAM, FREE):
    c.ribbon(a, 5, LINE, .9)
    c.ribbon(b, 5, LINE, .9)
c.ribbon([(-10, 742), (300, 742), (600, 742)], 5, LINE, .9)
c.path([JAM[0] + JAM[1][::-1]], TAR)
c.path([stem], TAR)
c.path([FREE[0] + FREE[1][::-1]], TAR)
with c.clip(sharp([(700, 300), (1500, 300), (1500, 925), (700, 645)])):
    c.path([FREE[0] + FREE[1][::-1]], ORANGE)
for a, b in ((40, 160), (270, 390), (500, 620), (730, 850), (960, 1080)):
    c.path([rect(a, 950, b - a, 12)], WHITE)
n = len(FREE[0])
for i, j in ((.28, .36), (.43, .5), (.57, .63), (.7, .75), (.82, .86)):   # centre dashes of the clear lane
    q = []
    for t in (i, (i + j) / 2, j):
        k = int(t * (n - 1))
        r, l = FREE[0][k], FREE[1][k]
        q.append(((r[0] + l[0]) / 2, r[1], (r[0] - l[0]) * .013))
    c.path([[(x - w, y) for x, y, w in q] + [(x + w, y) for x, y, w in q[::-1]]], WHITE)
grass(c, 985, 1080, 580, 5, 15, 1)
matoke(c, 1040, 540, 105)
stall(c, 1462, 720, 200, 1.5, ink=LINE, seed=3)

# the jam: traffic going away keeps left, traffic coming towards us is on its own left (our right)
for y, x, h, kind, yaw, col in ((412, 696, 50, 'minibus', 180, WHITE), (412, 725, 50, 'saloon', 0, PALE), (452, 690, 68, 'saloon', 180, STEEL), (455, 738, 68, 'minibus', 0, CREAM),
                                (512, 684, 98, 'minibus', 180, WHITE), (518, 762, 98, 'saloon', 0, MAROON), (590, 684, 130, 'saloon', 180, DUST), (606, 798, 134, 'saloon', 0, WHITE),
                                (700, 689, 168, 'saloon', 180, PALE)):
    vehicle(c, x, y, h, kind, yaw, col, w=.9)


class Stopped(Person):
    """A rider who has put the near foot on the ground."""

    def _skeleton(s):
        super()._skeleton()
        if s.pose == 'ride':
            sd, H, K, A, heel = s.legs[0]
            s.legs[0] = (sd, H, (H[0] * 1.3, 268, 92), (H[0] * 1.6, 45, 28), 0)


kit.Person = Stopped
H = 560
R, _ = boda(c, 322, 905, H, 'right', NAVY, rider=dict(who=3, skin=2, top='jacket', top_col=OLIVE, inner=CREAM, bottom_col=GREY, hat_col=CREAM, mood='concentrating', look=(1200, 560)))
kit.Person = Person
m = H / 1.7
carton(c, 322 - .73 * m, 905 - .8 * m, H, W=.38, H=.36, D=.36, yaw=12, col=TAN)
c.save(HERE / 'out' / '62.svg')
