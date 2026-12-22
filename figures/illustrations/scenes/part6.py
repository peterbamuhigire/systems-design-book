"""Part 6: five people on an evening street, each busy with a phone for a different thing."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import kit  # noqa: E402
from kit import *  # noqa: E402,F403

CAPTION = 'A ride, a meal, a film, a payment, a call. Each takes one tap here, and each hides a different hard problem.'

c = Canvas('Five phones on one street',
           'An evening street with lit shops. Five people each use an orange phone: one pays at a kiosk, one talks while walking, one sits and watches a film, '
           'one waves to a motorcycle taxi coming along the road, and one buys food at a stall.')
fine = kit._thin
kit._thin = lambda q, tol: fine(q, max(tol, .32))
SKY, LIT = mix(NAVY, PALE, .52), '#F3E3BC'
FAR = mix(NAVY, STONE, .5)

# ------------------------------------------------------------------ dusk: sky, hills and the far row of shops with lamps on
c.path([rect(-5, -5, 1510, 1010)], SKY)
c.path([rect(-5, 170, 1510, 300)], mix(SKY, SAND, .3))
c.path([curve([(-10, 300), (200, 232), (420, 270), (640, 214), (900, 262), (1150, 206), (1510, 280)]) + [(1510, 480), (-10, 480)]], mix(SKY, NAVY, .3))
GY = 470
for x0, x1, top, doors in ((330, 520, 262, 2), (520, 690, 236, 1), (690, 905, 270, 2), (905, 1090, 244, 1), (1090, 1300, 268, 2)):
    c.shape(rect(x0, top, x1 - x0, GY - top), FAR, 2, ink=DARK)
    c.shape(sharp([(x0 - 6, top + 40), (x1 + 6, top + 40), (x1 + 14, top + 66), (x0 - 14, top + 66)]), mix(FAR, NAVY, .45), 2, ink=DARK)
    n = 2 if doors == 2 else 1
    w = (x1 - x0) / n
    for i in range(n):
        a = x0 + i * w + w * .16
        c.shape(rect(a, top + 78, w * .68, GY - top - 78), LIT, 2, ink=DARK)
        for y in (.34, .62):
            c.ribbon([(a, top + 78 + (GY - top - 78) * y), (a + w * .34, top + 78 + (GY - top - 78) * y), (a + w * .68, top + 78 + (GY - top - 78) * y)], 2.4, mix(LIT, BROWN, .5))
        for k in range(5):
            c.fill(rect(a + 8 + k * (w * .68 - 14) / 5, top + 78 + (GY - top - 78) * .34 - 15, 9, 14), mix((MAROON, OLIVE, STEEL, BROWN)[(k + i) % 4], LIT, .3))
c.path([rect(-5, GY, 1510, 540)], mix(EARTH, NAVY, .3))
TAR = mix(GREY, NAVY, .3)
c.path([rect(-5, 494, 1510, 150)], TAR)
for y in (494, 644):
    c.ribbon([(-5, y), (700, y + 1), (1505, y)], 5, mix(STONE, SKY, .4))
for x in range(20, 1500, 130):
    c.fill(rect(x, 558, 62, 6), mix(STONE, SKY, .3))
NEAR = mix(EARTH, SAND, .4)
c.path([rect(-5, 647, 1510, 360)], NEAR)

# a street lamp on the far kerb, behind the traffic
c.ribbon([(1130, 492), (1130, 320), (1130, 130)], 8, DARK, .95)
c.ribbon(curve([(1130, 132), (1130, 108), (1100, 101), (1072, 104)]), 7, DARK, .9)
c.shape(sharp([(1050, 105), (1092, 102), (1089, 115), (1053, 118)]), LIT, 2.4)

# far lane goes right, near lane goes left
vehicle(c, 640, 540, 190, 'minibus', 90, WHITE, driver=dict(who=22), riders=3, shadow=dark(TAR, .45))
boda(c, 1030, 634, 320, 'left', NAVY, rider=dict(who=9, top='jacket', top_col=OLIVE, inner=CREAM, skin=3, bottom_col=DARK), shadow=dark(TAR, .45))


def handset(show=None, land=False, back=False):
    """An orange phone for a gripping hand to hold; its rim is wide so the colour carries."""
    def draw(c, T, w, col):
        W, H = (62, 36) if land else (31, 58)
        x, y = (30, -8) if land else (0, -26)
        c.shape(rrect(x - W, y - H, 2 * W, 2 * H, 9), ORANGE, w * 1.1, T)
        if back:
            c.fill(oval(x - 14, y - H + 16, 6, 6, 8), dark(ORANGE, .45), T)
            return
        c.shape(rect(x - W + 10, y - H + 11, 2 * W - 20, 2 * H - 22), PAPER, w * .5, T)
        if show == 'film':
            c.fill(sharp([(x - 9, y - 14), (x + 15, y), (x - 9, y + 14)]), NAVY, T)
        elif show == 'map':
            c.ink([(x - 12, y + 34), (x - 8, y + 4), (x + 8, y - 6), (x + 10, y - 34)], w * 1.5, T, NAVY)
        elif show == 'pay':
            c.ink([(x - 12, y), (x - 4, y + 10), (x + 13, y - 14)], w * 1.6, T, NAVY)
        elif show == 'food':
            c.fill(oval(x, y - 14, 13, 13, 10), TAN, T)
            c.ink([(x - 13, y + 16), (x + 13, y + 16)], w * 1.2, T, NAVY)
    return draw


# ------------------------------------------------------------------ 1. paying at the kiosk, left
c.path([sharp([(-5, 170), (268, 170), (268, 900), (-5, 900)])], dark(OLIVE, .12))
c.shape(rect(-20, 262, 254, 330), LIT, 4.5)
for y in (356, 452):
    c.shape(rect(-20, y, 254, 9), WOOD, 2.4)
for k, (col, w, h) in enumerate(((MAROON, 26, 46), (PALE, 34, 38), (OLIVE, 24, 52), (SAND, 36, 42), (STEEL, 28, 48), (WHITE, 30, 40))):
    c.shape(rect(2 + k * 38, 356 - h, w, h), col, 2.2)
keeper = Person(c, 96, 980, 620, view='tq', face='right', who=31, sex='f', hat='wrap', hat_col=NAVY, skin=2, top='blouse', top_col=CREAM, bottom_col=NAVY, mood='pleased', look=(300, 450),
                near=at(60, 592, 'flat', angle=20), far=at(196, 588, 'flat', angle=20))
with c.clip(rect(-20, 262, 254, 340)):
    keeper.draw()
c.shape(rect(-20, 594, 276, 24), WOOD, 4.5)
c.shape(rect(-20, 618, 262, 290), dark(OLIVE, .12), 4.5)
for x in (70, 160):
    c.ribbon([(x, 630), (x, 760), (x, 896)], 2.4, dark(OLIVE, .4))
sugar(c, 176, 594, 620)
c.shape(sharp([(-20, 150), (262, 150), (312, 232), (-20, 232)]), NAVY, 4.5)
for x in (40, 150):
    c.path([sharp([(x, 153), (x + 52, 153), (x + 64, 229), (x + 8, 229)])], CREAM)
payer = Person(c, 356, 938, 545, view='profile', face='left', who=2, skin=3, top='shirt', top_col=PALE, bottom_col=DARK, look=(262, 520), mood='concentrating',
               near=at(276, 556, 'grip', handset('pay'), angle=200, item_angle=-14, item_scale=1.2), far=at(346, 700, 'relax'))
payer.draw()

# ------------------------------------------------------------------ 2. talking while walking
talker = Person(c, 492, 850, 455, view='profile', face='right', pose='walk', who=17, sex='f', hair='braids', skin=1, top='dress', top_col=MAROON, mood='speaking', look=(760, 440))
ex, ey = talker.head.pt(80, 14, -10)
talker.near_t = at(ex - 16, ey + 24, 'grip', handset(back=True), angle=-60, item_angle=14)
talker.draw()

# ------------------------------------------------------------------ 4. calling a ride at the kerb
caller = Person(c, 812, 880, 520, view='back_tq', face='right', who=11, skin=4, hair='afro', top='tshirt', top_col=CREAM, bottom_col=NAVY, look=(1010, 420),
                near=at(742, 592, 'grip', handset('map'), angle=200, item_angle=-10, item_scale=1.2), far=at(908, 366, 'raise', angle=-80, flip=True))
caller.draw()

# ------------------------------------------------------------------ 3. watching a film, seated in front
chair(c, 698, 985, 560, yaw=20, kind='stool')
watcher = Person(c, 698, 985, 560, view='tq', face='left', pose='sit', who=26, age='young', skin=2, hat='kufi', hat_col=OLIVE, top='sweater', top_col=STEEL, bottom_col=BROWN, mood='laughing', look=(600, 770),
                 near=at(648, 776, 'grip', angle=185), far=at(572, 778, 'grip', handset('film', True), angle=10, item_scale=1.15))
watcher.draw()

# ------------------------------------------------------------------ 5. buying food at the stall, right
c.shape(rect(1452, 300, 14, 610), BROWN, 3.4)
cook = Person(c, 1400, 930, 520, view='tq', face='left', who=40, age='old', skin=3, hat='cap', hat_col=WHITE, top='shirt', top_col=SAND, apron=WHITE, bottom_col=GREY, mood='pleased', look=(1240, 500),
              near=at(1440, 652, 'flat', angle=150), far=at(1306, 616, 'open', angle=175))
cook.draw()
c.shape(rect(1282, 664, 240, 20), WOOD, 4.5)
c.shape(rect(1290, 684, 232, 226), MAROON, 4.5)
c.shape(rect(1276, 300, 14, 610), BROWN, 3.4)
c.shape(oval(1410, 658, 62, 13), DARK, 3.4)
c.shape(oval(1410, 652, 48, 9), TAN, 2.6)
c.shape([(1284, 612, 1), (1334, 606, 1), (1328, 584), (1306, 580), (1288, 590)], CREAM, 3)
c.shape(sharp([(1262, 210), (1520, 210), (1520, 306), (1236, 306)]), OLIVE, 4.5)
for x in (1312, 1420):
    c.path([sharp([(x, 213), (x + 50, 213), (x + 46, 303), (x - 8, 303)])], CREAM)
c.shape(oval(1380, 336, 13, 17), LIT, 3)
c.ribbon([(1380, 306), (1380, 312), (1380, 320)], 4, DARK, .9)
buyer = Person(c, 1176, 950, 535, view='profile', face='right', who=8, sex='f', hat='hijab', hat_col=PALE, skin=2, top='blouse', top_col=NAVY, bottom='skirt', bottom_col=STONE, look=(1330, 560), mood='pleased',
               near=at(1222, 672, 'grip', handset('food'), angle=-20, item_angle=12, item_scale=1.2), far=at(1290, 604, 'open', angle=-5))
buyer.draw()
kit._thin = fine
c.save(HERE / 'out' / 'part6.svg')
