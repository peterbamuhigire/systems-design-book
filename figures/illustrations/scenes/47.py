"""47: a resident reads the district noticeboard on a veranda; the places they follow stand behind."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'Neighbours, church, mosque and market all post notices. Do they reach her page when they are posted, or when she opens it?'

c = Canvas('One phone, many noticeboards',
           'A woman sits on her veranda and reads a phone. Beyond the veranda two neighbours talk beside the path, '
           'and behind them stand a church with a cross, a mosque with a dome and a minaret, and a row of market stalls.')
GRASS = mix('#A9B48E', PAPER, .45)

hills(c, 420, 170, 5)
c.path([rect(0, 415, 1500, 590)], GRASS)

mango(c, 30, 480, 105)
# the church and the mosque are set out below, then drawn 60 px further left
plain = c.path
c.path = lambda subs, fill: plain([[(p[0] - 60, p[1]) for p in q] for q in subs], fill)

# church
WALLA, ROOF = mix(CREAM, WHITE, .3), mix(MAROON, PAPER, .35)
c.path([rect(110, 350, 210, 135)], WALLA)
c.path([sharp([(98, 352), (124, 282), (334, 282), (334, 352)])], ROOF)
for x in (150, 205, 260):
    c.path([[(x, 460, 1), (x, 400, 1), (x + 12, 384), (x + 24, 400, 1), (x + 24, 460, 1)]], mix(NAVY, PAPER, .45))
c.path([rect(300, 262, 86, 223)], mix(CREAM, STONE, .35))
c.path([sharp([(290, 264), (343, 168), (396, 264)])], dark(ROOF, .12))
c.path([[(326, 485, 1), (326, 420, 1), (343, 398), (360, 420, 1), (360, 485, 1)]], mix(BROWN, PAPER, .25))
c.fill(oval(343, 312, 15), mix(NAVY, PAPER, .45))
for q in ((110, 350, 110, 485), (110, 485, 386, 485), (300, 262, 300, 485), (386, 262, 386, 485), (98, 352, 300, 352), (124, 282, 98, 352), (124, 282, 300, 282), (290, 264, 343, 168), (343, 168, 396, 264), (290, 264, 396, 264)):
    c.ribbon([q[:2], ((q[0] + q[2]) / 2, (q[1] + q[3]) / 2), q[2:]], 2.4, LINE, .95)
c.ribbon([(343, 170), (343, 142), (343, 112)], 7, DARK, .95)
c.ribbon([(324, 131), (343, 131), (362, 131)], 7, DARK, .95)

# mosque
MW, DOME = mix(PALE, WHITE, .45), mix(OLIVE, PAPER, .2)
c.path([[(556, 306, 1), (552, 270), (572, 236), (606, 214, 1), (640, 236), (660, 270), (656, 306, 1)]], DOME)
c.ink([(556, 306, 1), (552, 270), (572, 236), (606, 214, 1), (640, 236), (660, 270), (656, 306, 1)], 2.6, col=LINE)
c.shape(rect(544, 304, 124, 24), MW, 2.4, ink=LINE)
c.shape(rect(496, 328, 220, 160), MW, 2.4, ink=LINE)
for x in (520, 590, 660):
    c.path([[(x, 486, 1), (x, 410, 1), (x + 4, 388), (x + 16, 370, 1), (x + 28, 388), (x + 32, 410, 1), (x + 32, 486, 1)]], mix(NAVY, PAPER, .4))
c.shape(rect(738, 210, 34, 278), MW, 2.4, ink=LINE)
c.shape(rect(728, 262, 54, 14), mix(MW, STONE, .4), 2, ink=LINE)
c.shape(sharp([(732, 212), (755, 150), (778, 212)]), DOME, 2.4, ink=LINE)


def crescent(x, y, r):
    c.ribbon([(x, y + r), (x, y + r + 9), (x, y + r + 18)], 4, DARK, .95)
    a = [(x + r * math.sin(t / 10), y - r * math.cos(t / 10)) for t in range(-26, 27)]
    b = [(x + .7 * r * math.sin(t / 10), y - .3 * r - .75 * r * math.cos(t / 10)) for t in range(26, -27, -1)]
    k = .9                                                            # tipped to one side, like a young moon
    c.fill([(x + (u - x) * math.cos(k) + (v - y) * math.sin(k), y + (u - x) * math.sin(k) - (v - y) * math.cos(k)) for u, v in a + b], DARK)


crescent(606, 184, 15)
crescent(755, 120, 14)
del c.path
c.path([oval(390, 492, 380, 11, 40)], mix(GRASS, SHADOW, .35))
for x in (95, 640):
    grass(c, x - 40, x + 90, 520, 4, 8, x)

# path and market
L_ = curve([(300, 1005), (420, 860), (500, 700), (490, 590), (455, 494)])
R_ = curve([(485, 494), (560, 590), (640, 700), (700, 860), (720, 1005)])
c.path([L_ + R_], mix(EARTH, PAPER, .35))
for i, x in enumerate((850, 1010, 1170)):
    stall(c, x, 545, 190, seed=3 + i, ink=LINE)
person(c, 838, 566, 185, view='profile', face='right', who=31, sex='f', hat='wrap', hat_col=MAROON, top='dress', top_col=mix(NAVY, PAPER, .3), skin=2,
       near=at(865, 484, 'carry', 'basket', TAN), far=at(845, 476, 'relax'))
person(c, 420, 548, 170, view='profile', face='left', pose='walk', who=32, top='kanzu', top_col=CREAM, hat='kufi', skin=3,
       near=at(432, 470, 'relax'), far=at(404, 470, 'relax'))
grass(c, 80, 520, 700, 9, 10, 4)
grass(c, 760, 1100, 690, 6, 10, 6)

# two neighbours talking on the path
c.path([oval(330, 852, 60, 9, 18), oval(492, 846, 60, 9, 18)], mix(EARTH, SHADOW, .4))
person(c, 330, 850, 440, view='tq', face='right', who=5, sex='f', hair='braids', skin=3, top='blouse', top_col=MAROON, bottom_col=NAVY, mood='speaking', look=(490, 450),
       near=at(275, 640, 'relax'), far=at(415, 565, 'open', angle=-15))
person(c, 500, 844, 450, view='profile', face='left', who=6, beard='goatee', skin=1, top='shirt', top_col=CREAM, bottom_col=GREY, mood='pleased', look=(345, 460),
       near=at(505, 640, 'carry', 'bag', OLIVE), far=at(480, 640, 'relax'))

# the veranda: house wall, floor, post, roof edge
c.path([rect(1235, 0, 270, 880)], mix(TAN, PAPER, .45))
c.ribbon([(1235, 0), (1235, 450), (1235, 880)], 4, INK, .95)
window(c, 1400, 560, 170, 270, view=False)
c.shape([(690, 1010, 1), (740, 880, 1), (1510, 880, 1), (1510, 1010, 1)], mix(STONE, PAPER, .1), 3.6)
c.shape(rect(748, 56, 30, 836), mix(WOOD, PAPER, .15), 3.6)
c.shape(rect(700, 42, 810, 24), mix(WOOD, PAPER, .15), 3)
iron(c, 690, 1540, -40, 46, 0, 3)

def mobile(c, T, w, col):
    """A smartphone held by its lower end, so that the fingers stay clear of the screen."""
    c.shape(rrect(-20, -96, 64, 116, 9), col, w * 1.2, T)
    c.shape(rect(-13, -86, 50, 92), WHITE, w * .7, T)
    c.fill(rect(-13, -86, 50, 16), NAVY, T)
    for i in range(3):
        c.fill(rect(-7, -61 + i * 17, 38 - 9 * (i % 2), 7), GREY, T)


H = 860
p = Person(c, 1130, 960, H, view='profile', face='left', pose='sit', who=11, sex='f', hair='puff', earring=NAVY, skin=2, top='blouse', top_col=PALE, bottom='skirt', bottom_col=NAVY,
           mood='pleased', look=(900, 575), near=at(905, 575, 'pinch', mobile, ORANGE, item_scale=1.12), far=at(948, 672, 'flat', angle=165))
c.path([oval(1080, 968, 190, 14, 20)], mix(STONE, SHADOW, .5))
p.far()
p.body()
chair(c, 1130, 960, H, yaw=-90, kind='wood')
p.body()
p.near()
c.save(HERE / 'out' / '47.svg')
