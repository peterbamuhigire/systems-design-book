"""39: in a revenue hall one of four counters is closed; a guide sends arrivals to the counters that still work."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'The counters stand for the portal\'s servers. When one closes, the guide must notice and send people on, with every return filed once.'

c = Canvas('One counter closed, three still open',
           'A busy hall with four service counters. The third, in orange, is empty and an upturned chair stands on it. Clerks serve people at the other three. '
           'In front, a guide points two arrivals with envelopes towards the open counters, and another man is already on his way there.')

room(c, 430)
for x in (60, 1440):
    pot(c, x, 520, 330)
c.ribbon([(-5, 60), (750, 60), (1505, 60)], 5, mix(STEEL, PAPER, .3), .95)
X = (215, 570, 925, 1280)
for i, x in enumerate(X):  # a blank board hangs over every counter
    c.shape(rect(x - 100, 88, 200, 46), mix((NAVY, NAVY, GREY, NAVY)[i], PAPER, .5), 2, ink=LINE)
    for e in (-70, 70):
        c.ribbon([(x + e, 62), (x + e, 88)], 1.6, LINE)
C = 440
staff = [dict(who=1, sex='f', hair='bun', skin=1, top='blouse', top_col=CREAM), dict(who=4, skin=3, hair='cropped', glasses=True, top='shirt', top_col=PALE), None,
         dict(who=8, sex='f', hat='hijab', hat_col=DUST, skin=2, top='blouse', top_col=SAND)]
for i, x in enumerate(X):
    if staff[i]:
        s = Person(c, x - 20, 520, C, view=(16, -18, 0, 14)[i], look=(x + 40, 330), **staff[i])
        s.near_t, s.far_t = at(*s.B(s.nside * 95, 545, 110), 'flat'), at(*s.B(-s.nside * 95, 545, 110), 'flat')
        s.far().body()
    T = table(c, x, 560, C, 1.12, .5, 1.02, 0, kind='counter', col=ORANGE if i == 2 else WOOD)
    if staff[i]:
        s._arm('far')
        s._arm('near')
        c.shape(sharp([T.P(.2, 1.02, -.1), T.P(.42, 1.02, -.1), T.P(.44, 1.02, .16), T.P(.21, 1.02, .16)]), WHITE, 2)

# the upturned chair on the closed counter: seat down, legs in the air
K = Cam(c, 925, 560 - C / 1.7 * 1.02, C, 24)
q = [(-.22, .22, 0, .04, -.22, .22, mix(WOOD, DARK, .25))]
K.boxes(q)
for a in (-.22, .185):
    for b in (-.22, .185):
        K.box(a, a + .035, .04, .46, b, b + .035, mix(WOOD, DARK, .25), .8)
K.box(-.2, .2, .2, .23, -.21, -.19, mix(WOOD, DARK, .25), .7)
K.box(-.2, .2, .2, .23, .19, .21, mix(WOOD, DARK, .25), .7)

# people being served
for x, y, kw in ((262, 640, dict(who=11, skin=2, hair='cropped', top='shirt', top_col=OLIVE, bottom_col=DARK, view=160, face='left')),
                 (610, 645, dict(who=14, sex='f', hair='braids', skin=1, top='blouse', top_col=MAROON, bottom_col=SAND, view=165, face='left')),
                 (1320, 640, dict(who=17, skin=3, hair='balding', top='jacket', top_col=GREY, bottom_col=NAVY, view=158, face='left'))):
    person(c, x, y, 470, **kw)

for x, y in ((735, 955), (1140, 960), (1370, 950), (315, 822)):
    c.path([oval(x, y, 110, 15, 16)], mix(SHADOW, PAPER, .2))
person(c, 1375, 948, 640, view=80, face='left', pose='walk', step=.6, who=21, hair='cropped', beard='full', skin=1, mood='worried', top='shirt', top_col=CREAM, bottom_col=NAVY, look=(790, 420),
       near=at(1290, 640, 'pinch', 'envelope', PALE, angle=170, item_scale=1.5), far=at(1355, 660))
person(c, 1145, 958, 640, view=58, face='left', pose='walk', step=.5, who=22, sex='f', hat='wrap', hat_col=NAVY, skin=3, mood='neutral', top='blouse', top_col=PALE, bottom_col=MAROON, look=(790, 430),
       far=at(1045, 655, 'pinch', 'envelope', CREAM, angle=175, item_scale=1.5), near=at(1210, 655, 'relax'))
person(c, 320, 820, 570, view=145, face='right', pose='walk', step=.6, who=27, hat='kufi', hat_col=WHITE, skin=2, top='kanzu', top_col=DUST,
       far=at(240, 575, 'relax'), near=at(410, 575, 'pinch', 'envelope', WHITE, angle=60, item_scale=1.4))
person(c, 735, 953, 680, view=38, face='right', who=25, sex='f', hair='bun', skin=2, mood='speaking', top='jacket', top_col=NAVY, inner=WHITE, bottom_col=GREY, look=(1060, 430),
       near=at(545, 520, 'point', angle=190), far=at(835, 620, 'open', angle=20))
c.save(HERE / 'out' / '39.svg')
