"""61: a health-centre clerk hands one changed page to a motorcycle rider; the thick registers stay on the shelf."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from kit import *  # noqa: E402,F403

CAPTION = 'Only one page has changed, so only that page travels with the rider. All the thick registers can stay on the shelf.'

c = Canvas('One page for the road',
           'A health-centre clerk stands at the open side of a records room and hands a single orange page to a helmeted motorcycle rider outside. '
           'Behind the clerk, rows of thick registers stay on their shelf.')
# outside
hills(c, 481, 170, 3)
for x, h in ((820, 130), (1420, 170)):
    mango(c, x, 505, h)
house(c, 1120, 505, 130, 5.5, CREAM)
ground(c, 480)
c.ribbon([(600, 480), (1050, 480), (1505, 480)], 1.8, LINE)
c.path([[(518, 700), (900, 660), (1505, 640), (1505, 1005), (572, 1005), (518, 845)]], mix(EARTH, BROWN, .15))
grass(c, 800, 1480, 600, 12, 13, 4)

# the records room, side wall cut away
c.path([rect(-5, 60, 505, 780)], '#ECF0EF')
c.path([[(-5, 840), (500, 840), (548, 1005), (-5, 1005)]], SAND)
c.ribbon([(-5, 840), (300, 840), (500, 840)], 2, LINE)
c.ribbon([(-5, 824), (300, 824), (500, 824)], 1.5, LINE)
c.shape(rect(492, 60, 26, 780), mix(STONE, BROWN, .2), 3)
c.shape([(492, 840, 1), (518, 840, 1), (572, 1008, 1), (542, 1008, 1)], STONE, 3)
iron(c, -40, 780, -30, 62, 0, 2)

F = Cam(c, 236, 850, 610)
F.box(-.6, .6, 0, 1.93, -.2, -.17, dark(WOOD, .25))
for i in range(5):
    F.box(-.6, .6, .04 + i * .46, .08 + i * .46, -.2, .14, WOOD)
    if i < 4:
        X = -.585
        for j in range(8):
            wd = 1.13 * (.13, .11, .14, .12)[(i * 3 + j) % 4]
            if X + wd > .6:
                break
            col = (NAVY, MAROON, OLIVE, DUST, BROWN)[(i * 2 + j) % 5]
            hh = .3 + (i + j) % 3 * .025
            F.box(X, X + wd - .008, .08 + i * .46, .08 + i * .46 + hh, -.14, .1, mix(col, WHITE, .12), .8)
            q = F.P(X + wd / 2 - .004, .08 + i * .46 + hh * .7, .1)
            c.path([rect(q[0] - 13, q[1] - 12, 26, 24)], CREAM)
            for v in (.05, .09, hh - .04):
                F.line([(X + .01, .08 + i * .46 + v, .101), (X + wd - .018, .08 + i * .46 + v, .101)], .5)
            X += wd
for X in (-.64, .6):
    F.box(X, X + .04, 0, 1.96, -.2, .14, WOOD)

c.path([oval(582, 953, 125, 14, 16)], mix(EARTH, BROWN, .35))
clerk = Person(c, 570, 948, 690, view='profile', face='right', who=12, sex='f', hair='bun', skin=2, mood='pleased', top='blouse', top_col=WHITE, bottom_col=NAVY,
               look=(970, 330), near=at(786, 520, 'pinch', angle=5), far=at(570, 640))
clerk.far()
clerk.body()

R, _ = boda(c, 1100, 950, 640, 'left', NAVY, rider=dict(skin=3, top='shirt', top_col=OLIVE, bottom_col=DARK, hat_col=CREAM, mood='pleased', look=(580, 380), who=9,
            near=at(886, 516, 'pinch', angle=175)))
c.shape(sharp([(782, 452), (886, 448), (892, 588), (788, 592)]), ORANGE, 4)
c.fill(sharp([(794, 466), (876, 463), (880, 575), (798, 578)]), WHITE)
for i in range(6):
    c.ribbon([(804, 484 + i * 15), ((860, 838, 862, 848)[i % 4], 482 + i * 15)], 2.6, GREY, .9)
clerk.near()
R._arm('near')
c.save(HERE / 'out' / '61.svg')
