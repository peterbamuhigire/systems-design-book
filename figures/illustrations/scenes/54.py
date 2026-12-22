"""54: a burst pipe floods a city road while three residents photograph it."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'Three residents report the same burst pipe. The board must notice that many people are suddenly writing about one thing.'

c = Canvas('One burst pipe, three reports',
           'Water shoots up from a broken pipe in a hole in a city road and spreads over the surface. Three residents at different places round it each photograph it with a phone.')
WATER = '#A9C9E4'


def block(x, y, w, n, col):
    """Plain town building with n floors; shops below, windows above."""
    k = mix(col, PAPER, .4)
    f = 74
    c.shape(rect(x, y - f * n, w, f * n), k, 1.8, ink=LINE)
    c.shape(rect(x - 6, y - f * n - 12, w + 12, 14), mix(STONE, PAPER, .2), 1.8, ink=LINE)
    m = max(2, int(w / 62))
    for j in range(1, n):
        for i in range(m):
            c.shape(rect(x + (i + .22) * w / m, y - f * j - 52, w / m * .56, 36), mix(STEEL, PAPER, .45), 1.5, ink=LINE)
    for i in range(m // 2):
        a = x + (i + .14) * w / (m // 2)
        c.shape(rect(a, y - 54, w / (m // 2) * .72, 54), mix(GREY, PAPER, .45), 1.6, ink=LINE)
        c.shape([(a - 8, y - 54, 1), (a + w / (m // 2) * .72 + 8, y - 54, 1), (a + w / (m // 2) * .72 + 14, y - 42, 1), (a - 14, y - 42, 1)], mix(NAVY, PAPER, .6), 1.5, ink=LINE)


hills(c, 330, 120, 8)
for a in ((-30, 330, 300, 3, SAND), (285, 330, 190, 4, PALE), (490, 330, 330, 2, CREAM), (835, 330, 220, 4, DUST), (1070, 330, 200, 3, CREAM), (1285, 330, 260, 2, SAND)):
    block(*a)
ground(c, 330, mix(STONE, PAPER, .45))
mango(c, 610, 372, 34)
road(c, 400, 880, dash=False)
for x in range(20, 1500, 210):
    c.fill(rect(x, 628, 110, 11), WHITE)

# water over the road
c.shape([(-20, 600), (200, 560), (420, 590), (640, 545), (900, 560), (1120, 535), (1330, 570), (1530, 556), (1530, 790), (1300, 806), (1080, 850), (820, 826), (600, 858), (330, 812), (150, 826), (-20, 780)],
        mix(WATER, PAPER, .25), 2.6, ink=mix(NAVY, WATER, .5))
for x, y, r in ((750, 700, 330), (750, 700, 440), (750, 700, 560)):
    for a0 in (15, 110, 200, 290):
        c.ribbon([(x + r * math.cos(math.radians(a)), y + r * .24 * math.sin(math.radians(a))) for a in range(a0, a0 + 52, 6)], 3, mix(NAVY, WATER, .55), .3)

# the hole, the pipe and the jet
c.shape([(520, 690), (560, 640), (680, 622), (840, 628), (960, 650), (990, 704), (930, 762), (780, 782), (620, 772), (545, 742)], mix(BROWN, EARTH, .35), 4)
c.shape([(556, 700), (600, 660), (700, 644), (830, 648), (930, 668), (954, 706), (900, 742), (770, 758), (640, 750), (575, 730)], dark(BROWN, .25), 2.4)
for x0, x1 in ((556, 722), (790, 952)):
    c.shape(rect(x0, 676, x1 - x0, 50), ORANGE, 4)
    c.fill(rect(x0 + 4, 682, x1 - x0 - 8, 9), mix(ORANGE, WHITE, .4))
for x in (608, 886):
    c.shape(rect(x, 668, 24, 66), dark(ORANGE, .12), 4)
c.shape([(716, 676, 1), (742, 690, 1), (728, 702, 1), (744, 714, 1), (716, 726, 1)], ORANGE, 3)
c.shape([(796, 676, 1), (772, 688, 1), (784, 700, 1), (770, 716, 1), (796, 726, 1)], ORANGE, 3)
edge = mix(NAVY, WATER, .35)
c.shape([(736, 706, 1), (722, 560), (690, 430), (652, 330), (626, 284), (590, 262, 1), (618, 242), (640, 250, 1), (596, 170, 1), (640, 214), (672, 226, 1), (650, 112, 1), (708, 186), (728, 196, 1), (752, 60, 1), (776, 176),
         (796, 190, 1), (862, 84, 1), (846, 190), (842, 226, 1), (930, 168, 1), (880, 240), (864, 268, 1), (962, 262, 1), (880, 316), (826, 400), (796, 540), (780, 706, 1)], mix(WATER, WHITE, .3), 3.6, ink=edge)
for p in ([(746, 690), (738, 520), (704, 380), (650, 280)], [(768, 690), (774, 520), (800, 380), (856, 270)], [(756, 640), (752, 420), (744, 220)], [(722, 400), (690, 300), (664, 240)], [(786, 380), (800, 290), (836, 180)]):
    c.ink(p, 3, col=edge)
r = random.Random(4)
for i in range(44):  # drops thrown out to both sides
    d = r.choice((-1, 1)) * r.uniform(90, 300)
    x, y, k = 758 + d, 170 + abs(d) * 1.1 + r.uniform(-90, 210), r.uniform(.6, 1.25)
    if y > 610 or x < 575 and y < 440:
        continue
    c.shape([(x, y - 13 * k), (x + 7 * k, y + 3 * k), (x, y + 10 * k), (x - 7 * k, y + 3 * k)], WATER, 2, ink=edge)
for x, y in ((470, 650), (1040, 660), (520, 610), (1000, 612)):  # splashes
    for a in (-130, -90, -50):
        c.ink([(x + 8 * math.cos(math.radians(a)), y + 8 * math.sin(math.radians(a))), (x + 30 * math.cos(math.radians(a)), y + 26 * math.sin(math.radians(a)))], 3, col=edge)

# three residents
person(c, 432, 500, 330, view='tq', face='right', who=17, sex='f', hair='braids', skin=1, mood='surprised', top='blouse', top_col=CREAM, bottom_col=NAVY, look=(760, 360),
       far=at(516, 268, 'phone_back', col=DARK, angle=-90), near=at(408, 364, 'relax'))
c.path([oval(225, 962, 120, 17)], mix(SHADOW, EARTH, .4))
person(c, 220, 958, 640, view='profile', who=10, age='old', hair='balding', beard='goatee', glasses=True, skin=3, mood='worried', top='shirt', top_col=PALE, bottom_col=BROWN, look=(740, 520),
       near=at(400, 540, 'phone', col=DARK, angle=-78), far=at(222, 685))
c.path([oval(1250, 982, 130, 18)], mix(SHADOW, EARTH, .4))
person(c, 1245, 978, 660, view='back_tq', face='left', who=20, skin=2, top='tshirt', top_col=OLIVE, bottom_col=GREY, look=(780, 500),
       far=at(1100, 500, 'phone_front', col=NAVY, angle=-90), near=at(1300, 690, 'relax'))
c.save(HERE / 'out' / '54.svg')
