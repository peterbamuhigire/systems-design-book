"""30: a farmer's question runs along a chain of twelve messengers, each with a small post, away over the hills."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

import math  # noqa: E402

CAPTION = 'One question now passes through a dozen hands. Each messenger must find the next, and if one is missing, no answer comes back.'

c = Canvas('A question with twelve messengers',
           'A farmer stands in a maize field and holds up a phone. Below the field a winding path runs away to the hills, past twelve small huts. '
           'Beside each hut one messenger in an orange shirt walks with an envelope.')
hills(c, 300, 130, 7)
c.fill(rect(-5, 296, 260, 40), mix(OLIVE, PAPER, .68))
c.shape([(-20, 330, 1), (200, 292), (520, 262), (860, 250), (1200, 268), (1520, 300), (1520, 1010, 1), (-20, 1010, 1)], mix(OLIVE, PAPER, .72), 1.8, ink=LINE)
for x, h in ((680, 34), (1420, 38)):
    mango(c, x, 272, h)
# twelve posts along a winding path, near to far: (x, y, which side the hut stands)
P = [(800, 958, 1), (1025, 932, 1), (1250, 892, 1), (1335, 768, 1), (1172, 712, -1), (985, 690, -1), (880, 610, -1), (1040, 562, 1), (1215, 535, 1), (1350, 488, 1), (1225, 442, -1), (1095, 412, -1)]
N = len(P)
pts = [(x, y, 70 + (y - 400) * .24) for x, y, d in P]
path = [(660, 985, 210)] + pts + [(1010, 384, 58), (985, 350, 46), (1040, 318, 34)]
up = curve([(x, y - h * .13) for x, y, h in path])
dn = curve([(x, y + h * .13) for x, y, h in path])
c.path([up + dn[::-1]], mix(EARTH, PAPER, .25))
c.ribbon(up, 1.6, LINE)
c.ribbon(dn, 1.6, LINE)


def hut(x, y, h):
    m = h / 1.7 * .56
    T = aff(x, y, 0, m)
    w = .8 + h * .0035
    c.shape([(-.95, 0, 1), (-.95, -1.55, 1), (.95, -1.55, 1), (.95, 0, 1), (0, .1)], mix(CREAM, SAND, .4), w, T)
    c.fill([(-.95, -.4, 1), (0, -.3), (.95, -.4, 1), (.95, 0, 1), (0, .1), (-.95, 0, 1)], mix(MAROON, PAPER, .35), T)
    c.shape(sharp([(-.28, .06), (-.28, -1.25), (.28, -1.25), (.28, .06)]), GREY, w, T)
    c.shape([(-1.3, -1.35, 1), (-.6, -1.95), (0, -2.65, 1), (.6, -1.95), (1.3, -1.35, 1), (0, -1.22)], mix(TAN, BROWN, .15), w, T)
    if h > 90:
        for u in (-.8, -.4, 0, .4, .8):
            c.ink([(u * .25, -2.35), (u * 1.15, -1.42)], w * .8, T, dark(TAN, .35))


for i in range(N - 1, -1, -1):
    x, y, h = pts[i]
    nx = pts[i + 1][0] if i < N - 1 else x + 5
    f = 1 if nx > x else -1
    hut(x - f * h * .56, y - h * .2, h)
    if h > 60:
        c.path([oval(x, y, h * .2, h * .02, 10)], mix(EARTH, BROWN, .25))
    face = 'right' if f > 0 else 'left'
    p = Person(c, x, y, h, view=(112, 90, 104)[i % 3], face=face, pose='walk', step=(1, .8, .9)[i % 3], who=i, sex='mf'[i % 2], skin=(3, 1, 2, 4)[i % 4], top='tshirt', top_col=ORANGE,
               bottom=('trousers', 'skirt', 'shorts', 'skirt')[i % 4], bottom_col=(NAVY, DARK, GREY, NAVY)[i % 4], hair=('cropped', 'bun', 'cropped', 'puff')[i % 4], lean=9)
    if h > 60:
        p.near_t = at(x + f * h * .22, y - h * .64, 'pinch', 'envelope', WHITE, item_scale=1.5)
        p.far_t = at(x - f * h * .13, y - h * .5, 'fist')
    p.draw()


def maize(x, y, s, seed, cob=True):
    """One maize plant, s pixels tall."""
    r = __import__('random').Random(seed)
    T = aff(x, y, r.uniform(-3, 3), s, r.random() < .5)
    g = (mix(OLIVE, '#4F6B2F', .35), mix(OLIVE, PAPER, .15), dark(OLIVE, .15))
    for u in (-.05, -.02, .015, .05):
        c.ribbon([T((0, -.86)), T((u * .6, -.95)), T((u * 1.5, -1.0))], 4, mix(TAN, BROWN, .2))
    c.shape([(-.013, 0, 1), (-.008, -.88, 1), (.008, -.88, 1), (.013, 0, 1)], g[1], 2.6, T)
    for i in range(6):
        v, d = -.16 - i * .125, 1 if i % 2 else -1
        L = (.3 - abs(i - 2) * .03) * r.uniform(.9, 1.1)
        c.shape([(0, v, 1), (d * L * .4, v - .14), (d * L * .85, v - .09), (d * L * 1.1, v + .06, 1), (d * L * .75, v - .035), (d * L * .4, v - .06), (0, v + .04, 1)], g[i % 3], 2.6, T)
    if cob:
        c.shape([(.005, -.4, 1), (.02, -.5), (.055, -.56), (.07, -.5), (.045, -.41)], mix(CREAM, OLIVE, .35), 2.4, T)
        c.ink([(.055, -.55), (.075, -.6), (.095, -.6)], 3, T, BROWN)


# the field on the near slope
c.shape([(-20, 700, 1), (180, 705), (420, 760), (600, 860), (700, 1010, 1), (-20, 1010, 1)], mix(EARTH, BROWN, .22), 3)
for i, (x, y, s) in enumerate(((40, 790, 520), (160, 770, 470), (500, 860, 470))):
    maize(x, y, s, i)
person(c, 330, 1330, 1060, view=74, face='right', who=30, sex='f', hat='wrap', hat_col=NAVY, skin=3, top='blouse', top_col=CREAM, bottom_col=MAROON, mood='puzzled', look=(640, 520),
       near=at(560, 640, 'phone', col=GREY, angle=-52), far=at(350, 860))
for i, (x, y, s) in enumerate(((90, 1080, 640), (430, 1120, 440), (225, 1150, 430), (585, 1090, 330))):
    maize(x, y, s, i + 9)
c.save(HERE / 'out' / '30.svg')
