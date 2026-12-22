"""64: a technician climbs to a hilltop phone tower with a generator hut; a control room far below watches."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import kit  # noqa: E402
from kit import *  # noqa: E402,F403

CAPTION = 'The control room knows the tower only by its readings. It must be sure the fault is real before it sends someone up the hill.'

c = Canvas('A long climb to one tower',
           'A technician with a tool bag climbs a red-earth path to a fenced phone tower beside an orange generator hut on a hilltop. '
           'Far below in the valley, an operator in a small control room watches screens with charts.')
hills(c, 520, 210, 11)
hills(c, 560, 90, 4)
ground(c, 555)
c.ribbon([(-5, 555), (400, 552), (900, 555)], 1.8, LINE)
for x, y, h in ((30, 600, 95), (430, 575, 60), (505, 585, 70), (640, 575, 55)):
    mango(c, x, y, h)

# the control room in the valley, front wall cut away
x0, x1, fl, tp = 62, 408, 735, 500
c.path([rect(x0 - 20, fl, x1 - x0 + 60, 16)], SHADOW)
c.path([rect(x0, tp, x1 - x0, fl - tp)], '#ECF0EF')
c.path([rect(x0, fl - 34, x1 - x0, 34)], SAND)
for i in range(2):                                                     # wall screens: charts of the readings
    c.shape(rect(x0 + 168 + i * 82, tp + 32, 72, 52), DARK, 2)
    c.fill(rect(x0 + 173 + i * 82, tp + 37, 62, 42), WHITE)
    q = [(x0 + 177 + i * 82 + k * 9, tp + 60 + (6, -4, 3, -8, 2, 9, 14)[k] * (1 if i else -.8)) for k in range(7)]
    c.ribbon(q, 3, NAVY, .9)
chair(c, x0 + 118, fl - 8, 168, yaw=90, kind='office')
op = Person(c, x0 + 118, fl - 8, 176, view='profile', face='right', pose='sit', who=6, sex='f', hair='bun', skin=2, top='blouse', top_col=MAROON, bottom_col=NAVY, look=(x0 + 230, tp + 60),
            near=at(x0 + 166, fl - 82, 'flat', angle=5), far=at(x0 + 168, fl - 83, 'flat', angle=5))
op.far()
op.body()
table(c, x0 + 216, fl - 2, 172, W=1.35, D=.45, kind='desk')
screen(c, x0 + 246, fl - 76, 176, view='side', face='left')
op.near()
for x in (x0 - 10, x1 - 4):
    c.shape(rect(x, tp - 4, 14, fl - tp + 8), mix(STONE, BROWN, .2), 2.4)
iron(c, x0 - 34, x1 + 34, tp - 56, tp, 0, 2)

# the hill in front, with the path up to the gate
GR = mix(OLIVE, PAPER, .5)
hill = [(-10, 812), (200, 800), (430, 752), (640, 640), (800, 520), (930, 452), (1100, 430), (1300, 432), (1510, 445), (1510, 1010, 1), (-10, 1010, 1)]
c.shape(hill, GR, 3, ink=LINE)
c.fill([(150, 1010, 1), (330, 925), (560, 862), (800, 760), (900, 650), (930, 560), (1010, 492), (1070, 484), (1110, 492), (1060, 560), (1040, 660), (960, 800), (760, 930), (640, 1010, 1)], mix(EARTH, BROWN, .12))
for x, y, r in ((1010, 850, 40), (1330, 760, 52), (1190, 930, 34), (180, 880, 30)):
    c.shape([(x - r, y), (x - r * .7, y - r * .6), (x, y - r * .8), (x + r * .8, y - r * .45), (x + r, y)], STONE, 2.6, ink=LINE)
grass(c, 1080, 1480, 690, 10, 18, 2)
grass(c, 1060, 1480, 880, 10, 22, 6)
grass(c, 10, 130, 930, 4, 18, 3)
grass(c, 690, 860, 600, 4, 14, 8)

# tower, hut, fence
mast(c, 1345, 455, 430, col=GREY)
F = Cam(c, 1215, 505, 205, eye=1.6)
fence = lambda pts, a: [F.line([(p[0], .05, p[1]), (p[0], 1.55, p[1])], a) for p in pts]
back = [(-1.95 + .65 * i, -1.3) for i in range(8)]
for v in (.5, 1.0, 1.5):
    F.line([(-1.95, v, -1.3), (2.6, v, -1.3)], .7, GREY)
fence(back, .9)
G = Cam(c, 1130, 500, 205, yaw=-20, eye=1.6)
G.box(-.95, .95, 0, .1, -.6, .6, STONE)
G.box(-.88, .88, .1, 1.95, -.55, .55, ORANGE)
G.box(-1.02, 1.02, 1.95, 2.05, -.68, .68, STEEL)
G.box(-.7, -.12, .12, 1.75, .55, .57, dark(ORANGE, .28), .7)
G.box(.08, .74, .95, 1.6, .55, .57, dark(ORANGE, .12), .7)
for i in range(5):
    G.line([(.13, 1.05 + i * .12, .58), (.69, 1.05 + i * .12, .58)], 1.1)
G.line([(-.2, .95, .59), (-.2, 1.08, .59)], 1.6)
q = G.P(.6, 2.05, -.2)
c.shape(rect(q[0] - 9, q[1] - 52, 18, 52), GREY, 3)                    # exhaust pipe
c.shape(rect(q[0] - 14, q[1] - 62, 28, 12), DARK, 3)
c.ink([G.P(.88, 1.2, 0), (1270, 390), (1318, 420)], 3, col=DARK)       # power cable
for v in (.5, 1.0, 1.5):                                               # near side of the fence, with a gate gap at the path
    F.line([(-1.95, v, -1.3), (-1.95, v, .5)], .8, GREY)
    F.line([(-.95, v, .5), (2.6, v, .5)], .8, GREY)
    F.line([(2.6, v, -1.3), (2.6, v, .5)], .8, GREY)
fence([(-1.95, .5), (-1.95, -.4)] + [(-.95 + .71 * i, .5) for i in range(6)] + [(2.6, -.4)], 1.2)

# the technician
c.path([oval(610, 905, 120, 14, 16)], mix(EARTH, BROWN, .4))
tech = Person(c, 610, 898, 540, view='profile', face='right', pose='walk', step=.8, lean=11, who=10, skin=3, beard='goatee', hat='cap', hat_col=CREAM, mood='tired',
       top='shirt', top_col=PALE, sleeve='long', vest=NAVY, bottom_col=GREY, look=(1130, 330), near=at(585, 668, 'grip', angle=80), far=at(722, 624, 'relax', angle=35))
tech.far()
tech.body()
c.shape(sharp([(534, 676), (546, 672), (558, 730), (546, 733)]), WOOD, 3)              # hammer handle, head up
c.shape(sharp([(518, 672), (556, 660), (560, 674), (522, 687)]), STEEL, 3)
c.shape(sharp([(632, 672), (643, 675), (630, 732), (619, 729)]), STEEL, 3)             # spanner
c.shape([(626, 676, 1), (626, 654, 1), (634, 664, 1), (644, 666, 1), (650, 658, 1), (652, 680, 1)], STEEL, 3)
c.ink([(542, 722), (556, 684), (585, 668), (614, 684), (628, 722)], 10)
c.ink([(542, 722), (556, 684), (585, 668), (614, 684), (628, 722)], 4, col=TAN)
c.shape([(522, 712, 1), (648, 712, 1), (660, 786), (650, 794), (520, 794), (510, 786)], TAN, 4)   # open canvas bag
c.ribbon([(520, 719), (585, 719), (650, 719)], 9, BROWN, .95)
for x in (526, 568, 610):                                              # outside pockets
    c.shape(rect(x, 748, 34, 38), mix(TAN, WHITE, .2), 2.6)
tech.near()                                                           # the fingers close round the handle
c.save(HERE / 'out' / '64.svg')
