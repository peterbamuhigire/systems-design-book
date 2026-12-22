"""27: a paid parcel waits on the counter while the sender looks at a motorcycle stand with no motorcycle."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'The sender has paid, but there is no rider to take the parcel. If none comes, the money must find its way back.'

c = Canvas('A paid parcel and no rider',
           'At a parcel office counter a tied parcel waits beside a clerk. The sender, with a receipt in hand, turns to look at a motorcycle-taxi stand. '
           'Its bench is empty, two helmets hang from the beam and there is no motorcycle.')
hills(c, 330, 120, 6)
mango(c, 640, 372, 120)
shops(c, 690, 1560, 372, 122, 5, 9)
ground(c, 372)
road(c, 470, 610, earth=False)

# the empty stand: roof, posts, bench, painted bays, a picture sign
S = Cam(c, 1165, 800, 470)
c.path([[S.P(-.98, 0, .62), S.P(.98, 0, .62), S.P(.98, 0, -.5), S.P(-.98, 0, -.5)]], mix(SHADOW, EARTH, .3))
for x in (-.98, -.33, .33, .98):
    c.path([[S.P(x - .025, 0, -.5), S.P(x + .025, 0, -.5), S.P(x + .025, 0, .66), S.P(x - .025, 0, .66)]], WHITE)
for x in (-.98, .95):
    S.box(x, x + .05, 0, 1.95, -.5, -.45, WOOD, .8)
S.box(-.7, .7, .4, .45, -.45, -.2, WOOD, .8)
for x in (-.62, .56):
    S.box(x, x + .06, 0, .4, -.4, -.3, dark(WOOD), .8)
a, b = S.P(-1.2, 1.9, .3), S.P(1.2, 2.3, -.5)
iron(c, a[0], b[0], b[1], a[1], 26, 2.2)
for x, col in ((-.45, NAVY), (.28, MAROON)):  # helmets on pegs under the roof
    X, Y = S.P(x, 1.45, -.4)
    c.ink([(X, Y - 112), (X, Y - 40)], 3)
    c.shape([(X - 36, Y + 16, 1), (X - 40, Y - 12), (X - 22, Y - 40), (X + 8, Y - 42), (X + 34, Y - 24), (X + 38, Y + 2, 1), (X + 12, Y + 4), (X + 10, Y + 20, 1)], col, 3.4)
    c.ink([(X - 30, Y - 8), (X, Y - 14), (X + 34, Y - 10)], 2.4, col=PAPER)
# the picture sign on the roof
c.shape(rect(1070, 38, 190, 118), PAPER, 3)
for x in (1096, 1234):
    c.ribbon([(x, 156), (x, 178)], 5, dark(WOOD))
for x in (1118, 1212):
    c.ink(oval(x, 122, 19), 5, col=NAVY, closed=True)
c.shape([(1118, 120), (1132, 96), (1118, 86), (1160, 84), (1176, 92), (1190, 84), (1198, 96), (1206, 118), (1180, 122), (1150, 124)], NAVY, 1, ink=NAVY)
c.ink([(1194, 90), (1190, 70), (1178, 66)], 5, col=NAVY)

# the parcel office: wall, roof, counter
c.shape(rect(-10, -10, 150, 950), mix(SAND, PAPER, .45), 2, ink=LINE)
c.fill(rect(-10, 700, 150, 240), mix(MAROON, PAPER, .6))
c.shape(sharp([(-10, 890), (640, 890), (720, 1010), (-10, 1010)]), mix(STONE, PAPER, .3), 2.4, ink=LINE)
iron(c, -40, 690, -30, 70, 0, 2)
c.ribbon([(-5, 86), (340, 86), (680, 86)], 12, mix(WOOD, PAPER, .3), .95)
c.shape(rect(590, 92, 24, 806), mix(WOOD, PAPER, .2), 2.4, ink=LINE)
H = 760
clerk = Person(c, 205, 905, 730, view=48, face='right', who=14, sex='f', age='adult', hair='braids', skin=1, top='blouse', top_col=PALE, apron=NAVY, bottom_col=GREY, mood='worried',
               look=(640, 330), near=at(176, 528, 'flat', angle=25), far=at(330, 505, 'flat', angle=10))
clerk.far()
clerk.body()
T = table(c, 300, 940, H, 1.2, .6, .95, 0, kind='counter')
clerk.near()
B = Cam(c, 410, T.P(0, .95, .02)[1], 760, 14)  # the parcel, tied with string
c.path([oval(415, B.y - 4, 118, 12)], dark(WOOD, .2))
B.box(-.22, .22, 0, .27, -.14, .14, ORANGE, 1.1)
for q in ([(0, 0, .14), (0, .27, .14), (0, .27, -.14)], [(-.22, .14, .14), (.22, .14, .14), (.22, .14, -.14)]):
    B.line(q, 1.3, CREAM)
c.ink([(x + B.P(0, .27, .14)[0], y + B.P(0, .27, .14)[1]) for x, y in ((0, 0), (-26, -20), (-34, -4), (0, 0), (30, -18), (32, 0), (0, 0))], 4, col=CREAM)
clerk._arm('far')
c.path([oval(690, 968, 120, 14, 18)], mix(SHADOW, EARTH, .3))
person(c, 690, 962, 810, view=82, face='right', who=20, sex='m', skin=3, top='shirt', top_col=OLIVE, bottom_col=GREY, mood='puzzled', look=(1165, 640), turn=None,
       near=at(795, 560, 'pinch', 'slip', WHITE, item_scale=1.6), far=at(852, 474, 'open', angle=-8))
c.save(HERE / 'out' / '27.svg')
