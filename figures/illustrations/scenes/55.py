"""55: a small pile of school bags on a table in front of a large crowd holding up phones."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'Eight bags and a crowd: the online sale in small. Five hundred bags, thousands of parents, and everyone presses Buy at the same second.'

c = Canvas('Fewer bags than buyers',
           'Eight school bags are piled on a table in front of a row of shops. Behind the table stands a crowd of parents, and most of them hold up a phone. There are more people than bags.')
import kit  # noqa: E402

thin = kit._thin
kit._thin = lambda q, tol: thin(q, tol * 8.5)  # the crowd only: fewer points keep the file small
ground(c, 330, mix(EARTH, PAPER, .15))
shops(c, -60, 1560, 335, 150, 6, 9)
c.path([rect(-5, 335, 1510, 670)], mix(EARTH, PAPER, .15))
r = random.Random(5)
P = []
for j, (y, h, xs) in enumerate(((640, 390, (60, 215, 350, 640, 860, 1080, 1272, 1464)), (800, 500, (228, 505, 985, 1322)), (1010, 640, (130, 385, 1125, 1385)))):
    for i, x in enumerate(xs):
        w = someone(len(P) + 3, look=(750, 760), mood=('speaking', 'concentrating', 'surprised', 'pleased', 'worried')[(i * 2 + j) % 5])
        if w['top'] in ('gomesi', 'dress'):
            w['top'] = 'blouse'
        face = 'left' if x > 750 else 'right'
        k = 1 if face == 'right' else -1
        w['near'] = at(x - k * h * .13, y - h * (1.09 + r.uniform(-.04, .05)) + {60: 40, 350: 46, 860: 28, 1272: 32, 130: 28}.get(x, 0), 'phone_back', col=(NAVY, DARK, GREY)[(i + j) % 3], angle=-90) if (i + j) % 4 != 3 or x in (130, 385, 1385) else None
        w['view'] = ('tq', 25, 35)[(i + j) % 3]
        P.append((x, y, h, face, w))
with c.clip(rect(-5, -5, 1510, 835)):  # the table hides the rest
    for x, y, h, f, w in P:
        person(c, x, y, h, face=f, **w)
kit._thin = thin


def bag(x, y, s, t, deg=0):
    """School bag standing up, front towards us; (x, y) = middle of its base, s = height."""
    T = aff(x, y, deg, s / 100)
    k = mix(ORANGE, WHITE, t) if t >= 0 else dark(ORANGE, -t)
    w = 4
    c.ink([(-12, -96), (-10, -112), (10, -112), (12, -96)], w * 2.2, T)
    c.ink([(-12, -96), (-10, -112), (10, -112), (12, -96)], w, T, dark(ORANGE, .3))
    c.shape([(-36, 0, 1), (-39, -40), (-35, -78), (-18, -98), (18, -98), (35, -78), (39, -40), (36, 0, 1)], k, w, T)
    c.ink([(-33, -58), (-28, -80), (0, -89), (28, -80), (33, -58)], w * .7, T)
    c.shape([(-27, -6, 1), (-28, -44, 1), (28, -44, 1), (27, -6, 1)], mix(k, WHITE, .14), w * .8, T)
    c.ink([(-28, -35), (0, -32), (28, -35)], w * .6, T)
    c.shape(rect(-3, -36, 6, 9), CREAM, w * .5, T)


c.shape([(-20, 800, 1), (1520, 800, 1), (1560, 880, 1), (-60, 880, 1)], mix(WOOD, PAPER, .3), 4)
c.shape([(-60, 880, 1), (1560, 880, 1), (1560, 1020, 1), (-60, 1020, 1)], mix(NAVY, PAPER, .12), 4)
for i in range(13):
    c.ink([(40 + i * 118, 884), (34 + i * 118, 940), (42 + i * 118, 1004)], 2.4, col=dark(NAVY, .4))
y = 852
c.path([oval(752, 852, 300, 16)], mix(WOOD, BROWN, .3))
for q in ((560, 0, 150, .05), (690, 0, 150, -.08), (820, 0, 150, .1), (950, 0, 150, -.04), (622, 138, 146, -.1), (757, 138, 146, .08), (888, 138, 146, 0), (752, 272, 142, .04)):
    bag(q[0], y - q[1], q[2], q[3], (q[0] % 7) - 3)
c.save(HERE / 'out' / '55.svg')
