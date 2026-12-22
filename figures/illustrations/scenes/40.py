"""40: pupils watch a lesson on a screen; through the open side of the classroom a server box stands at the district office."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'The lesson was made far away in the capital. A copy kept in the box at the district office reaches this class quickly.'

c = Canvas('A lesson from just down the road',
           'Seen from the back of a rural classroom, seven pupils at benches and their teacher watch a lesson on a wall screen. Through a wide opening on the right a road leads '
           'to a district office, where an orange server box stands on the veranda. A cable runs from it to the classroom.')

# view through the open side
c.path([rect(-5, -5, 1510, 600)], mix(PAPER, PALE, .5))
hills(c, 330, 110, 6)
ground(c, 330)
c.ribbon([(900, 330), (1200, 331), (1505, 329)], 1.8, LINE)
mango(c, 1065, 345, 105)
h = 190
m = h / 1.7
# the district office, with an open veranda
c.shape(rect(1160, 236, 300, 164), mix(CREAM, PAPER, .3), 2, ink=LINE)
c.shape(rect(1186, 292, 50, 108), mix(NAVY, PAPER, .5), 1.8, ink=LINE)
c.shape(sharp([(1196, 172), (1430, 172), (1486, 242), (1134, 242)]), mix(STEEL, PAPER, .45), 2.2, ink=LINE)
for i in range(1, 22):
    c.ribbon([(1196 + i * 10.6, 174), (1134 + i * 16, 240)], 1, LINE)
c.shape(rect(1140, 400, 340, 13), mix(STONE, PAPER, .3), 2, ink=LINE)
for x in (1150, 1470):
    c.ribbon([(x, 242), (x, 320), (x, 402)], 5, LINE, 1)
# the server box
c.shape(rect(1286, 268, 124, 134), ORANGE, 4)
for i in range(3):
    c.shape(rect(1298, 280 + i * 39, 100, 28), DARK, 2)
    for j in range(3):
        c.fill(oval(1310 + j * 13, 294 + i * 39, 4), WHITE)
    c.ribbon([(1352, 294 + i * 39), (1372, 294 + i * 39), (1390, 294 + i * 39)], 4, STEEL, .9)
# road from the office to the school
c.path([[(1236, 413), (1330, 413), (1400, 520), (1560, 700), (1080, 700), (1180, 520)]], mix(EARTH, PAPER, .25))
for k in ([(1236, 413), (1180, 520), (1080, 700)], [(1330, 413), (1400, 520), (1530, 690)]):
    c.ink(k, 2.4, col=LINE)
grass(c, 1100, 1190, 480, 3, 13, 2)
grass(c, 1410, 1500, 500, 3, 13, 5)
# the inside wall and floor
c.path([[(-5, -5), (1505, -5), (1505, 70), (1090, 70), (1090, 610), (-5, 610)]], mix(PAPER, PALE, .28))
c.path([[(-5, 610), (1505, 610), (1505, 1005), (-5, 1005)]], mix(SAND, PAPER, .45))
c.path([rect(-5, 500, 1095, 110)], mix(BROWN, PAPER, .62))
c.ribbon([(-5, 500), (500, 500), (1090, 500)], 1.6, LINE, .95)
c.ribbon([(-5, 610), (750, 610), (1505, 610)], 2.4, LINE, .95)
c.shape(rect(1078, 58, 24, 552), CREAM, 3, ink=LINE)
c.shape(rect(1078, 46, 430, 24), WOOD, 3, ink=LINE)
# cable: box, pole, classroom beam, screen
c.ink([(1410, 330), (1440, 300), (1455, 215)], 3)
c.ink([(1455, 215), (1300, 130), (1102, 100)], 3)
c.ink([(1078, 100), (960, 92), (840, 112)], 3)

# the wall screen with a lesson on it
c.shape(rect(330, 110, 560, 330), DARK, 5)
S = rect(346, 126, 528, 298)
c.path([S], mix(PALE, WHITE, .4))
with c.clip(S):
    c.shape(rect(560, 160, 270, 170), mix(OLIVE, DARK, .35), 3)
    c.ink(sharp([(610, 300), (610, 200), (760, 300)]), 5, col=WHITE, closed=True)
    c.ink(sharp([(610, 284), (626, 284), (626, 300)]), 4, col=WHITE)
    person(c, 480, 590, 440, view=35, face='right', who=13, sex='f', hair='bun', skin=2, mood='speaking', top='blouse', top_col=MAROON, bottom_col=NAVY, far=at(602, 262, 'point', angle=0), near=at(450, 400), look=(480, 250))

person(c, 170, 640, 500, view=60, face='right', who=16, skin=3, hair='cropped', glasses=True, top='shirt', top_col=CREAM, bottom_col=GREY, look=(520, 280), mood='pleased')


def pupil(x, y, h, i, turn):
    k = dict(who=30 + i, sex='fmfmmfm'[i], hair=('braids', 'cropped', 'cropped', 'cropped', 'cropped', 'puff', 'cropped')[i], skin=(1, 3, 2, 0, 2, 3, 1)[i])
    p = Person(c, x, y, h, view=180 - turn, face='right' if x < 620 else 'left', pose='sit', age='child', top='school', top_col=PALE, bottom_col=NAVY, look=(610, 270), **k)
    m = h / 1.7
    p.near_t = at(x + 14 * h / 520 * (1 if p.nside > 0 else -1), y - .70 * m, 'flat', behind=True)
    p.far_t = at(x - 14 * h / 520 * (1 if p.nside > 0 else -1), y - .70 * m, 'flat', behind=True)
    p.draw()


def desk(x, y, h, W):
    table(c, x, y, h, W, .36, .62, 0, col=WOOD)


for x, y, h, W, who in ((350, 790, 520, 1.25, (0, 1)), (880, 790, 520, 1.25, (2, 3))):
    desk(x, y - 50, h, W)
    for j, i in enumerate(who):
        pupil(x + (-88, 88)[j], y + 20, h, i, (14, 22)[j])
    table(c, x, y + 30, h, W, .26, .45, 0, col=WOOD, kind='bench')
desk(620, 960, 700, 1.9)
for x, i in ((400, 4), (620, 5), (840, 6)):
    pupil(x, 1050, 700, i, 16)
table(c, 620, 1060, 700, 1.9, .3, .45, 0, col=WOOD, kind='bench')
c.path([oval(1275, 868, 105, 13, 14)], mix(SHADOW, PAPER, .25))
chair(c, 1270, 850, 600, yaw=-35)
books(c, 1268, 850 - 600 / 1.7 * .46, 560, 3)
c.save(HERE / 'out' / '40.svg')
