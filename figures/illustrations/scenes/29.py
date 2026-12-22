"""29: at three in the morning a member dials from a keypad phone; far off, one office window lights up."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import math  # noqa: E402
from kit import *  # noqa: E402,F403

CAPTION = 'At night nobody keeps the office lit. The first caller waits while someone wakes and finds the light: the price of an empty office.'

c = Canvas('One window lights up',
           'At night a man sits at a table by a lamp and holds a keypad phone. Through his open window, across the dark town, an office block stands with every window dark except one, which has just lit up.')
NIGHT = mix(NAVY, PAPER, .12)
WALL = mix(NAVY, PAPER, .62)
c.fill(rect(-5, -5, 1510, 1010), WALL)
c.fill(rect(-5, 800, 1510, 210), mix(BROWN, WALL, .45))
c.ribbon([(-5, 800), (750, 800), (1505, 800)], 2, GREY)
for r, t in ((400, .8), (290, .62), (185, .4)):  # lamplight on the wall
    c.fill(oval(560, 420, r), mix('#F7E7B8', WALL, t))

# the window and the night outside
c.shape(rect(850, 70, 580, 560), mix(WOOD, DARK, .15), 4)
W = rect(880, 100, 520, 500)
c.fill(W, NIGHT)
with c.clip([(880, 100), (1400, 100), (1400, 600), (880, 600)]):
    for x, y in ((915, 140), (980, 210), (1050, 130), (1330, 125), (1375, 230), (930, 290), (1365, 330)):
        c.fill(oval(x, y, 3.4, 3.4, 6), PAPER)
    c.fill([(870, 480), (960, 440), (1080, 455), (1240, 430), (1410, 465), (1410, 610, 1), (870, 610, 1)], mix(NIGHT, INK, .25))
    c.shape(sharp([(1080, 180), (1320, 180), (1320, 610), (1080, 610)]), mix(NAVY, PAPER, .34), 3)
    c.shape(rect(1066, 164, 268, 20), mix(NAVY, PAPER, .42), 3)
    for i in range(4):
        for j in range(3):
            if (i, j) != (1, 1):
                c.shape(rect(1104 + j * 72, 206 + i * 82, 48, 54), mix(NIGHT, INK, .3), 2.4)
    for d in range(0, 360, 45):  # the light has only just come on
        u, v = math.cos(math.radians(d + 22.5)), math.sin(math.radians(d + 22.5))
        c.ribbon([(1200 + u * 56, 315 + v * 60), (1200 + u * 84, 315 + v * 90)], 8, '#F7E7B8')
    c.shape(rect(1158, 269, 84, 92), '#F7E7B8', 3)
    c.shape(rect(1171, 282, 58, 66), ORANGE, 3)
    for x, y, w, h in ((890, 500, 130, 110), (1000, 520, 100, 90), (1310, 505, 110, 110)):
        c.shape(rect(x, y, w, h), mix(NAVY, PAPER, .22), 2.6)
        c.shape(sharp([(x - 10, y), (x + 14, y - 30), (x + w - 14, y - 30), (x + w + 10, y)]), mix(NAVY, PAPER, .3), 2.6)
        c.fill(rect(x + 20, y + 24, 26, 30), mix(NIGHT, INK, .3))
c.shape(rect(836, 600, 608, 26), WOOD, 4)
for x, d in ((850, -1), (1430, 1)):  # shutters folded back
    c.shape(sharp([(x, 70), (x + d * 62, 48), (x + d * 62, 652), (x, 630)]), mix(WOOD, DARK, .1), 3.4)
    for i in range(1, 9):
        c.ink([(x + d * 8, 76 + i * 60), (x + d * 54, 72 + i * 61)], 2, col=dark(WOOD, .4))

H = 1080
m = Person(c, 300, 1010, H, view='profile', face='right', pose='sit', who=18, sex='m', skin=2, beard='goatee', top='sweater', top_col=OLIVE, bottom_col=GREY, mood='tired', look=(560, 480),
           near=at(560, 520, 'keypad', col=STONE, angle=-48, item_scale=1.25), far=at(628, 556, 'flat', angle=6))
chair(c, 300, 1010, H, yaw=90, kind='wood')
m.far()
m.body()
T = table(c, 800, 1010, H, W=1.35, D=.6, H=.74, col=WOOD)
m._arm('far')
x, y = T.P(-.12, .74, 0)  # the lamp
c.path([oval(x, y - 2, 70, 11)], dark(WOOD, .25))
c.ink([(x - 46, y - 60), (x - 62, y - 150), (x, y - 250), (x + 62, y - 150), (x + 46, y - 60)], 5)
c.shape([(x - 34, y - 62, 1), (x - 50, y - 120), (x - 28, y - 178, 1), (x + 28, y - 178, 1), (x + 50, y - 120), (x + 34, y - 62, 1)], '#FBF0CC', 4)
c.fill([(x, y - 142), (x + 13, y - 100), (x, y - 82), (x - 13, y - 100)], '#EBC765')
c.shape(rrect(x - 52, y - 62, 104, 58, 12), NAVY, 4)
c.shape(rrect(x - 34, y - 204, 68, 28, 6), NAVY, 4)
m.near()
x, y = T.P(.4, .74, .08)  # a cup and a closed notebook
c.path([oval(x, y - 1, 34, 6)], dark(WOOD, .25))
c.ink([(x + 24, y - 48), (x + 46, y - 42), (x + 42, y - 18), (x + 22, y - 16)], 5)
c.shape([(x - 27, y - 62, 1), (x + 27, y - 62, 1), (x + 22, y - 2, 1), (x, y + 3), (x - 22, y - 2, 1)], CREAM, 4)
c.shape(oval(x, y - 62, 27, 6), BROWN, 3)
c.save(HERE / 'out' / '29.svg')
