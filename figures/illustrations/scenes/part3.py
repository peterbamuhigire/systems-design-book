"""Part 3: an architect and a site foreman look at a table model of three small buildings joined by paths."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import kit  # noqa: E402
from kit import *  # noqa: E402,F403

CAPTION = 'Three buildings could stand anywhere. The paths between them decide how the site will work, and they are cheap to move on a model.'

c = Canvas('Three buildings and the paths between them',
           'In a site office an architect points a pencil at a table model. Three small buildings on the model are joined by orange paths. '
           'A site foreman in a hard hat, holding a rolled drawing, looks on from the other side.')


def hard(p, col):
    """A builder's hard hat on a drawn head: a high dome, a ridge and a rim all the way round."""
    h = p.head
    a, arc = h.region(kit._HAIRLINE['cap'], col, 26, 'top', h.w)
    if abs(h.sa) > .8:
        ridge, rim = [(0, -70, 92), (0, -104, 62), (0, -128, 10), (0, -126, -50), (0, -104, -96)], [(0, -47, 118), (0, -56, 60), (0, -46, 0), (0, -34, -70), (0, -28, -104)]
    else:
        ridge, rim = [(0, -62, 96), (0, -98, 72), (0, -126, 22)], [(-84, -34, -20), (-80, -42, 40), (-50, -46, 88), (0, -45, 112), (50, -46, 88), (80, -42, 40), (84, -34, -20)]
    q = curve([h.pt(*k) for k in ridge])
    c.ribbon(q, 15 * h.k + h.w * 1.6, INK, .9)
    c.ribbon(q, 15 * h.k, mix(col, WHITE, .35), .9)
    q = curve([h.pt(*k) for k in rim])
    c.ribbon(q, 17 * h.k + h.w * 1.7, INK, .8)
    c.ribbon(q, 17 * h.k, dark(col, .1), .8)


# the site office
room(c, 640)
c.shape(rect(560, 90, 400, 280), mix(PALE, PAPER, .3), 3, ink=LINE)            # window on the building site
with c.clip(rect(560, 90, 400, 280)):
    hills(c, 300, 90, 3)
    ground(c, 300, y2=372)
    for x in (690, 760, 830, 900):                                              # a frame of columns and beams going up
        c.shape(rect(x, 170, 12, 160), STONE, 1.8, ink=LINE)
    for y in (166, 236):
        c.shape(rect(676, y, 250, 13), STONE, 1.8, ink=LINE)
    for x in (700, 770, 840, 905):
        c.ribbon([(x, 166), (x, 140)], 1.8, LINE)
    mango(c, 610, 318, 70)
c.ribbon([(760, 90), (760, 230), (760, 370)], 3, LINE, .95)
c.shape(rect(545, 368, 430, 16), mix(WOOD, PAPER, .4), 2.4, ink=LINE)
c.shape(rect(40, 120, 230, 170), mix(PALE, PAPER, .2), 2.2, ink=LINE)            # a plan on the wall, shapes only
for q in (rect(66, 146, 70, 50), rect(170, 146, 74, 34), rect(170, 216, 74, 50)):
    c.shape(q, WHITE, 1.8, ink=LINE)
c.ribbon([(136, 172), (153, 172), (170, 165)], 1.8, LINE, .9)
c.ribbon([(207, 180), (207, 200), (207, 216)], 1.8, LINE, .9)

# the architect, behind the table
T = Cam(c, 730, 1010, 900, 0, eye=4.6, w=4)
arch = Person(c, 440, 985, 900, view='tq', face='right', lean=14, who=7, sex='f', hair='braids', skin=2, glasses=True, top='blouse', top_col=CREAM, bottom_col=NAVY, mood='speaking',
              look=(760, 640), near=at(330, 610, 'flat', angle=80), far=at(*T.P(-.17, .8, .07), 'pen', angle=50))
arch.draw()

# the table and the model
wood = mix(WOOD, WHITE, .12)
for X in (-.92, .84):
    T.box(X, X + .08, 0, .72, .38, .46, dark(WOOD, .12))
T.box(-1.0, 1.0, .7, .76, -.5, .5, wood)
T.box(-.72, .72, .76, .785, -.4, .4, mix(OLIVE, PAPER, .55))
Y = .787


def path(a, b, w=.055):
    (x0, z0), (x1, z1) = a, b
    L = math.hypot(x1 - x0, z1 - z0)
    u, v = (z1 - z0) / L * w, -(x1 - x0) / L * w
    T.quad([(x0 + u, Y, z0 + v), (x1 + u, Y, z1 + v), (x1 - u, Y, z1 - v), (x0 - u, Y, z0 - v)], ORANGE, .75)


A, B, C, J = (-.5, -.1), (.1, -.27), (.52, .08), (0, .16)
for p in (A, B, C):
    path(p, J)
c.shape([T.P(J[0] + .085 * math.cos(i * math.tau / 14), Y, J[1] + .085 * math.sin(i * math.tau / 14)) for i in range(14)], ORANGE, 3)


def building(p, w, d, h, col, roof):
    (x, z) = p
    x0, x1, z0, z1 = x - w / 2, x + w / 2, z - d / 2, z + d / 2
    T.box(x0, x1, Y, Y + h, z0, z1, col, .8)
    if roof == 'flat':
        T.box(x0 - .012, x1 + .012, Y + h, Y + h + .02, z0 - .012, z1 + .012, STONE, .7)
    else:
        t = Y + h + .075
        T.quad([(x0 - .02, Y + h, z0 - .02), (x1 + .02, Y + h, z0 - .02), (x1 - .03, t, z), (x0 + .03, t, z)], dark(STEEL, .1), .8)
        T.quad([(x0 - .02, Y + h, z1 + .02), (x1 + .02, Y + h, z1 + .02), (x1 - .03, t, z), (x0 + .03, t, z)], STEEL, .8)
        e = x1 if x < 0 else x0
        o = .02 if x < 0 else -.02
        T.quad([(e + o, Y + h, z0 - .02), (e + o, Y + h, z1 + .02), (e - o * 1.5, t, z)], dark(STEEL, .25), .8)
    n = max(2, round(w / .08))
    for i in range(n):
        u = x0 + w * (i + .5) / n
        if i == n // 2:
            T.quad([(u - .016, Y, z1 + .001), (u + .016, Y, z1 + .001), (u + .016, Y + h * .6, z1 + .001), (u - .016, Y + h * .6, z1 + .001)], NAVY, .5)
        else:
            T.quad([(u - .016, Y + h * .4, z1 + .001), (u + .016, Y + h * .4, z1 + .001), (u + .016, Y + h * .72, z1 + .001), (u - .016, Y + h * .72, z1 + .001)], mix(NAVY, PALE, .5), .5)


def bush(x, z, r=.035):
    p = T.P(x, Y + r * .7, z)
    k = T.scale(x, z) / 1.7 * r
    c.shape(oval(p[0], p[1], k, k * .95, 8), OLIVE, 2.4)


bush(-.2, -.32)
bush(-.28, -.3, .03)
bush(.5, -.28)
building(B, .3, .2, .15, CREAM, 'flat')
building(A, .3, .2, .1, PALE, 'gable')
building(C, .24, .22, .1, WHITE, 'gable')
bush(-.55, .28)
bush(-.2, .3, .03)
bush(.3, .32)
arch._arm('far')
arch._arm('near')

# the foreman, on our side of the table
f = Person(c, 1238, 1120, 1000, view='profile', face='left', who=10, age='adult', build='heavy', beard='goatee', skin=4, top='shirt', top_col=OLIVE, bottom_col=BROWN, mood='concentrating',
           look=(800, 720), near=at(1185, 668, 'grip', angle=165), far=at(1118, 640, 'flat', angle=172))
f.far()
f.body()
hard(f, WHITE)
c.shape(sharp([(1040, 655), (1470, 575), (1478, 625), (1048, 705)]), WHITE, 4)
c.shape(oval(1044, 680, 12, 26, 10), mix(PALE, WHITE, .3), 3.4)
f.near()
c.save(HERE / 'out' / 'part3.svg')
