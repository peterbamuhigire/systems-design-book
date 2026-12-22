"""Part 7: an investigator finds the one odd slip among many that look alike."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'Nearly every slip is honest. The odd one must be found while the customer waits, and stopping the wrong one costs money too.'

c = Canvas('One slip among many',
           'An investigator leans over a table covered with rows of blank slips that all look alike. A magnifying glass rests over one orange slip with a cut corner. A dark phone lies beside the slips.')
H = 1420
room(c, 640, skirting=False)
cabinet(c, 1290, 640, 560, yaw=-12, drawers=4)
window(c, 210, 420, 230, 280)

# the table, seen from above
T = Cam(c, 750, 1140, 830, 0, eye=5.2, dist=9, w=3.4)
y = .74
XS, ZS = [-1.17 + .3 * i for i in range(8)], [-.27, -.07, .12, .31, .5]
OX, OZ, R = XS[5], ZS[2], 112
gx, gy = T.P(OX, y, OZ)
hx, hy = gx - R * .8, gy - R * .55                       # where the handle meets the rim
ex, ey = hx - 160, hy - 96
HX, HY = (hx + ex) / 2 - 22, (hy + ey) / 2 - 14

who = Person(c, 500, 1480, H, view='tq', face='right', who=19, sex='f', hair='bun', glasses=True, skin=2, top='jacket', top_col=NAVY, inner=CREAM, mood='concentrating', lean=12, nod=14,
             look=(900, 790), near=at(345, 690, 'flat', angle=40), far=at(HX, HY, 'grip', angle=52))
who.draw()

T.box(-1.62, 1.62, y - .06, y, -.42, .72, WOOD, 1.2)


def slip(X, Z, a=0.0, col=WHITE, cut=False, w=.112, d=.066):
    ca, sa = math.cos(a), math.sin(a)
    q = [(-w, -d), (w, -d), (w, d), (-w, d)] if not cut else [(-w, -d), (w * .45, -d), (w, -d * .1), (w, d), (-w, d)]
    q = [(X + u * ca - v * sa, y, Z + u * sa + v * ca) for u, v in q]
    s = [T.P(p[0] + .01, y, p[2] + .012) for p in q]
    c.path([s], dark(WOOD, .22))
    T.quad(q, col, .75)


rr = random.Random(4)
for j, z in enumerate(ZS):
    for i, x in enumerate(XS):
        if (i, j) != (5, 2):
            slip(x, z, rr.uniform(-.05, .05))
# the shadow, the enlarged slip and the glass
c.path([oval(gx + 12, gy + 16, R + 10, (R + 10) * .86)], dark(WOOD, .25))
c.path([oval(gx, gy, R, R * .88, 30)], mix(PALE, WHITE, .45))
with c.clip(oval(gx, gy, R, R * .88, 30)):
    slip(OX + .01, OZ, .16, ORANGE, True, .155, .1)
lens = oval(gx, gy, R, R * .88, 30)
c.ribbon(lens + [lens[0]], 20, INK, loop=True)
c.ribbon(lens + [lens[0]], 11, STEEL, loop=True)
c.ribbon(curve([(gx - R * .66, gy - R * .3), (gx - R * .5, gy - R * .55), (gx - R * .22, gy - R * .68)]), 8, WHITE)
c.ribbon([(hx, hy), lerp((hx, hy), (ex, ey), .5), (ex, ey)], 34, INK, .95)
c.ribbon([lerp((hx, hy), (ex, ey), .03), lerp((hx, hy), (ex, ey), .5), lerp((hx, hy), (ex, ey), .975)], 25, BROWN, .95)

# the phone, dark, beside the slips
q = [(1.19, .06), (1.4, .06), (1.4, .48), (1.19, .48)]
c.path([[T.P(a + .015, y, b + .02) for a, b in q]], dark(WOOD, .25))
T.box(1.19, 1.4, y, y + .02, .06, .48, DARK, 1)
T.quad([(1.21, y + .021, .1), (1.38, y + .021, .1), (1.38, y + .021, .44), (1.21, y + .021, .44)], PALE, .6)
for z in (.17, .25, .33):
    T.line([(1.24, y + .022, z), (1.29, y + .022, z), (1.35, y + .022, z)], 1.2, STEEL)

who._arm('near')
who._arm('far')
c.save(HERE / 'out' / 'part7.svg')
