"""Part 9: a traveller on a hill looks at three different ways on."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'Stones to cross one at a time, a bridge to the place that was meant, and a track that ends in mist.'

c = Canvas('Three ways on',
           'A traveller with a bag and a stick stands on rising ground beside a path that divides in three. One way crosses a river on stepping stones, the first of them orange. '
           'One crosses a wooden bridge to a village. The third climbs into mist.')
GRASS, PATH, WATER = mix(OLIVE, PAPER, .5), mix(EARTH, PAPER, .3), mix(STEEL, PALE, .55)
MIST = mix(STONE, WHITE, .62)


def road_to(pts, w0, w1, col=PATH):
    """A path that narrows with distance."""
    q = curve(pts)
    n = len(q)
    A, B = [], []
    for i, (x, y) in enumerate(q):
        a, b = q[max(0, i - 1)], q[min(n - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy) or 1
        k = (w0 + (w1 - w0) * i / (n - 1)) / 2
        # paths lie flat: they look wider across the page than up it
        A.append((x - dy / L * k * 1.25, y + dx / L * k * .55))
        B.append((x + dy / L * k * 1.25, y - dx / L * k * .55))
    c.path([A + B[::-1]], col)
    c.ribbon(A, 2.4, mix(LINE, BROWN, .2))
    c.ribbon(B, 2.4, mix(LINE, BROWN, .2))


# far land
hills(c, 330, 150, 4)
c.path([curve([(-10, 330), (240, 286), (520, 318), (800, 288), (1060, 318), (1510, 300)]) + [(1510, 620), (-10, 620)]], mix(OLIVE, PAPER, .68))
for x, y, h in ((60, 372, 70), (190, 352, 56), (560, 350, 52), (1010, 366, 60)):
    mango(c, x, y, h)
for x, y, h in ((770, 384, 84), (880, 372, 76), (950, 402, 88), (700, 372, 66)):
    house(c, x, y, h, W=5)
road_to([(985, 520), (960, 470), (900, 430), (870, 404)], 46, 20)
road_to([(706, 545), (690, 500), (600, 462), (480, 440), (330, 424)], 40, 12)
matoke(c, 560, 500, 90)
matoke(c, 1090, 432, 76)

# the river comes out of the hills on the right and widens to the left
far_bank = curve([(-10, 556), (260, 566), (500, 556), (720, 548), (960, 522), (1090, 488), (1150, 444), (1172, 404), (1168, 376)])
near_bank = curve([(1196, 376), (1216, 410), (1216, 470), (1180, 560), (1110, 680), (960, 752), (720, 800), (380, 830), (-10, 846)])
c.path([far_bank + near_bank], WATER)
c.ribbon(far_bank, 4, INK, .6)
for x, y, w in ((90, 640, 120), (250, 720, 150), (470, 620, 100), (520, 740, 90), (860, 600, 70), (850, 700, 80), (1120, 540, 50), (40, 770, 90)):
    c.ribbon(curve([(x, y), (x + w * .3, y - 5), (x + w * .65, y + 3), (x + w, y - 2)]), 3.4, mix(WATER, WHITE, .65))

# the near ground, with the hill on the right
c.path([near_bank + [(-10, 1010), (1510, 1010), (1510, 330), (1330, 350)]], GRASS)
c.ribbon(near_bank, 4.5, INK, .6)

# the three ways
road_to([(800, 1060), (800, 980), (786, 910), (752, 856), (706, 806)], 200, 84)
road_to([(800, 930), (880, 880), (990, 830), (1030, 760)], 130, 100)
road_to([(780, 960), (960, 900), (1160, 850), (1300, 760), (1330, 660), (1280, 570), (1330, 480), (1400, 420)], 150, 22)
c.path([curve([(712, 1010), (730, 950), (756, 905), (810, 884), (880, 890), (930, 916), (900, 960), (880, 1010)], ID, True)], PATH)

# stepping stones, the first in orange
ST = [(712, 768, 62), (690, 712, 50), (716, 664, 41), (694, 622, 34), (712, 588, 28), (702, 562, 22)]
for i, (x, y, r) in list(enumerate(ST))[::-1]:
    col = ORANGE if i == 0 else mix(STONE, GREY, .15)
    c.path([oval(x + r * .1, y + r * .34, r * 1.16, r * .42)], mix(WATER, NAVY, .35))
    c.shape(oval(x, y + r * .16, r, r * .38), dark(col, .3), 1.4 + r * .05)
    c.shape(oval(x, y, r, r * .36), col, 1.4 + r * .05)

# the bridge: planks between two handrails
N0, N1, F0, F1 = (968, 768), (1096, 748), (948, 520), (1012, 512)
c.path([sharp([(N0[0] - 14, N0[1] + 6), N1, (F1[0], F1[1] + 14), (F0[0] - 10, F0[1] + 14)])], mix(WATER, NAVY, .3))
c.shape(sharp([N0, N1, F1, F0]), WOOD, 4)
u = 0
for i in range(1, 15):
    t = 1 - (1 - i / 15) ** 1.6
    a, b = lerp(N0, F0, t), lerp(N1, F1, t)
    c.ribbon([a, lerp(a, b, .5), b], 3 - 1.6 * t, dark(WOOD, .4), .9)
for A, B in ((N0, F0), (N1, F1)):
    tops = []
    for i in range(6):
        t = 1 - (1 - i / 5) ** 1.5
        p, h = lerp(A, B, t), 92 - 50 * t
        tops.append((p[0], p[1] - h))
        c.ribbon([p, (p[0], p[1] - h / 2), (p[0], p[1] - h)], 11 - 6 * t, INK, .95)
        c.ribbon([p, (p[0], p[1] - h / 2), (p[0], p[1] - h)], 6.5 - 4 * t, BROWN, .95)
    c.ribbon(tops, 10, INK, .6)
    c.ribbon(tops, 5, BROWN, .6)

# mist over the third way: a pale bank, faint trees inside it, thin drifting layers that taper at both ends
c.fill(curve([(1040, 420), (1085, 330), (1170, 262), (1290, 222), (1420, 200), (1560, 192), (1560, 470), (1430, 492), (1290, 506), (1150, 488)], loop=True), mix(MIST, GRASS, .18))
for x, y, r in ((1210, 330, 40), (1330, 296, 54), (1450, 318, 46)):
    c.fill(curve([(x - r, y), (x - r * .6, y - r * .8), (x, y - r * 1.05), (x + r * .7, y - r * .7), (x + r, y), (x + r * .5, y + r * .5), (x - r * .5, y + r * .5)], loop=True), mix(MIST, OLIVE, .2))
    c.fill([(x - 5, y + r * .4), (x + 5, y + r * .4), (x + 7, y + r * 1.7), (x - 7, y + r * 1.7)], mix(MIST, OLIVE, .2))
for x, y, w, h, t in ((1150, 262, 420, 26, .35), (1060, 336, 470, 34, .5), (1190, 384, 400, 40, .7), (1010, 420, 480, 44, .6), (1140, 470, 420, 42, .8)):
    c.fill(curve([(x, y), (x + w * .25, y - h * .4), (x + w * .6, y - h * .5), (x + w, y - h * .05), (x + w * .7, y + h * .45), (x + w * .3, y + h * .5)], loop=True), mix(MIST, WHITE, t))
grass(c, 960, 1480, 960, 9, 16, 4)
grass(c, 1360, 1490, 720, 4, 13, 7)
grass(c, 30, 330, 900, 6, 15, 2)

# the traveller, with a bag on the back and a stick
H = 700
c.path([oval(388, 966, 130, 18)], dark(GRASS, .2))
tr = Person(c, 380, 965, H, view='back_tq', face='right', who=21, skin=3, hair='cropped', top='shirt', top_col=CREAM, bottom_col=NAVY, look=(760, 640),
            near=at(504, 632, 'grip', angle=-15))
tr.far()
tr.body()
c.ribbon([(494, 462), (505, 700), (518, 972)], 15, INK, .9)
c.ribbon([(494, 466), (505, 700), (518, 968)], 8, BROWN, .9)
tr.near()
x, y = tr.x - 14, tr.y - H * .66
c.shape(rrect(x - 82, y - 92, 150, 196, 34), MAROON, 5)
c.shape(rrect(x - 76, y + 14, 138, 84, 22), dark(MAROON, .14), 3.6)
c.shape(rrect(x - 86, y - 98, 158, 62, 24), dark(MAROON, .2), 4)
c.shape(rrect(x - 96, y - 136, 178, 42, 20), SAND, 4.4)
for e in (-48, 34):
    c.ribbon([(x + e, y - 134), (x + e + 1, y - 90), (x + e, y - 20)], 8, DARK, .9)
c.save(HERE / 'out' / 'part9.svg')
