"""25: callers line up at one reception desk that stands before three office doors."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'Every caller stops at one desk first. The desk checks who they are, and each of the three offices behind it can get on with its own work.'

c = Canvas('One desk before three doors',
           'A government office hall. Four callers with papers stand in a line at one long reception desk, where a woman checks the first caller\'s card. '
           'Behind her are three closed office doors, each with a different picture sign, and nobody is waiting at them.')
room(c, 560)


def door(x, col, sign):
    c.shape(rect(x - 112, 112, 224, 448), mix(WOOD, PAPER, .35), 2.4, ink=LINE)
    c.shape(rect(x - 96, 128, 192, 432), mix(col, PAPER, .45), 2.2, ink=LINE)
    for y, h in ((312, 100), (430, 106)):
        c.ink(rect(x - 70, y, 140, h), 1.6, col=LINE, closed=True)
    c.shape(oval(x + 78, 382, 7), mix(TAN, PAPER, .2), 1.8, ink=LINE)
    c.shape(rect(x - 62, 158, 124, 118), WHITE, 2.2, ink=LINE)
    sign(aff(x, 217))


def shop(T):  # business registration
    c.shape(sharp([(-32, 38), (-32, -4), (32, -4), (32, 38)]), CREAM, 2.4, T, GREY)
    c.shape(sharp([(-42, -4), (-32, -34), (32, -34), (42, -4)]), NAVY, 2.4, T, GREY)
    c.fill(rect(-20, 10, 16, 28), GREY, T)
    c.fill(rect(6, 10, 18, 14), GREY, T)


def land(T):  # land searches
    c.shape(sharp([(-44, 30), (-26, -32), (40, -26), (46, 34)]), mix(OLIVE, WHITE, .4), 2.4, T, GREY)
    c.ink([(-35, 0), (5, 2), (43, 4)], 2.4, T, GREY)
    c.ink([(8, -29), (4, 0), (0, 32)], 2.4, T, GREY)


def crane(T):  # building permits
    for i, n in enumerate((4, 3, 4)):
        for j in range(n):
            c.shape(rect(-44 + j * 22 + (11 if n == 3 else 0), 14 - i * 22, 20, 20), mix(MAROON, WHITE, .35), 1.8, T, GREY)


for x, col, s in ((690, NAVY, shop), (1020, OLIVE, land), (1350, MAROON, crane)):
    door(x, col, s)

window(c, 210, 430, 250, 240)
pot(c, 1425, 690, 470)
c.path([oval(960, 836, 390, 20, 20)], mix(SHADOW, PAPER, .2))
clerk = Person(c, 856, 790, 590, view=28, face='left', who=11, sex='f', hair='puff', skin=2, top='jacket', top_col=NAVY, inner=WHITE, bottom_col=NAVY, mood='speaking', look=(660, 380),
               far=at(742, 462, 'open', angle=180), near=at(925, 480, 'flat', angle=60))
clerk.draw()
T = table(c, 960, 836, 594, 1.95, .6, .95, 0, col=ORANGE, kind='counter')
ledger(c, *T.P(.3, .95, .02), 640, col=NAVY)
clerk._arm('near')
Q = [(560, 868, 628, dict(view='profile', who=4, sex='m', skin=3, top='shirt', top_col=CREAM, bottom_col=GREY, look=(856, 330), mood='neutral',
                          near=at(706, 470, 'pinch', 'card', WHITE, item_scale=1.7), far=at(562, 600))),
     (408, 900, 656, dict(view=70, who=7, sex='f', hat='hijab', hat_col=DUST, skin=1, top='dress', top_col=MAROON, look=(700, 420), mood='neutral',
                          near=at(470, 600, 'pinch', 'envelope', CREAM, item_scale=1.3), far=at(500, 610, 'relax'))),
     (246, 934, 686, dict(view='profile', who=12, sex='m', age='old', hair='balding', glasses=True, skin=2, top='jacket', top_col=GREY, bottom_col=DARK, look=(700, 400), mood='tired',
                          near=at(290, 655, 'grip', 'book', NAVY), far=at(250, 640))),
     (86, 972, 720, dict(view=112, who=15, sex='f', hair='braids', skin=4, top='blouse', top_col=PALE, bottom_col=OLIVE, look=(700, 400),
                         near=at(100, 676, 'carry', 'bag', SAND), far=at(120, 650)))]
for x, y, h, kw in Q:
    c.path([oval(x, y + 2, h * .16, 11, 16)], mix(SHADOW, PAPER, .2))
    person(c, x, y, h, face='right', **kw)
c.save(HERE / 'out' / '25.svg')
