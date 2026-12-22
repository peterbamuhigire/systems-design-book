"""Part 1: one food stall with one cook and three customers, and the same stall grown large with a long line."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import kit  # noqa: E402
from kit import *  # noqa: E402,F403

CAPTION = 'One pot and one cook are enough for three customers. A long line needs more hands, a bigger pot and a way to see who is waiting.'

c = Canvas('The same stall, before and after it grew',
           'Two views of one roadside food stall with a striped awning. On the left one cook serves three customers from an orange pot. '
           'On the right the stall is longer, four cooks work behind it and a line of ten people bends back into the distance.')

LEFT, RIGHT = [(-5, -5), (640, -5), (640, 1005), (-5, 1005)], [(664, -5), (1505, -5), (1505, 1005), (664, 1005)]
STEW = mix(MAROON, BROWN, .4)


def pot_(x, y, s, col=ORANGE, ladle=None):
    """A cooking pot standing on (x, y), s = its width."""
    r = s / 2
    c.fill(oval(x, y, r * 1.02, s * .06), dark(WOOD, .3))
    for e in (-1, 1):
        c.ribbon(curve([(x + e * r * .95, y - s * .5), (x + e * r * 1.26, y - s * .52), (x + e * r * 1.24, y - s * .36), (x + e * r * .98, y - s * .34)]), 7, INK, .9)
    c.shape([(x - r, y - s * .62, 1), (x - r * 1.0, y - s * .3), (x - r * .84, y, 1), (x + r * .84, y, 1), (x + r * 1.0, y - s * .3), (x + r, y - s * .62, 1)], col, 4)
    c.shape(oval(x, y - s * .62, r * 1.05, s * .12, 12), mix(col, WHITE, .25), 3.6)
    c.fill(oval(x, y - s * .61, r * .88, s * .085, 12), STEW)
    if ladle:
        c.ribbon([(x + s * .05, y - s * .6), lerp((x + s * .05, y - s * .6), ladle, .5), ladle], 7, INK, .95)
        c.ribbon([(x + s * .05, y - s * .6), lerp((x + s * .05, y - s * .6), ladle, .5), ladle], 3, STEEL, .95)


def steam(x, y, s):
    for d in (-.24, .02, .27):
        c.ink([(x + d * s, y), (x + d * s + 8, y - s * .16), (x + d * s - 5, y - s * .32), (x + d * s + 6, y - s * .5)], 3, col=mix(LINE, PAPER, .35))


def frame(x, y, m, W, stripes):
    """Poles and awning of the stall."""
    X = W * m / 2
    for e in (-1, 1):
        c.shape(rect(x + e * X * .96 - 5, y - 2.3 * m, 10, 2.26 * m), dark(WOOD, .2), 2.6)
    a, b, d = y - 2.72 * m, y - 2.24 * m, y - 2.12 * m
    for i in range(stripes):
        u, v = [-1 + 2 * (i + k) / stripes for k in (0, 1)]
        col = (NAVY, CREAM)[i % 2]
        c.shape(sharp([(x + X * 1.02 * u, a), (x + X * 1.02 * v, a), (x + X * 1.12 * v, b), (x + X * 1.12 * u, b)]), col, 2.6)
        p, q = x + X * 1.12 * u, x + X * 1.12 * v
        c.shape([(p, b, 1), (q, b, 1), (q, d - 6, 1), ((p + q) / 2, d + 8), (p, d - 6, 1)], col, 2.6)


def bench(x, y, m, W):
    """The serving table with its cloth."""
    X = W * m / 2
    c.shape(sharp([(x - X * .97, y - .9 * m), (x + X * .97, y - .9 * m), (x + X, y - .74 * m), (x - X, y - .74 * m)]), mix(WOOD, WHITE, .15), 3.4)
    n = round(W / .33)
    c.shape([(x - X, y - .74 * m, 1), (x + X, y - .74 * m, 1), (x + X, y - .1 * m, 1), (x + X / 2, y - .07 * m), (x, y - .1 * m), (x - X / 2, y - .07 * m), (x - X, y - .1 * m, 1)], STEEL, 3.4)
    for i in range(1, n):
        a = x - X + 2 * X * i / n
        c.ink([(a, y - .7 * m), (a + 3, y - .4 * m), (a - 2, y - .13 * m)], 1.8, col=dark(STEEL, .4))


def plate(x, y, s, food=True):
    c.shape(oval(x, y, s, s * .27, 12), WHITE, 2.8)
    if food:
        c.shape([(x - s * .6, y - 2), (x - s * .3, y - s * .34), (x + s * .1, y - s * .28), (x + s * .4, y - s * .36), (x + s * .62, y - 2), (x, y + s * .1)], SAND, 2)


def legless(p):
    """Behind the cloth: do not draw what the cloth hides."""
    p._leg = lambda i: None
    p._skirt = lambda: None
    return p


fine = kit._thin
raw = c.path


def no_specks(subs, fill):
    """Leave out marks too small to see."""
    subs = [q for q in subs if len(q) and max(max(p[0] for p in q) - min(p[0] for p in q), max(p[1] for p in q) - min(p[1] for p in q)) > 4]
    if subs:
        raw(subs, fill)


c.path = no_specks


def coarse(t):
    """Coarser curves for small people, to keep the file small."""
    kit._thin = lambda q, tol: fine(q, max(tol, t))


COOK = dict(who=8, sex='f', hat='wrap', hat_col=MAROON, skin=3, top='blouse', top_col=PALE, apron=WHITE, bottom_col=NAVY)

# ---------------------------------------------------------------- before: the small stall
with c.clip(LEFT):
    hills(c, 405, 120, 5)
    mango(c, 560, 440, 150)
    ground(c, 405)
    grass(c, 420, 640, 470, 5, 11, 2)
    x, y, H = 205, 880, 450
    m = H / 1.7
    c.path([oval(x, y - 4, 215, 26, 16)], mix(EARTH, SHADOW, .6))
    coarse(.5)
    cook = Person(c, 150, 868, H, view='tq', face='right', mood='pleased', look=(440, 520), near=at(118, 622, 'flat', angle=60), far=at(268, 560, 'fist', angle=60), **COOK)
    legless(cook).draw()
    bench(x, y, m, 1.36)
    pot_(292, 662, 112, ladle=(262, 548))
    steam(292, 578, 112)
    for i in range(3):
        c.shape(oval(84, 654 - i * 7, 38, 10, 12), WHITE, 2.4)
    cook._arm('far')
    frame(x, y, m, 1.36, 6)
    for px, py in ((430, 905), (496, 885), (604, 905)):
        c.path([oval(px, py, 48, 9, 12)], mix(EARTH, SHADOW, .6))
    person(c, 602, 905, 455, view='profile', face='left', who=14, age='old', skin=3, hair='balding', beard='full', top='shirt', top_col=DUST, bottom_col=BROWN, look=(400, 480), near=at(560, 660, 'relax', angle=100))
    person(c, 500, 884, 425, view='tq', face='left', who=3, sex='f', hair='braids', skin=1, top='dress', top_col=OLIVE, look=(300, 560))
    a = Person(c, 424, 905, 455, view='profile', face='left', who=2, skin=2, top='shirt', top_col=CREAM, bottom_col=GREY, mood='pleased', look=(200, 440),
               near=at(385, 640, 'open', angle=178), far=at(392, 646, 'open', angle=178))
    a.far()
    a.body()
    plate(370, 632, 32)
    a.near()

# ---------------------------------------------------------------- after: the same stall, grown
with c.clip(RIGHT):
    hills(c, 405, 120, 5)
    mango(c, 1330, 440, 150)
    shops(c, 1395, 1640, 470, 100, 2, 4)
    ground(c, 405)
    c.path([[(1500, 560), (1230, 600), (1230, 660), (1505, 640)]], mix(EARTH, PAPER, .3))
    x, y, H = 912, 890, 340
    m = H / 1.7
    c.path([oval(x, y - 4, 290, 24, 16)], mix(EARTH, SHADOW, .6))
    line = [(1205, 910, 340), (1278, 902, 338), (1350, 880, 323), (1414, 846, 300), (1462, 800, 270), (1470, 744, 232), (1430, 700, 202), (1372, 668, 180), (1310, 646, 165), (1252, 630, 154)]
    look = [(1010, 640), (1060, 680), (1160, 600), (1200, 650), None, None, None, None, None, None]
    views = ['profile', 'tq', 'profile', 'tq', 60, 'back_tq', 'profile', 'profile', 'tq', 'profile']
    faces = ['left', 'left', 'left', 'left', 'left', 'left', 'right', 'right', 'right', 'right']
    for i in range(9, -1, -1):
        px, py, h = line[i]
        coarse(.62 if h > 230 else .85)
        c.path([oval(px, py, h * .1, h * .02, 12)], mix(EARTH, SHADOW, .6))
        kw = someone(i * 3 + 11, look=look[i])
        if i == 0:
            continue
        person(c, px, py, h, view=views[i], face=faces[i], **kw)
    coarse(.5)
    cooks = [Person(c, 712, 878, H, view='tq', face='right', who=21, skin=1, hat='cap', hat_col=WHITE, top='tshirt', top_col=OLIVE, apron=WHITE, mood='concentrating', look=(760, 690),
                    near=at(705, 698, 'flat', angle=70), far=at(776, 690, 'fist', angle=70)),
             Person(c, 842, 876, H, view='front', who=12, sex='f', hat='wrap', hat_col=NAVY, skin=2, top='blouse', top_col=CREAM, apron=WHITE, look=(960, 660), mood='speaking'),
             Person(c, 966, 878, H, view='tq', face='right', mood='pleased', look=(1220, 610), near=at(941, 700, 'flat', angle=80), far=at(1028, 640, 'fist', angle=60), **COOK),
             Person(c, 1092, 878, H, view='tq', face='right', who=16, skin=4, hat='cap', hat_col=WHITE, top='shirt', top_col=DUST, apron=WHITE, look=(1230, 610), far=at(1140, 700, 'flat', angle=60))]
    for p in cooks:
        legless(p).draw()
    bench(x, y, m, 2.56)
    pot_(1044, 726, 120, ladle=(1022, 630))
    steam(1044, 640, 120)
    pot_(776, 726, 84, GREY, ladle=(770, 682))
    for i in range(4):
        c.shape(oval(876, 724 - i * 6, 30, 8, 12), WHITE, 2.2)
    for p, a in ((0, 'far'), (0, 'near'), (2, 'far'), (3, 'far')):
        cooks[p]._arm(a)
    frame(x, y, m, 2.56, 12)
    a = Person(c, 1212, 910, 340, view='profile', face='left', who=31, sex='f', hair='puff', skin=2, top='blouse', top_col=MAROON, bottom_col=NAVY, mood='pleased', look=(1010, 560),
               near=at(1174, 706, 'open', angle=178), far=at(1178, 710, 'open', angle=178))
    a.far()
    a.body()
    plate(1162, 702, 27)
    a.near()

c.path([rect(640, -5, 24, 1010)], PAPER)
c.ribbon([(640, -5), (640, 500), (640, 1005)], 3, LINE, .95)
c.ribbon([(664, -5), (664, 500), (664, 1005)], 3, LINE, .95)
c.save(HERE / 'out' / 'part1.svg')
