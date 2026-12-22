"""F4: a parent on the veranda bench holds up a phone; its page is only an empty circle; the mast is on a far hill."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'The circle turns and says nothing. The fault could be here, at the mast or at the school, and each needs a different answer.'

c = Canvas('A page that does not load',
           'A father sits on a wooden bench on the veranda of his home with a school bag beside him. He holds up a phone that shows only an empty circle. '
           'Far away, a phone mast stands on a hill.')
# far country
hills(c, 470, 90, 3)
c.shape([(700, 480, 1), (840, 430), (960, 340), (1080, 280), (1190, 310), (1330, 390), (1520, 430), (1520, 480, 1)], mix(OLIVE, PAPER, .6), 1.8, ink=LINE)
mast(c, 1088, 284, 125)
ground(c, 470)
for x, y, h in ((985, 482, 40), (1190, 484, 46), (1240, 488, 60)):
    mango(c, x, y, h)
house(c, 1410, 560, 84)
matoke(c, 1200, 610, 130)
matoke(c, 1455, 660, 190, seed=3)
grass(c, 760, 1480, 700, 16, 15, 2)
c.path([[(950, 1000), (1060, 720), (1050, 560), (1078, 474), (1086, 474), (1082, 560), (1125, 720), (1180, 1000)]], mix(EARTH, PAPER, .5))

# the veranda: wall, window, floor, post, roof edge
c.shape(rect(-10, -10, 560, 830), mix(SAND, PAPER, .45), 2, ink=LINE)
c.fill(rect(-10, 640, 560, 180), mix(MAROON, PAPER, .6))
c.ribbon([(-5, 640), (550, 640)], 2, LINE)
window(c, 190, 480, 210, 230, view=False)
c.shape(sharp([(-10, 820), (550, 820), (900, 1010), (-10, 1010)]), mix(STONE, PAPER, .3), 2.4, ink=LINE)
iron(c, -40, 1540, -30, 62, 0, 2)
c.ribbon([(-5, 78), (750, 78), (1505, 78)], 12, mix(WOOD, PAPER, .3), .95)
c.shape(rect(890, 84, 26, 906), mix(WOOD, PAPER, .2), 2.4, ink=LINE)

H = 1060
table(c, 330, 950, H, W=1.05, D=.36, H=.44, kind='bench')
# school bag on the bench
c.shape([(70, 690, 1), (66, 560), (100, 525), (170, 525), (204, 560), (200, 690, 1)], NAVY, 4)
c.ink([(112, 526), (118, 500), (152, 500), (158, 526)], 6)
c.shape(rrect(88, 610, 94, 66, 10), mix(NAVY, WHITE, .2), 3)
c.ink([(70, 575), (135, 590), (202, 575)], 3)


def handset(c, T, w, col):
    c.shape(rrect(-22, -112, 80, 150, 11), ORANGE, w * 1.2, T)
    c.shape(rrect(-15, -99, 66, 122, 4), WHITE, w * .7, T)
    c.ink(oval(18, -50, 21), w * 1.8, T, NAVY, closed=True)


person(c, 420, 965, H, view=90, face='right', pose='sit', who=19, skin=2, beard='full', top='shirt', top_col=CREAM, bottom_col=GREY, mood='puzzled',
       look=(745, 370), near=at(730, 470, 'pinch', handset, angle=-50), far=at(610, 640, 'relax'))
c.save(HERE / 'out' / 'f4.svg')
