"""Part 4: a watchmaker holds one small wheel in tweezers over an open clock, a magnifier at one eye."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'From outside the clock looks finished. Whether it keeps time depends on one small wheel and how it meets its neighbours.'

c = Canvas('One small wheel',
           'A watchmaker sits at a bench with a magnifier strapped over one eye. Tweezers hold a small orange wheel above an open clock full of larger wheels. '
           'The dial, with marks and no figures, leans beside it.')
H = 1700

# the workshop wall
room(c, 1010, skirting=False)
clock(c, 170, 190, 1000, 10, 10, r=.15)
clock(c, 1120, 160, 1000, 10, 9, r=.115, col=CREAM)
clock(c, 1345, 215, 1000, 10, 11, r=.17)
c.shape(rect(20, 380, 330, 18), mix(WOOD, PAPER, .3), 2.4, ink=LINE)
for x, w, h, col in ((50, 60, 92, SAND), (128, 74, 64, PALE), (222, 50, 104, STONE), (286, 46, 74, SAND)):
    c.shape(rect(x, 380 - h, w, h), mix(col, PAPER, .3), 2, ink=LINE)
    c.fill(rect(x + 8, 380 - h * .62, w - 16, h * .26), mix(col, WHITE, .75))

man = Person(c, 590, 1770, H, view='tq', face='right', who=12, age='old', hair='balding', beard='goatee', skin=3, build='medium', lean=10, mood='concentrating', nod=16, turn=0,
             top='shirt', top_col=CREAM, vest=NAVY, sleeve='long', look=(1130, 650), near=at(800, 800, 'flat', angle=20), far=at(1010, 575, 'pinch', angle=28))
man.draw()

# the magnifier on a strap round the head
h = man.head
band = [(p, -44 - 6 * math.cos(math.radians(p))) for p in range(-170, 171, 10)]
h.line([q for q in band if h.L.seen(q[1], q[0])], 13, DARK, .95, 3)


def ring(z, r):
    return [h.pt(-33 + r * math.cos(i * math.tau / 20), 12 + r * math.sin(i * math.tau / 20), z) for i in range(20)]


a, b = ring(66, 21), ring(118, 26)
top = h.pt(-40, -46, 78)
c.ribbon([top, lerp(top, h.pt(-36, -8, 84), .5), h.pt(-36, -8, 84)], 9, DARK, .95)
pts = a + b
hull = sorted(set((round(x, 2), round(y, 2)) for x, y in pts))


def half(P):
    o = []
    for p in P:
        while len(o) > 1 and (o[-1][0] - o[-2][0]) * (p[1] - o[-2][1]) - (o[-1][1] - o[-2][1]) * (p[0] - o[-2][0]) <= 0:
            o.pop()
        o.append(p)
    return o[:-1]


hull = half(hull) + half(hull[::-1])
c.path([hull], DARK)
c.ribbon(hull + [hull[0]], 4, INK, loop=True)
c.path([b], mix(GREY, WHITE, .25))
c.ribbon(b + [b[0]], 5, INK, loop=True)
c.path([[lerp(p, h.pt(-33, 12, 118), .22) for p in b]], mix(PALE, WHITE, .3))

# the bench
wood = mix(WOOD, WHITE, .1)
c.shape(sharp([(-20, 660), (1520, 660), (1560, 960), (-60, 960)]), wood, 4.5)
c.shape(rect(-20, 960, 1540, 60), dark(WOOD, .1), 4.5)
for q in ([(60, 700), (300, 706), (520, 700)], [(1220, 930), (1360, 926), (1490, 932)], [(30, 920), (160, 926), (300, 921)]):
    c.ink(q, 2.2, col=dark(WOOD, .2))


def wheel(x, y, r, teeth, col, f=1.0, spokes=5, w=3.4, rot=0.0, hole=.13):
    """A toothed wheel; f flattens it when it lies down."""
    P = lambda a, d: (x + d * math.cos(a), y + d * f * math.sin(a))
    q = []
    for i in range(teeth):
        a0 = rot + i * math.tau / teeth
        for t, d in ((0, .9), (.22, 1), (.5, 1), (.72, .9)):
            q.append(P(a0 + t * math.tau / teeth, r * d))
    c.path([q], col)
    c.ribbon(q + [q[0]], w, INK, loop=True)
    for i in range(spokes):                                         # the gaps between the spokes
        a0 = rot + i * math.tau / spokes
        g = [P(a0 + (.14 + .72 * k / 6) * math.tau / spokes, r * .72) for k in range(7)] + [P(a0 + (.72 - .44 * k / 4) * math.tau / spokes, r * .3) for k in range(5)]
        c.path([g], GAP)
        c.ribbon(g + [g[0]], w * .55, INK, loop=True)
    c.shape([P(i * math.tau / 10, r * hole) for i in range(10)], mix(col, WHITE, .5), w * .6)


# the open clock, lying on its back
ox, oy, rx, f = 1075, 806, 285, .46
c.path([oval(ox + 6, oy + 34, rx * 1.05, rx * f * 1.05, 24)], dark(WOOD, .22))
c.shape(oval(ox, oy + 26, rx, rx * f, 24), dark(NAVY, .25), 4.5)
c.shape(oval(ox, oy, rx, rx * f, 24), NAVY, 4.5)
c.shape(oval(ox, oy, rx * .89, rx * f * .89, 24), CREAM, 4)
GAP = mix(CREAM, SHADOW, .5)
wheel(958, 806, 116, 30, TAN, f, 5, 3.2, .1)
wheel(1160, 850, 98, 26, mix(TAN, WHITE, .25), f, 4, 3.2, .4)
wheel(1202, 758, 84, 24, SAND, f, 5, 3, .2)
wheel(1034, 726, 62, 18, STONE, f, 4, 2.8, .3)
for x, y in ((850, 770), (1290, 806), (1075, 905)):
    c.shape(oval(x, y, 13, 7, 10), STEEL, 2.4)
    c.ribbon([(x - 8, y + 1), (x, y), (x + 8, y - 1)], 2, INK)
c.shape([(1094, 766, 1), (1096, 742, 1), (1106, 742, 1), (1108, 766, 1)], STEEL, 2.6)     # the bare pin that waits for the wheel
c.fill(oval(1101, 768, 26, 10), mix(CREAM, SHADOW, .8))
c.shape([(1095, 768, 1), (1096, 738, 1), (1106, 738, 1), (1107, 768, 1)], STEEL, 2.6)

# its dial, leaning on a small box: marks only
c.shape(sharp([(92, 800), (300, 800), (300, 640), (92, 640)]), mix(MAROON, PAPER, .3), 3.6)
c.fill(oval(262, 852, 130, 16), dark(WOOD, .2))
c.shape(oval(250, 730, 132, 126, 24), WHITE, 4.5)
c.ink(oval(250, 730, 116, 110, 24), 2, closed=True)
for i in range(12):
    s, d = math.sin(i * math.tau / 12), math.cos(i * math.tau / 12)
    k = .74 if i % 3 == 0 else .8
    c.ribbon([(250 + 116 * k * s, 730 - 110 * k * d), (250 + 116 * .85 * s, 730 - 110 * .85 * d), (250 + 116 * .92 * s, 730 - 110 * .92 * d)], 8 if i % 3 == 0 else 4.5, INK, .95)
c.shape(oval(250, 730, 9, 9), GREY, 2.6)
for q in ([(392, 890), (452, 872), (520, 852)], [(404, 916), (450, 906), (498, 894)]):  # its two hands, laid aside
    c.ribbon(q, 9, INK, .5)
for x, y in ((1412, 740), (1440, 768), (1470, 742)):
    c.shape(oval(x, y, 11, 6, 10), STEEL, 2.2)
c.ribbon([(560, 938), (660, 926), (730, 918)], 8, INK, .95)                          # a small screwdriver
c.ribbon([(680, 924), (730, 918), (780, 912)], 20, INK, .95)
c.ribbon([(683, 924), (730, 918), (777, 912)], 14, MAROON, .95)

# hands, tweezers and the small wheel
man._arm('near')
GAP = mix(DUST, PAPER, .7)
wx, wy = 1150, 648
for s in (-1, 1):
    q = curve([(970, 550), (1046, 590 + s * 12), (1100, 622 + s * 7), (wx - 40, wy - 8 + s * 3)])
    if s == -1:
        c.ribbon(q, 10, INK, .7)
        c.ribbon(q, 5, STEEL, .7)
wheel(wx, wy, 52, 14, ORANGE, 1, 4, 4, .2, .16)
c.ribbon(q, 10, INK, .7)
c.ribbon(q, 5, STEEL, .7)
man._arm('far')
c.save(HERE / 'out' / 'part4.svg')
